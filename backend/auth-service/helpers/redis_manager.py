"""
Redis integration — centralized access patterns.

Best practices:
- Always set TTL on ephemeral keys (OTP, rate limits, blacklist)
- Use namespaced keys via shared.constants.redis_keys
- Never store plaintext secrets (OTP codes, tokens) — store hashes/IDs only
- Prefer Redis for cache + rate limits; PostgreSQL remains source of truth
"""

from configs.redis import get_redis, redis_health_check

__all__ = ["get_redis", "redis_health_check"]
