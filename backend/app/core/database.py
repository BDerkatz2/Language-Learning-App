from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
from typing import AsyncGenerator

from app.core.config import settings

# PostgreSQL
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
    pool_size=20,              # Number of connections to maintain
    max_overflow=10,           # Additional connections beyond pool_size
    pool_timeout=30,           # Seconds to wait for connection
    pool_recycle=3600,         # Recycle connections after 1 hour
    pool_pre_ping=True,        # Verify connections before using
)

async_session_maker = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

# MongoDB
mongo_client: AsyncIOMotorClient = None
mongo_db = None

# Redis
redis_client: aioredis.Redis = None


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for PostgreSQL database sessions"""
    async with async_session_maker() as session:
        yield session


def get_mongo_db():
    """Dependency for MongoDB database"""
    return mongo_db


def get_redis() -> aioredis.Redis:
    """Dependency for Redis client"""
    return redis_client


async def init_databases():
    """Initialize all database connections"""
    global mongo_client, mongo_db, redis_client

    # Create PostgreSQL tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # MongoDB
    mongo_client = AsyncIOMotorClient(settings.MONGODB_URL)
    mongo_db = mongo_client[settings.MONGODB_DB]

    # Redis
    redis_client = await aioredis.from_url(
        f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
        encoding="utf-8",
        decode_responses=True
    )

    print("✓ Database connections initialized")
    print("✓ PostgreSQL tables created")


async def close_databases():
    """Close all database connections"""
    global mongo_client, redis_client

    if mongo_client:
        mongo_client.close()

    if redis_client:
        await redis_client.close()

    print("✓ Database connections closed")
