"""Pytest fixtures and configuration"""
import pytest
import asyncio
import os
from uuid import uuid4
from sqlalchemy import text
from sqlalchemy.engine import make_url
from typing import AsyncGenerator
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from datetime import datetime

from app.main import app
from app.core.database import Base, get_db
from app.models.user import User
from app.models.spaced_repetition import ReviewItem


# Test database URL
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


@pytest.fixture(scope="function")
async def engine():
    """Create test database engine"""
    if not TEST_DATABASE_URL:
        pytest.fail("Set TEST_DATABASE_URL to a dedicated PostgreSQL test database")
    url = make_url(TEST_DATABASE_URL)
    if url.drivername != "postgresql+asyncpg" or not (url.database or "").startswith("test_"):
        pytest.fail("TEST_DATABASE_URL must use asyncpg and a database named test_...")
    # Each test owns a new schema; never drop tables from an existing schema.
    schema = "test_" + uuid4().hex
    engine = create_async_engine(
        TEST_DATABASE_URL, echo=False, poolclass=NullPool,
        connect_args={"server_settings": {"search_path": schema}},
    )
    try:
        async with engine.begin() as conn:
            await conn.execute(text(f'CREATE SCHEMA "{schema}"'))
            await conn.run_sync(Base.metadata.create_all)
        yield engine
    finally:
        try:
            async with engine.begin() as conn:
                await conn.execute(text(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE'))
        finally:
            await engine.dispose()


@pytest.fixture
async def db_session(engine) -> AsyncGenerator[AsyncSession, None]:
    """Create database session for testing"""
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create test user"""
    user = User(
        id="test-user-123",
        email="test@example.com",
        full_name="Test User",
        native_language="en",
        target_languages=["zh-CN"],
        hashed_password="test_hash",
        is_active=True
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def test_review_item(db_session: AsyncSession, test_user: User) -> ReviewItem:
    """Create test review item"""
    item = ReviewItem(
        user_id=test_user.id,
        language="zh-CN",
        item_type="word",
        content="你好",
        translation="Hello",
        ease_factor=2.5,
        interval=1,
        next_review=datetime.utcnow(),
        consecutive_correct=0,
        consecutive_incorrect=0,
        review_count=0
    )
    db_session.add(item)
    await db_session.commit()
    await db_session.refresh(item)
    return item


@pytest.fixture
async def async_client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create async HTTP client for testing"""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        async with AsyncClient(app=app, base_url="http://test") as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def auth_headers(test_user: User) -> dict:
    """Create authentication headers"""
    from app.services.auth_service import AuthService
    token = AuthService(None).create_access_token(
        {"sub": test_user.id, "email": test_user.email}
    )
    return {
        "Authorization": f"Bearer {token}"
    }
