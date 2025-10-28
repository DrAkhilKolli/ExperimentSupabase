"""Small GraphQL subscription test client using graphql-transport-ws protocol.

Usage:
  PYTHONPATH=$(pwd) python3 scripts/graphql_subscription_test.py --url ws://localhost:8001/graphql --query "subscription { resourceEvents { eventType resourceType resourceId resource timestamp } }" --timeout 30

Options:
  --url WS_URL         WebSocket GraphQL endpoint (ws:// or wss://). Default ws://localhost:8001/graphql
  --query QUERY        GraphQL subscription query (wrap in quotes)
  --auth-token TOKEN   Optional Bearer token to send in connection_init payload
  --timeout SEC        Seconds to wait for a message (default 30)

This client implements the "graphql-transport-ws" protocol (supported by the server).
"""
import asyncio
import json
import argparse
import sys

try:
    import websockets
except Exception:
    print('Please install websockets: pip install websockets')
    sys.exit(2)


async def run_subscription(url: str, query: str, auth_token: str | None, timeout: int):
    headers = None
    async with websockets.connect(url, ping_interval=20) as ws:
        # Send connection_init
        init_payload = {}
        if auth_token:
            init_payload['headers'] = {'Authorization': f'Bearer {auth_token}'}
        await ws.send(json.dumps({
            'type': 'connection_init',
            'payload': init_payload
        }))

        # Wait for connection_ack
        while True:
            msg = await asyncio.wait_for(ws.recv(), timeout=5)
            data = json.loads(msg)
            if data.get('type') == 'connection_ack':
                print('Connection acknowledged')
                break
            # Some servers send connection_error instead
            if data.get('type') == 'connection_error':
                raise RuntimeError(f"Connection error: {data}")

        # Send subscribe
        sub_id = '1'
        await ws.send(json.dumps({
            'id': sub_id,
            'type': 'subscribe',
            'payload': {
                'query': query,
                'variables': {}
            }
        }))

        # Wait for next or complete
        try:
            msg = await asyncio.wait_for(ws.recv(), timeout=timeout)
            data = json.loads(msg)
            if data.get('type') == 'next' and data.get('id') == sub_id:
                print('Received event payload:')
                print(json.dumps(data.get('payload'), indent=2))
                # Close subscription politely
                await ws.send(json.dumps({'id': sub_id, 'type': 'complete'}))
                return 0
            else:
                print('Received message:', data)
                return 1
        except asyncio.TimeoutError:
            print(f'No event received within {timeout} seconds')
            return 2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='ws://localhost:8001/graphql')
    parser.add_argument('--query', default='subscription { resourceEvents { eventType resourceType resourceId resource timestamp } }')
    parser.add_argument('--auth-token', default=None)
    parser.add_argument('--timeout', type=int, default=30)
    args = parser.parse_args()

    code = asyncio.run(run_subscription(args.url, args.query, args.auth_token, args.timeout))
    sys.exit(code)


if __name__ == '__main__':
    main()
