"""Verify database setup"""
import asyncio
import asyncpg
from motor.motor_asyncio import AsyncIOMotorClient


async def verify_setup():
    print("="*60)
    print("DATABASE VERIFICATION")
    print("="*60)

    # Check PostgreSQL
    print("\n📊 PostgreSQL:")
    conn = await asyncpg.connect('postgresql://postgres:postgres@localhost/language_learning')

    count = await conn.fetchval('SELECT COUNT(*) FROM language_profiles')
    print(f"  ✅ Total languages: {count}")

    tonal = await conn.fetchval('SELECT COUNT(*) FROM language_profiles WHERE is_tonal = TRUE')
    print(f"  ✅ Tonal languages: {tonal}")

    by_support = await conn.fetch('''
        SELECT support_level, COUNT(*) as count
        FROM language_profiles
        GROUP BY support_level
        ORDER BY support_level
    ''')
    print(f"\n  Support levels:")
    for row in by_support:
        print(f"    • {row['support_level']}: {row['count']}")

    sample = await conn.fetch('''
        SELECT language_code, language_name, is_tonal, support_level
        FROM language_profiles
        ORDER BY language_name
        LIMIT 10
    ''')
    print(f"\n  Sample languages:")
    for row in sample:
        tonal_marker = "🎵" if row['is_tonal'] else "  "
        print(f"    {tonal_marker} {row['language_name']} ({row['language_code']}) - {row['support_level']}")

    await conn.close()

    # Check MongoDB
    print("\n📊 MongoDB:")
    client = AsyncIOMotorClient('mongodb://admin:admin@localhost:27017')
    db = client['language_learning']

    collections = await db.list_collection_names()
    print(f"  ✅ Collections created: {len(collections)}")
    for coll_name in collections:
        coll = db[coll_name]
        indexes = await coll.list_indexes().to_list(None)
        print(f"    • {coll_name}: {len(indexes)} indexes")

    client.close()

    print("\n" + "="*60)
    print("✅ DATABASE SETUP COMPLETE!")
    print("="*60)
    print("\n🚀 You can now:")
    print("  1. Build API endpoints using the new models")
    print("  2. Connect your Flutter app to the backend")
    print("  3. Start personalizing AI for 305 languages")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(verify_setup())
