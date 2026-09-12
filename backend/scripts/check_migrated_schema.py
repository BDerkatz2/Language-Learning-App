"""Read-only check that every mapped column exists after Alembic upgrade.

Run from backend/ with its normal POSTGRES_* configuration.
This does not create tables or repair a database.
"""
import asyncio

from sqlalchemy import select

import app.models  # noqa: F401 -- register the complete model graph
from app.core.database import Base, engine


async def main():
    try:
        async with engine.connect() as connection:
            for table in Base.metadata.sorted_tables:
                await connection.execute(select(table).limit(0))
        print(f"All {len(Base.metadata.tables)} mapped tables and columns are readable")
    finally:
        await engine.dispose()


if __name__ == '__main__':
    asyncio.run(main())
