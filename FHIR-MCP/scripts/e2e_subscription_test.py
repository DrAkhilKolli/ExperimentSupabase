"""End-to-end test: create a FHIR Subscription pointing at a locally exposed webhook (ngrok), start webhook receiver, create a test Patient to trigger notification."""
import asyncio
import os
from pyngrok import ngrok

# Ensure project path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.fhir_mcp.fhir_subscription_manager import FHIRSubscriptionManager, FHIRSubscriptionConfig, FHIRSubscriptionChannel, ChannelType
from src.fhir_mcp.main import app as fastapi_app
from fastapi import FastAPI
import uvicorn
import httpx

PORT = 8001

async def run_webhook_app():
    app: FastAPI = fastapi_app
    # Run uvicorn programmatically
    config = uvicorn.Config(app, host='0.0.0.0', port=PORT, log_level='info')
    server = uvicorn.Server(config)
    await server.serve()

async def main():
    # Start ngrok tunnel
    http_tunnel = ngrok.connect(PORT, "http")
    public_url = http_tunnel.public_url
    print('ngrok public URL:', public_url)

    # Start webhook app in background
    app_task = asyncio.create_task(run_webhook_app())
    await asyncio.sleep(1.0)

    # Create subscription
    manager = FHIRSubscriptionManager(base_url=public_url)
    channel = FHIRSubscriptionChannel(type=ChannelType.REST_HOOK, endpoint=f"{public_url}/api/v1/fhir-webhooks/Patient")
    config = FHIRSubscriptionConfig(resource_type='Patient', criteria='Patient?active=true', reason='E2E test', channel=channel)
    created = await manager.create_subscription(config)
    print('Created subscription:', created.get('id'))

    # Trigger test Patient creation
    client = await manager._get_client()
    patient = {
        'resourceType': 'Patient',
        'name': [{'use': 'official', 'family': 'Test', 'given': ['E2E']}],
        'active': True
    }
    created_patient = await client.create('Patient', patient)
    print('Created test patient:', created_patient.get('id'))

    # Wait for webhook to arrive
    print('Waiting 10 seconds for webhook delivery...')
    await asyncio.sleep(10)

    # Cleanup
    await manager.delete_subscription(created['id'])
    print('Deleted subscription')

    # Shutdown ngrok and app
    ngrok.disconnect(http_tunnel.public_url)
    ngrok.kill()
    app_task.cancel()

if __name__ == '__main__':
    asyncio.run(main())
