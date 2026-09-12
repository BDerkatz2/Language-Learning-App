"""Fix language_code column size"""
import asyncio
import asyncpg


async def fix_column_sizes():
    conn = await asyncpg.connect('postgresql://postgres:postgres@localhost/language_learning')

    print("🔄 Increasing language_code column sizes...")

    await conn.execute('ALTER TABLE language_profiles ALTER COLUMN language_code TYPE VARCHAR(20)')
    print("✅ Fixed language_profiles")

    await conn.execute('ALTER TABLE user_language_progress ALTER COLUMN language_code TYPE VARCHAR(20)')
    print("✅ Fixed user_language_progress")

    await conn.execute('ALTER TABLE learning_goals ALTER COLUMN language_code TYPE VARCHAR(20)')
    print("✅ Fixed learning_goals")

    await conn.execute('ALTER TABLE vocabulary_progress ALTER COLUMN language_code TYPE VARCHAR(20)')
    print("✅ Fixed vocabulary_progress")

    await conn.close()
    print("\n✅ All columns updated to VARCHAR(20)")


if __name__ == "__main__":
    asyncio.run(fix_column_sizes())
