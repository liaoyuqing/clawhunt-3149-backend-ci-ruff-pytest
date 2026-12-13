"""Redis connectivity helper used by the readiness probe."""

from __future__ import annotations

import os

import redis


class CacheClient:
    """Thin wrapper around the Redis client configured through REDIS_URL."""

    def __init__(self, url: str | None = None) -> None:
        self._url = (url if url is not None else os.environ.get("REDIS_URL", "")).strip()
        self._client = redis.Redis.from_url(self._url, decode_responses=True) if self._url else None

    def ping(self) -> bool:
        """Return True when Redis answers a PING, False otherwise."""
        if self._client is None:
            return False
        try:
            return bool(self._client.ping())
        except redis.RedisError:
            return False

    def close(self) -> None:
        """Release the underlying connection pool."""
        if self._client is not None:
            self._client.close()
