import redis.asyncio as redis
import os

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

async def save_query(session_id: str, query: str):
    try:
        key = f"session:{session_id}:queries"
        await redis_client.rpush(key, query)
        print("Session saved successfully...")
    except Exception as e:
        print("Failed to save the query due to ",str(e))
