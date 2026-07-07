
#JWT Authentication(Revoke Access Token)
#pip install aioredis

from redis import asyncio as aioredis
from source.config import Config

JTI_EXPIRY = 3600 #in seconds

# token_blocklist = aioredis.StrictRedis(
#     host=Config.REDIS_HOST,
#     port=Config.REDIS_PORT,
#     db=0
# )
token_blocklist = aioredis.from_url(Config.REDIS_URL)


async def add_jti_to_blocklist(jti: str) -> None:
    await token_blocklist.set(
        name=jti,
        value="",
        ex=JTI_EXPIRY
    )

#to check if our token exist in our blocklist
async def token_in_blocklist(jti: str) -> bool:
    result = await token_blocklist.get(jti)

    return result is not None