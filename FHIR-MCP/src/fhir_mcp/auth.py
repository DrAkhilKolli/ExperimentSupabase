from typing import Optional
import os
from dotenv import load_dotenv
import httpx
from jose import jwt
from cachetools import TTLCache, cached
from loguru import logger
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import base64

load_dotenv()

KEYCLOAK_JWKS_URI = os.getenv("KEYCLOAK_JWKS_URI")
KEYCLOAK_TOKEN_URL = os.getenv("KEYCLOAK_TOKEN_URL")
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID")
KEYCLOAK_CLIENT_SECRET = os.getenv("KEYCLOAK_CLIENT_SECRET")

# Cache the service token for its TTL to avoid spamming Keycloak
class ExtendedTTLCache(TTLCache):
    def expired(self, token):
        """Check if a cached item has expired."""
        if token not in self:
            return True
        return self.timer() - self.get_timer(token) > self.ttl

_service_token_cache = ExtendedTTLCache(maxsize=1, ttl=300)

# Cache the actual token, not the coroutine
_service_token = None

async def get_service_token() -> str:
    """Obtain client_credentials token from Keycloak."""
    global _service_token
    if _service_token is not None and not _service_token_cache.expired(_service_token):
        return _service_token

    if not KEYCLOAK_TOKEN_URL or not KEYCLOAK_CLIENT_ID:
        raise RuntimeError("Keycloak configuration missing in environment")

    data = {
        "grant_type": "client_credentials",
        "client_id": KEYCLOAK_CLIENT_ID,
        "client_secret": KEYCLOAK_CLIENT_SECRET,
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(KEYCLOAK_TOKEN_URL, data=data, timeout=10.0)
        r.raise_for_status()
        _service_token = r.json().get("access_token")
        logger.debug("Fetched service token from Keycloak")
        return _service_token

# Cache JWKS for verifying incoming tokens
_jwks_cache = TTLCache(maxsize=1, ttl=3600)

@cached(_jwks_cache)
async def fetch_jwks() -> dict:
    if not KEYCLOAK_JWKS_URI:
        raise RuntimeError("KEYCLOAK_JWKS_URI not set")
    async with httpx.AsyncClient() as client:
        r = await client.get(KEYCLOAK_JWKS_URI, timeout=10.0)
        r.raise_for_status()
        return r.json()


def pad_b64(b64string: str) -> bytes:
    rem = len(b64string) % 4
    if rem:
        b64string += "=" * (4 - rem)
    return b64string.encode("utf-8")


def jwk_to_pem(jwk: dict) -> bytes:
    """Convert RSA JWK to PEM bytes.

    This implementation supports RSA keys (kty == 'RSA') and extracts n and e.
    """
    if jwk.get("kty") != "RSA":
        raise ValueError("Only RSA keys supported for PEM conversion in this helper")
    n_b64 = jwk.get("n")
    e_b64 = jwk.get("e")
    n = int.from_bytes(base64.urlsafe_b64decode(pad_b64(n_b64)), "big")
    e = int.from_bytes(base64.urlsafe_b64decode(pad_b64(e_b64)), "big")
    public_numbers = rsa.RSAPublicNumbers(e, n)
    public_key = public_numbers.public_key(backend=default_backend())
    pem = public_key.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)
    return pem


async def verify_token(token: str, audience: Optional[str] = None) -> dict:
    """Verify incoming JWT using Keycloak JWKS. Returns decoded claims.

    This function fetches JWKS, finds the matching key by kid, converts to PEM, and uses
    python-jose jwt.decode with the PEM public key. It enforces audience if provided.
    """
    jwks = await fetch_jwks()
    unverified_header = jwt.get_unverified_header(token)
    kid = unverified_header.get("kid")
    key = None
    for k in jwks.get("keys", []):
        if k.get("kid") == kid:
            key = k
            break
    if not key:
        raise Exception("Unable to find matching JWK for token")

    pem = jwk_to_pem(key)
    alg = key.get("alg", "RS256")
    options = {"verify_aud": bool(audience)}
    decoded = jwt.decode(token, pem, algorithms=[alg], audience=audience, options=options)
    return decoded

from fastapi import Depends, HTTPException, status, Security, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

security = HTTPBearer()

async def get_current_user(token: HTTPAuthorizationCredentials = Security(security)):
    try:
        claims = await verify_token(token.credentials)
        return claims
    except Exception as e:
        logger.error(f"Token validation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def verify_writer_role(claims: dict = Depends(get_current_user)):
    if "writer" not in claims.get("roles", []):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Write access required for this operation"
        )
    return claims

class JWTMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        """JWT middleware that sets user claims in request.state"""
        if "Authorization" not in request.headers:
            return await call_next(request)
        try:
            scheme, token = request.headers["Authorization"].split()
            if scheme.lower() != "bearer":
                return await call_next(request)
            claims = await verify_token(token)
            request.state.user = claims
        except Exception as e:
            logger.error(f"JWT middleware error: {str(e)}")
        return await call_next(request)

def setup(app):
    """Set up authentication middleware for the FastAPI app"""
    app.add_middleware(JWTMiddleware)
    # Export dependencies for use in routes
    app.dependency_overrides["auth.get_current_user"] = get_current_user
    app.dependency_overrides["auth.verify_writer_role"] = verify_writer_role