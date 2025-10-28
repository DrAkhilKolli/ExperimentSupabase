import os
from pathlib import Path
import importlib
import sys
import types
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import base64
from jose import jwt
from dotenv import load_dotenv
from unittest.mock import Mock, AsyncMock
from httpx import AsyncClient

# Load test environment variables
test_env_path = Path(__file__).parent / "test.env"
load_dotenv(test_env_path)


# ---------------------------------------------------------------------------
# Temporary compatibility shim: allow legacy imports using `src.fhir_mcp.*`
# Many historical tests and guides reference the package via the
# `src.fhir_mcp` namespace. Rather than editing every call site, create
# runtime aliases so both `fhir_mcp` and `src.fhir_mcp` resolve to the same
# modules. This keeps tests green while the package converges on the
# canonical import path.
# ---------------------------------------------------------------------------

_src_pkg = sys.modules.setdefault("src", types.ModuleType("src"))
if not hasattr(_src_pkg, "__path__"):
    _src_pkg.__path__ = []  # mark as namespace package for import machinery


def _alias_module(alias: str, target: str) -> None:
    """Map an alias to an existing module, importing the target on demand."""
    module = importlib.import_module(target)
    sys.modules.setdefault(alias, module)


_alias_module("src.fhir_mcp", "fhir_mcp")

for submodule in [
    "tools",
    "tools.core",
    "tools.additional",
    "schemas",
    "schemas.fhir_schemas",
    "schemas.clinical",
    "schemas.medication",
    "schemas.research",
    "schemas.financial",
    "schemas.additional",
    "graphql_mutations",
    "graphql_schema",
    "error_handling",
    "fhir_subscription_manager",
    "fhir_subscription_bridge",
    "config",
]:
    try:
        _alias_module(f"src.fhir_mcp.{submodule}", f"fhir_mcp.{submodule}")
    except ModuleNotFoundError:
        # Some optional modules may not exist depending on build flavor
        continue

# Enable pytest-asyncio for async test support
pytest_plugins = ('pytest_asyncio',)

# Generate an RSA keypair for tests and produce a JWKS dict and PEMs
@pytest.fixture(scope="session")
def rsa_keys():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()

    private_pem = private_key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption())
    public_pem = public_key.public_bytes(encoding=serialization.Encoding.PEM, format=serialization.PublicFormat.SubjectPublicKeyInfo)

    numbers = public_key.public_numbers()
    n = numbers.n
    e = numbers.e

    def to_b64_url_int(x: int) -> str:
        b = x.to_bytes((x.bit_length() + 7) // 8, "big")
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")

    jwk = {
        "kty": "RSA",
        "kid": "test-key-1",
        "use": "sig",
        "alg": "RS256",
        "n": to_b64_url_int(n),
        "e": to_b64_url_int(e),
    }

    return {"private_pem": private_pem, "public_pem": public_pem, "jwk": jwk}


@pytest.fixture
def make_token(rsa_keys):
    def _make_token(claims: dict):
        headers = {"kid": rsa_keys["jwk"]["kid"]}
        token = jwt.encode(claims, rsa_keys["private_pem"], algorithm="RS256", headers=headers)
        return token
    return _make_token


@pytest.fixture
def jwks_response(rsa_keys):
    return {"keys": [rsa_keys["jwk"]]}


@pytest.fixture
async def test_client():
    """Create a test client for the FastAPI app"""
    from fhir_mcp.main import app
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def mock_fhir_server():
    """Mock FHIR server for testing"""
    mock = Mock()
    mock.base_url = "http://test-fhir-server"
    mock.get = AsyncMock(return_value={"resourceType": "Bundle", "entry": []})
    mock.post = AsyncMock(return_value={"resourceType": "OperationOutcome", "issue": []})
    mock.put = AsyncMock(return_value={"resourceType": "OperationOutcome", "issue": []})
    mock.delete = AsyncMock(return_value={"resourceType": "OperationOutcome", "issue": []})
    return mock
