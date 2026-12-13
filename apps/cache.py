import hashlib
import os

from redis.asyncio import Redis
from redis.exceptions import RedisError

from .core import Plan


async def cache_plan(scope: str, plan: Plan | None = None) -> Plan | None:
    url = os.getenv("REDIS_URL")
    if not url:
        return None
    key = "plan:" + hashlib.sha256(scope.encode()).hexdigest()
    try:
        async with Redis.from_url(
            url, socket_timeout=0.4, socket_connect_timeout=0.4
        ) as db:
            if plan is not None:
                await db.setex(key, 300, plan.model_dump_json())
            else:
                value = await db.get(key)
                if value:
                    return Plan.model_validate_json(value)
    except (RedisError, ValueError, OSError):
        return None
    return None
