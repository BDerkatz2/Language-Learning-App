"""Initialize MongoDB schema with collections and indexes"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.mongodb_schema import init_mongodb_schema
from app.core.config import settings


async def main():
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB]

    print("🔄 Initializing MongoDB schema...")
    await init_mongodb_schema(db)
    print("✅ MongoDB schema initialized successfully!")

    # Close connection
    client.close()


if __name__ == "__main__":
    asyncio.run(main())
