#!/usr/bin/env python3
"""
Simple FHIR metadata health check.
- Fetches <FHIR_BASE_URL>/metadata
- If 401 and Keycloak configured, tries client-credentials flow to obtain a token
- Reports whether 'Subscription' resource is supported and lists interactions

Usage: python3 scripts/fhir_metadata_check.py
"""
import sys
import httpx
from urllib.parse import urljoin

try:
    from src.fhir_mcp.config import settings
except Exception:
    # fallback to sys.path if running from repo root
    from importlib import reload
    import src.fhir_mcp.config as conf
    settings = reload(conf).settings

FHIR_METADATA_PATH = "metadata"


def get_keycloak_token():
    """Try client_credentials to get token from Keycloak"""
    if not settings.KEYCLOAK_TOKEN_URL or not settings.KEYCLOAK_CLIENT_ID or not settings.KEYCLOAK_CLIENT_SECRET:
        return None
    try:
        data = {
            'grant_type': 'client_credentials',
            'client_id': settings.KEYCLOAK_CLIENT_ID,
            'client_secret': settings.KEYCLOAK_CLIENT_SECRET,
        }
        r = httpx.post(settings.KEYCLOAK_TOKEN_URL, data=data, timeout=10)
        r.raise_for_status()
        j = r.json()
        return j.get('access_token')
    except Exception as e:
        print(f"Keycloak token request failed: {e}")
        return None


def fetch_metadata(token=None):
    base = settings.FHIR_BASE_URL.rstrip('/')
    url = urljoin(base + '/', FHIR_METADATA_PATH)
    headers = {}
    if token:
        headers['Authorization'] = f"Bearer {token}"
    try:
        r = httpx.get(url, headers=headers, timeout=15)
        return r
    except Exception as e:
        print(f"Error fetching metadata: {e}")
        return None


def check_subscription_support(metadata_json):
    rest = metadata_json.get('rest') or []
    for entry in rest:
        resources = entry.get('resource') or []
        for res in resources:
            if res.get('type') == 'Subscription':
                interactions = [i.get('code') for i in res.get('interaction', []) if 'code' in i]
                return True, interactions
    return False, []


def main():
    print(f"Using FHIR server: {settings.FHIR_BASE_URL}")
    print("Attempting anonymous metadata fetch...")
    r = fetch_metadata()
    if r is None:
        print("Failed to fetch metadata (request error).")
        sys.exit(2)

    if r.status_code == 200:
        print("Metadata fetched (200 OK) without auth.")
        try:
            j = r.json()
        except Exception as e:
            print(f"Failed to parse JSON: {e}")
            sys.exit(2)
        ok, interactions = check_subscription_support(j)
        if ok:
            print("Subscription resource supported. Interactions:", interactions)
            sys.exit(0)
        else:
            print("Subscription resource NOT present in capability statement.")
            sys.exit(1)

    elif r.status_code in (401, 403):
        print(f"Anonymous metadata fetch returned {r.status_code}. Trying Keycloak client-credentials (if configured)...")
        token = get_keycloak_token()
        if not token:
            print("No Keycloak token available or token request failed.")
            sys.exit(3)
        r2 = fetch_metadata(token=token)
        if r2 is None:
            print("Failed to fetch metadata with token.")
            sys.exit(4)
        if r2.status_code == 200:
            print("Metadata fetched with Keycloak token.")
            try:
                j = r2.json()
            except Exception as e:
                print(f"Failed to parse JSON: {e}")
                sys.exit(5)
            ok, interactions = check_subscription_support(j)
            if ok:
                print("Subscription resource supported. Interactions:", interactions)
                sys.exit(0)
            else:
                print("Subscription resource NOT present in capability statement.")
                sys.exit(1)
        else:
            print(f"Metadata fetch with token returned status {r2.status_code}")
            print("Response body:", r2.text[:500])
            sys.exit(6)
    else:
        print(f"Metadata fetch returned unexpected status {r.status_code}")
        print(r.text[:500])
        sys.exit(7)


if __name__ == '__main__':
    main()
