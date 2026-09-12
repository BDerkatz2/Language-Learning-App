"""Test MongoDB connection"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient


async def test():
    # Try without auth first
    try:
        client = AsyncIOMotorClient('mongodb://localhost:27017')
        dbs = await client.list_database_names()
        print('✅ Connected without auth. Databases:', dbs)
        client.close()
        return True
    except Exception as e:
        print('❌ No-auth failed:', str(e))
        client.close()
        return False


if __name__ == "__main__":
    asyncio.run(test())
