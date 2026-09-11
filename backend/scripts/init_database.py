"""
Complete Database Initialization Script
Run this to set up PostgreSQL, MongoDB, and Redis for 305-language support
"""

import asyncio
import asyncpg
import os
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis
from app.core.mongodb_schema import initialize_mongodb_collections
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)


async def test_postgresql_connection():
    """Test PostgreSQL connection"""
    try:
        db_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost/language_learning")
        conn = await asyncpg.connect(db_url)
        version = await conn.fetchval("SELECT version()")
        await conn.close()
        print(f"{Fore.GREEN}✅ PostgreSQL connected: {version[:50]}...{Style.RESET_ALL}")
        return True
    except Exception as e:
        print(f"{Fore.RED}❌ PostgreSQL connection failed: {e}{Style.RESET_ALL}")
        return False


async def test_mongodb_connection():
    """Test MongoDB connection"""
    try:
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        client = AsyncIOMotorClient(mongo_url)
        await client.server_info()  # Will raise exception if can't connect
        db_name = os.getenv("MONGODB_DB", "language_learning")
        db = client[db_name]
        print(f"{Fore.GREEN}✅ MongoDB connected: {mongo_url} (db: {db_name}){Style.RESET_ALL}")
        return True, client, db
    except Exception as e:
        print(f"{Fore.RED}❌ MongoDB connection failed: {e}{Style.RESET_ALL}")
        return False, None, None


async def test_redis_connection():
    """Test Redis connection"""
    try:
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        redis_client = await aioredis.from_url(redis_url)
        await redis_client.ping()
        print(f"{Fore.GREEN}✅ Redis connected: {redis_url}{Style.RESET_ALL}")
        return True
    except Exception as e:
        print(f"{Fore.RED}❌ Redis connection failed: {e}{Style.RESET_ALL}")
        return False


async def run_postgresql_migrations():
    """Run Alembic migrations"""
    print(f"\n{Fore.CYAN}🔄 Running PostgreSQL migrations...{Style.RESET_ALL}")

    import subprocess
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print(f"{Fore.GREEN}✅ Migrations applied successfully{Style.RESET_ALL}")
        print(result.stdout)
        return True
    else:
        print(f"{Fore.RED}❌ Migration failed:{Style.RESET_ALL}")
        print(result.stderr)
        return False


async def initialize_mongodb(db):
    """Initialize MongoDB collections and indexes"""
    print(f"\n{Fore.CYAN}🔄 Initializing MongoDB collections...{Style.RESET_ALL}")
    try:
        await initialize_mongodb_collections(db)
        return True
    except Exception as e:
        print(f"{Fore.RED}❌ MongoDB initialization failed: {e}{Style.RESET_ALL}")
        return False


async def setup_redis_keys():
    """Set up initial Redis configuration"""
    print(f"\n{Fore.CYAN}🔄 Setting up Redis configuration...{Style.RESET_ALL}")
    try:
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        redis_client = await aioredis.from_url(redis_url)

        # Set default cache TTL configurations
        await redis_client.setex("config:cache:user_session_ttl", 86400, "3600")  # 1 hour
        await redis_client.setex("config:cache:ai_context_ttl", 86400, "1800")  # 30 minutes
        await redis_client.setex("config:cache:content_ttl", 86400, "7200")  # 2 hours

        print(f"{Fore.GREEN}✅ Redis configuration complete{Style.RESET_ALL}")
        await redis_client.close()
        return True
    except Exception as e:
        print(f"{Fore.RED}❌ Redis setup failed: {e}{Style.RESET_ALL}")
        return False


async def populate_languages():
    """Populate language_profiles table"""
    print(f"\n{Fore.CYAN}🔄 Populating language profiles...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}⚠️  You need to run: python scripts/populate_language_profiles.py{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}   (After updating it with all 305 languages from Flutter){Style.RESET_ALL}")
    return True


async def verify_setup():
    """Verify the setup is complete"""
    print(f"\n{Fore.CYAN}🔍 Verifying setup...{Style.RESET_ALL}")

    try:
        # Check PostgreSQL tables
        db_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost/language_learning")
        conn = await asyncpg.connect(db_url)

        tables = await conn.fetch("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)

        expected_tables = [
            'language_profiles',
            'user_language_progress',
            'ai_conversations',
            'learning_goals',
            'vocabulary_progress'
        ]

        print(f"\n{Fore.CYAN}📊 PostgreSQL Tables:{Style.RESET_ALL}")
        for table in tables:
            table_name = table['table_name']
            is_new = table_name in expected_tables
            icon = "🆕" if is_new else "📄"
            color = Fore.GREEN if is_new else Fore.WHITE
            print(f"  {icon} {color}{table_name}{Style.RESET_ALL}")

        # Check indexes
        indexes = await conn.fetch("""
            SELECT tablename, indexname
            FROM pg_indexes
            WHERE schemaname = 'public'
            AND tablename IN ('user_language_progress', 'ai_conversations', 'vocabulary_progress')
            ORDER BY tablename, indexname
        """)

        print(f"\n{Fore.CYAN}🔍 Key Indexes Created:{Style.RESET_ALL}")
        current_table = None
        for idx in indexes:
            if idx['tablename'] != current_table:
                current_table = idx['tablename']
                print(f"\n  {Fore.YELLOW}{current_table}:{Style.RESET_ALL}")
            print(f"    • {idx['indexname']}")

        await conn.close()

        # Check MongoDB collections
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        client = AsyncIOMotorClient(mongo_url)
        db = client[os.getenv("MONGODB_DB", "language_learning")]

        collections = await db.list_collection_names()
        print(f"\n{Fore.CYAN}📚 MongoDB Collections:{Style.RESET_ALL}")
        for coll in collections:
            print(f"  📦 {coll}")

        return True

    except Exception as e:
        print(f"{Fore.RED}❌ Verification failed: {e}{Style.RESET_ALL}")
        return False


async def main():
    """Main initialization flow"""
    print(f"""
{Fore.CYAN}{'=' * 70}
{Fore.YELLOW}  Language Learning App - Database Initialization
{Fore.YELLOW}  Supporting 305 Languages with AI Personalization
{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}
    """)

    # Step 1: Test connections
    print(f"\n{Fore.CYAN}Step 1: Testing database connections...{Style.RESET_ALL}")
    pg_ok = await test_postgresql_connection()
    mongo_ok, mongo_client, mongo_db = await test_mongodb_connection()
    redis_ok = await test_redis_connection()

    if not all([pg_ok, mongo_ok, redis_ok]):
        print(f"\n{Fore.RED}❌ Some database connections failed. Please check your configuration.{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}Configuration (from environment variables):{Style.RESET_ALL}")
        print(f"  DATABASE_URL: {os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost/language_learning')}")
        print(f"  MONGODB_URL: {os.getenv('MONGODB_URL', 'mongodb://localhost:27017')}")
        print(f"  REDIS_URL: {os.getenv('REDIS_URL', 'redis://localhost:6379')}")
        return

    # Step 2: Run PostgreSQL migrations
    print(f"\n{Fore.CYAN}Step 2: Running PostgreSQL migrations...{Style.RESET_ALL}")
    migrations_ok = await run_postgresql_migrations()

    if not migrations_ok:
        print(f"{Fore.RED}❌ Migrations failed. Fix errors and try again.{Style.RESET_ALL}")
        return

    # Step 3: Initialize MongoDB
    if mongo_ok and mongo_db:
        print(f"\n{Fore.CYAN}Step 3: Initializing MongoDB...{Style.RESET_ALL}")
        mongo_init_ok = await initialize_mongodb(mongo_db)
    else:
        mongo_init_ok = False

    # Step 4: Setup Redis
    print(f"\n{Fore.CYAN}Step 4: Setting up Redis...{Style.RESET_ALL}")
    redis_setup_ok = await setup_redis_keys()

    # Step 5: Populate languages (manual step)
    print(f"\n{Fore.CYAN}Step 5: Language profiles...{Style.RESET_ALL}")
    await populate_languages()

    # Step 6: Verify setup
    if all([pg_ok, mongo_init_ok, redis_setup_ok]):
        await verify_setup()

    # Summary
    print(f"\n{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✅ Database initialization complete!{Style.RESET_ALL}")
    print(f"\n{Fore.YELLOW}Next steps:{Style.RESET_ALL}")
    print(f"  1. Update scripts/populate_language_profiles.py with all 305 languages")
    print(f"  2. Run: python scripts/populate_language_profiles.py")
    print(f"  3. Start your FastAPI server")
    print(f"  4. Test the API endpoints")
    print(f"\n{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}")


if __name__ == "__main__":
    asyncio.run(main())
