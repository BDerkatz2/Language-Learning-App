# Backend baseline

Use Python 3.11 in a virtual environment:

```powershell
python -m pip install -c constraints-baseline.txt -r requirements.txt -r requirements-test.txt
python -m pip check
$env:TEST_DATABASE_URL = 'postgresql+asyncpg://test:test@localhost:5432/test_language_learning'
python -m pytest tests/unit tests/integration -q
```

Use a dedicated PostgreSQL database whose name starts with `test_`. Each test creates a uniquely named schema and removes only that schema. No test fixture drops existing public tables. The integration suite fakes the external content provider while exercising real application routes, signed tokens, and PostgreSQL persistence.

The constraints file records the 47 direct dependencies used for this Python 3.11 baseline. It is not a complete transitive lockfile. In restricted Windows environments, pip's `--no-cache-dir --keyring-provider disabled --no-build-isolation` options were needed to complete installation; install `wheel` first if using that fallback.

To verify migrations, point POSTGRES_SERVER, POSTGRES_USER, POSTGRES_PASSWORD and POSTGRES_DB at a separate disposable database, then run:

```powershell
python -m alembic upgrade head
python -m scripts.check_migrated_schema
```

The read-only schema check verifies that all mapped tables and columns can be selected. On the disposable database, rollback to base and re-upgrade were also verified. Do not run the destructive rollback check on an existing application database.

The initial migration previously did nothing, so a fresh database failed before creating gamification tables. It now contains frozen core-table DDL. Databases already stamped at that revision will not rerun it. Later migrations add the omitted lessons table and vocabulary scheduling columns. Existing databases created with `create_all()` may already contain these objects: compare their actual schema and Alembic state before deploying these migrations. No existing application database was migrated in this work.
