"""Async context store for persisting MCP session and query state."""

from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, Optional

from sqlalchemy import JSON, DateTime, Integer, String, UniqueConstraint, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for context store models."""


class SessionContext(Base):
    """Tracks the latest tool interaction per user session."""

    __tablename__ = "session_context"
    __table_args__ = (UniqueConstraint("user_id", "session_id", name="uq_session_user"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    session_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    last_tool: Mapped[Optional[str]] = mapped_column(String(255))
    last_payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    last_result: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    correlation_id: Mapped[Optional[str]] = mapped_column(String(255))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), index=True
    )


class QueryHistory(Base):
    """Immutable record of MCP tool invocations."""

    __tablename__ = "query_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    session_id: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    tool_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    result: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    correlation_id: Mapped[Optional[str]] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )


class CachedResponse(Base):
    """Cache for expensive FHIR search results."""

    __tablename__ = "cached_response"

    cache_key: Mapped[str] = mapped_column(String(512), primary_key=True)
    tool_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    response: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), index=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), index=True
    )


@dataclass(slots=True)
class ContextSnapshot:
    """Lightweight view returned to callers retrieving session context."""

    user_id: str
    session_id: str
    last_tool: Optional[str]
    last_payload: Optional[Dict[str, Any]]
    last_result: Optional[Dict[str, Any]]
    correlation_id: Optional[str]
    updated_at: datetime


class ContextStore:
    """Persisted context helper backed by an async SQLAlchemy engine."""

    def __init__(
        self,
        database_url: str,
        *,
        echo: bool = False,
        cache_ttl_seconds: int = 300,
    ) -> None:
        self._engine = create_async_engine(database_url, echo=echo, future=True)
        self._sessions = async_sessionmaker(self._engine, expire_on_commit=False)
        self._default_ttl = max(cache_ttl_seconds, 0)

    async def initialize(self) -> None:
        """Create database schema if it does not already exist."""

        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def dispose(self) -> None:
        """Dispose the underlying engine."""

        await self._engine.dispose()

    async def record_invocation(
        self,
        *,
        user_id: Optional[str],
        session_id: Optional[str],
        tool_name: str,
        payload: Optional[Dict[str, Any]] = None,
        result: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
    ) -> None:
        """Upsert the session snapshot and append a query history entry."""

        session_key = session_id or "default"
        async with self._sessions() as db:
            async with db.begin():
                await self._upsert_session(
                    db,
                    user_id=user_id or "anonymous",
                    session_id=session_key,
                    tool_name=tool_name,
                    payload=payload,
                    result=result,
                    correlation_id=correlation_id,
                )
                db.add(
                    QueryHistory(
                        user_id=user_id,
                        session_id=session_id,
                        tool_name=tool_name,
                        payload=payload,
                        result=result,
                        correlation_id=correlation_id,
                    )
                )

    async def fetch_session(
        self, *, user_id: str, session_id: str
    ) -> Optional[ContextSnapshot]:
        """Return the last recorded session details, if available."""

        stmt = select(SessionContext).where(
            SessionContext.user_id == user_id, SessionContext.session_id == session_id
        )
        async with self._sessions() as db:
            result = await db.scalar(stmt)
            if result is None:
                return None
            return ContextSnapshot(
                user_id=result.user_id,
                session_id=result.session_id,
                last_tool=result.last_tool,
                last_payload=result.last_payload,
                last_result=result.last_result,
                correlation_id=result.correlation_id,
                updated_at=result.updated_at,
            )

    async def recent_history(
        self,
        *,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        limit: int = 20,
    ) -> Iterable[QueryHistory]:
        """Yield recent history rows filtered by user and/or session."""

        stmt = select(QueryHistory).order_by(QueryHistory.created_at.desc()).limit(limit)
        if user_id:
            stmt = stmt.where(QueryHistory.user_id == user_id)
        if session_id:
            stmt = stmt.where(QueryHistory.session_id == session_id)
        async with self._sessions() as db:
            rows = (await db.execute(stmt)).scalars().all()
            return list(rows)

    async def cache_response(
        self,
        *,
        tool_name: str,
        payload: Dict[str, Any],
        response: Dict[str, Any],
        ttl_seconds: Optional[int] = None,
    ) -> None:
        """Persist a cache entry for repeated tool responses."""

        ttl = self._resolve_ttl(ttl_seconds)
        expires_at = self._expiry_from_ttl(ttl)
        cache_key, payload_hash = self._cache_components(tool_name, payload)

        async with self._sessions() as db:
            async with db.begin():
                db.merge(
                    CachedResponse(
                        cache_key=cache_key,
                        tool_name=tool_name,
                        payload_hash=payload_hash,
                        response=response,
                        expires_at=expires_at,
                    )
                )

    async def get_cached_response(
        self,
        *,
        tool_name: str,
        payload: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """Return a cached response if it exists and is fresh."""

        cache_key, _ = self._cache_components(tool_name, payload)
        stmt = select(CachedResponse).where(CachedResponse.cache_key == cache_key)
        async with self._sessions() as db:
            record = await db.scalar(stmt)
            if record is None:
                return None
            if record.expires_at and record.expires_at < datetime.now(timezone.utc):
                await self._delete_cache(cache_key)
                return None
            return record.response

    async def purge_expired_cache(self) -> None:
        """Remove stale cache entries."""

        stmt = select(CachedResponse.cache_key).where(
            CachedResponse.expires_at.is_not(None),
            CachedResponse.expires_at < datetime.now(timezone.utc),
        )
        async with self._sessions() as db:
            records = (await db.execute(stmt)).scalars().all()
        if not records:
            return
        await asyncio.gather(*(self._delete_cache(key) for key in records))

    async def _upsert_session(
        self,
        db: AsyncSession,
        *,
        user_id: str,
        session_id: str,
        tool_name: str,
        payload: Optional[Dict[str, Any]],
        result: Optional[Dict[str, Any]],
        correlation_id: Optional[str],
    ) -> None:
        stmt = select(SessionContext).where(
            SessionContext.user_id == user_id, SessionContext.session_id == session_id
        )
        existing = await db.scalar(stmt)
        if existing:
            existing.last_tool = tool_name
            existing.last_payload = payload
            existing.last_result = result
            existing.correlation_id = correlation_id
        else:
            db.add(
                SessionContext(
                    user_id=user_id,
                    session_id=session_id,
                    last_tool=tool_name,
                    last_payload=payload,
                    last_result=result,
                    correlation_id=correlation_id,
                )
            )

    async def _delete_cache(self, cache_key: str) -> None:
        async with self._sessions() as db:
            async with db.begin():
                record = await db.get(CachedResponse, cache_key)
                if record:
                    await db.delete(record)

    def _cache_components(self, tool_name: str, payload: Dict[str, Any]) -> tuple[str, str]:
        payload_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        return f"{tool_name}:{payload_hash}", payload_hash

    def _resolve_ttl(self, ttl_seconds: Optional[int]) -> int:
        if ttl_seconds is None:
            return self._default_ttl
        return max(ttl_seconds, 0)

    @staticmethod
    def _expiry_from_ttl(ttl_seconds: int) -> Optional[datetime]:
        if ttl_seconds == 0:
            return None
        return datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)


async def safe_initialize(store: ContextStore) -> None:
    """Initialize the store while swallowing SQL errors for resilience."""

    try:
        await store.initialize()
    except SQLAlchemyError as exc:  # pragma: no cover - defensive logging path
        # Import deferred to avoid circular logging dependencies here
        from loguru import logger
        logger.error(f"Context store initialization failed: {exc}")
