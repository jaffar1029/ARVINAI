"""
Redis client for caching and rate limiting with in-memory fallback.
"""

import json
from datetime import datetime, timedelta
from typing import Any, Optional

import redis
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.config import settings

# Global fallback cache
FALLBACK_CACHE = {}
FALLBACK_CACHE_LIMIT = 500

class BaseCache:
    """Base interface for cache implementations."""
    def get(self, key: str) -> Any | None: ...
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool: ...
    def delete(self, key: str) -> bool: ...
    def exists(self, key: str) -> bool: ...

class RedisCache(BaseCache):
    """Redis caching utility with retries."""

    def __init__(self, client: redis.Redis):
        self.client = client

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.1, min=0.1, max=1.0),
        retry=retry_if_exception_type((redis.ConnectionError, redis.TimeoutError)),
        reraise=False
    )
    def get(self, key: str) -> Any | None:
        """Get value from cache."""
        try:
            value = self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Redis GET error for key {key}: {e}")
            return None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.1, min=0.1, max=1.0),
        retry=retry_if_exception_type((redis.ConnectionError, redis.TimeoutError)),
        reraise=False
    )
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value in cache with TTL in seconds."""
        try:
            self.client.setex(key, timedelta(seconds=ttl), json.dumps(value))
            return True
        except Exception as e:
            logger.error(f"Redis SET error for key {key}: {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        try:
            self.client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Redis DELETE error for key {key}: {e}")
            return False

    def exists(self, key: str) -> bool:
        """Check if key exists."""
        try:
            return self.client.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis EXISTS error for key {key}: {e}")
            return False

class MemoryCache(BaseCache):
    """In-memory caching utility (fallback)."""

    def __init__(self):
        self._store = FALLBACK_CACHE

    def _cleanup(self):
        """Remove expired items and enforce limit."""
        now = datetime.now()
        # Remove expired
        keys_to_remove = [k for k, v in self._store.items() if v[1] < now]
        for k in keys_to_remove:
            del self._store[k]
        
        # Enforce limit (simple FIFO-ish if needed, but just clearing oldest is fine)
        if len(self._store) > FALLBACK_CACHE_LIMIT:
            # Remove 20% of items to make space
            keys = list(self._store.keys())[:int(FALLBACK_CACHE_LIMIT * 0.2)]
            for k in keys:
                del self._store[k]

    def get(self, key: str) -> Any | None:
        """Get value from cache."""
        if key in self._store:
            value_json, expiry = self._store[key]
            if datetime.now() > expiry:
                del self._store[key]
                return None
            return json.loads(value_json)
        return None

    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value in cache with TTL in seconds."""
        try:
            self._cleanup()
            expiry = datetime.now() + timedelta(seconds=ttl)
            self._store[key] = (json.dumps(value), expiry)
            return True
        except Exception as e:
            logger.error(f"MemoryCache SET error for key {key}: {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        if key in self._store:
            del self._store[key]
            return True
        return False

    def exists(self, key: str) -> bool:
        """Check if key exists."""
        if key in self._store:
            _, expiry = self._store[key]
            if datetime.now() > expiry:
                del self._store[key]
                return False
            return True
        return False

class RateLimiter:
    """Rate limiting utility."""
    def check_limit(self, key: str, limit: int, window: int = 60) -> bool: ...
    def get_remaining(self, key: str, limit: int) -> int: ...

class RedisRateLimiter(RateLimiter):
    def __init__(self, client: redis.Redis):
        self.client = client

    def check_limit(self, key: str, limit: int, window: int = 60) -> bool:
        try:
            current = self.client.get(key)
            if current is None:
                self.client.setex(key, timedelta(seconds=window), 1)
                return True
            if int(current) >= limit:
                return False
            self.client.incr(key)
            return True
        except Exception as e:
            logger.error(f"Redis RateLimiter error: {e}")
            return True # Fail open

    def get_remaining(self, key: str, limit: int) -> int:
        try:
            current = self.client.get(key)
            return max(0, limit - int(current)) if current else limit
        except Exception:
            return limit

class MemoryRateLimiter(RateLimiter):
    def __init__(self):
        self._counts = {}

    def check_limit(self, key: str, limit: int, window: int = 60) -> bool:
        now = datetime.now()
        if key not in self._counts:
            self._counts[key] = (1, now)
            return True
        
        count, start_time = self._counts[key]
        if now - start_time > timedelta(seconds=window):
            self._counts[key] = (1, now)
            return True
            
        if count >= limit:
            return False
            
        self._counts[key] = (count + 1, start_time)
        return True

    def get_remaining(self, key: str, limit: int) -> int:
        now = datetime.now()
        if key not in self._counts:
            return limit
        count, start_time = self._counts[key]
        if now - start_time > timedelta(seconds=60):
            return limit
        return max(0, limit - count)

# Initialize
redis_client_instance = None
cache: BaseCache
rate_limiter: RateLimiter
REDIS_AVAILABLE = False

try:
    logger.info(f"Connecting to Redis at {settings.REDIS_URL}...")
    redis_client_instance = redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=2,
        socket_keepalive=True
    )
    redis_client_instance.ping()
    REDIS_AVAILABLE = True
    cache = RedisCache(redis_client_instance)
    rate_limiter = RedisRateLimiter(redis_client_instance)
    logger.info("✅ Connected to Redis successfully")
except Exception as e:
    logger.warning(f"⚠️ Redis connection failed: {e}")
    logger.warning("⚠️ Switching to IN-MEMORY fallback cache")
    REDIS_AVAILABLE = False
    cache = MemoryCache()
    rate_limiter = MemoryRateLimiter()
