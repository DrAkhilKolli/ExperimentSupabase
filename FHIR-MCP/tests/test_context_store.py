import asyncio
from datetime import datetime

import pytest

from fhir_mcp.context_store import ContextStore


@pytest.mark.asyncio
async def test_context_store_records_session_and_history(tmp_path):
    db_path = tmp_path / "context.db"
    store = ContextStore(f"sqlite+aiosqlite:///{db_path}")
    await store.initialize()

    payload = {"patient": "123"}
    result = {"status": "ok", "timestamp": datetime.utcnow().isoformat()}
    await store.record_invocation(
        user_id="user-1",
        session_id="session-1",
        tool_name="searchPatient",
        payload=payload,
        result=result,
        correlation_id="corr-1",
    )

    snapshot = await store.fetch_session(user_id="user-1", session_id="session-1")
    assert snapshot is not None
    assert snapshot.last_tool == "searchPatient"
    assert snapshot.last_payload == payload
    assert snapshot.last_result == result

    history = await store.recent_history(user_id="user-1", session_id="session-1")
    assert len(history) == 1
    assert history[0].tool_name == "searchPatient"

    await store.dispose()


@pytest.mark.asyncio
async def test_context_store_caches_with_expiry(tmp_path):
    db_path = tmp_path / "cache.db"
    store = ContextStore(f"sqlite+aiosqlite:///{db_path}", cache_ttl_seconds=1)
    await store.initialize()

    payload = {"patient": "999"}
    response = {"bundle": []}

    await store.cache_response(tool_name="searchPatient", payload=payload, response=response)
    cached = await store.get_cached_response(tool_name="searchPatient", payload=payload)
    assert cached == response

    await asyncio.sleep(1.1)
    expired = await store.get_cached_response(tool_name="searchPatient", payload=payload)
    assert expired is None

    await store.dispose()
