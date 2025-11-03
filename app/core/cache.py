from redis import asyncio as aioredis
from .config import REDIS_URL, CACHE_TTL

_redis_client = None

async def get_client():
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(REDIS_URL, decode_responses=True)
    return _redis_client

def cache_key(city: str, unit: str) -> str:
    key_city = city.strip().lower()
    unit = unit.strip().lower()
    return f"weather:{key_city}:{unit}"

async def get_cached(city: str, unit: str):
    client = await get_client()
    return await client.get(cache_key(city, unit))

async def set_cached(city: str, unit: str, payload: str, ttl: int = CACHE_TTL):
    client = await get_client()
    await client.set(cache_key(city, unit), payload, ex=ttl)
