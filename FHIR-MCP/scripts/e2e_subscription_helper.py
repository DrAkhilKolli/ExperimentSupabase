"""Helper to create a test FHIR Subscription and optionally trigger a Patient create.

Usage (recommended):
  - Run MCP locally and expose it (ngrok or other) and set PUBLIC_URL.
  - From repo root:
      PYTHONPATH=$(pwd) python3 scripts/e2e_subscription_helper.py --public-url https://abcd.ngrok.io --trigger

Options:
  --public-url URL       Public URL where MCP webhook endpoints are reachable
  --ngrok-authtoken TOK  If provided and ngrok binary not available, will attempt to start ngrok via pyngrok
  --trigger              After creating subscription, create a test Patient to trigger notification
  --keep                 Keep subscription active (don't delete it at end)

Note: This script assumes the MCP app is running locally on port 8001 (default). If not, start it with:
  PYTHONPATH=$(pwd) uvicorn src.fhir_mcp.main:app --host 0.0.0.0 --port 8001

"""
import argparse
import asyncio
import os
import sys
from typing import Optional

# Ensure repo package imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.fhir_mcp.fhir_subscription_manager import (
    FHIRSubscriptionManager,
    FHIRSubscriptionConfig,
    FHIRSubscriptionChannel,
    ChannelType
)

# Optional pyngrok support
try:
    from pyngrok import ngrok
    _HAS_PYNGROK = True
except Exception:
    _HAS_PYNGROK = False


async def create_subscription(public_url: str, trigger: bool = False, keep: bool = False):
    manager = FHIRSubscriptionManager(base_url=public_url)
    channel = FHIRSubscriptionChannel(type=ChannelType.REST_HOOK, endpoint=f"{public_url}/api/v1/fhir-webhooks/Patient")
    config = FHIRSubscriptionConfig(resource_type='Patient', criteria='Patient?active=true', reason='E2E helper', channel=channel)

    print('Creating Subscription...')
    created = await manager.create_subscription(config)
    sub_id = created.get('id')
    print('Created subscription id:', sub_id)

    if trigger:
        print('Triggering test Patient creation...')
        client = await manager._get_client()
        patient = {
            'resourceType': 'Patient',
            'name': [{'use': 'official', 'family': 'Helper', 'given': ['E2E']}],
            'active': True
        }
        created_patient = await client.create('Patient', patient)
        print('Created Patient id:', created_patient.get('id'))
        print('Wait 10s for webhook delivery...')
        await asyncio.sleep(10)

    if not keep:
        print('Deleting subscription...')
        try:
            await manager.delete_subscription(sub_id)
            print('Deleted subscription')
        except Exception as e:
            print('Failed to delete subscription:', e)

    return sub_id


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--public-url', type=str, help='Public URL where MCP webhook endpoints are reachable (https://...)')
    parser.add_argument('--ngrok-authtoken', type=str, help='Ngrok authtoken to start pyngrok tunnel')
    parser.add_argument('--trigger', action='store_true', help='Trigger test patient creation')
    parser.add_argument('--keep', action='store_true', help='Keep subscription active')
    args = parser.parse_args()

    public_url = args.public_url

    ngrok_tunnel = None
    if not public_url and args.ngrok_authtoken:
        if not _HAS_PYNGROK:
            print('pyngrok not installed in environment. Install with `pip install pyngrok`')
            return
        # set authtoken and open tunnel (assumes local MCP running on 8001)
        print('Starting ngrok tunnel (http 8001)')
        ngrok.set_auth_token(args.ngrok_authtoken)
        ngrok_tunnel = ngrok.connect(8001, 'http')
        public_url = ngrok_tunnel.public_url
        print('Started ngrok, public URL:', public_url)

    if not public_url:
        print('You must provide --public-url or --ngrok-authtoken. Exiting.')
        return

    try:
        sub_id = await create_subscription(public_url, trigger=args.trigger, keep=args.keep)
        print('Subscription flow completed. subscription id:', sub_id)
    finally:
        if ngrok_tunnel:
            print('Disconnecting ngrok...')
            ngrok.disconnect(ngrok_tunnel.public_url)
            ngrok.kill()


if __name__ == '__main__':
    asyncio.run(main())
