# Database Migrations with Alembic

## Overview

This project uses Alembic for database schema versioning and migrations. All database changes should be tracked through migration files.

## Quick Start

### PowerShell (Windows)
```powershell
# Load migration commands
. .\backend\scripts\db_migrations.ps1

# Apply migrations
db-upgrade

# Create new migration
db-migrate "Add user preferences table"
```

### Bash (Linux/Mac)
```bash
# Load migration commands
source backend/scripts/db_migrations.sh

# Apply migrations
db-upgrade

# Create new migration
db-migrate "Add user preferences table"
```

---

## Migration Commands

### Apply Migrations

```bash
# Apply all pending migrations
docker exec language_learning_backend alembic upgrade head

# Apply migrations up to a specific revision
docker exec language_learning_backend alembic upgrade <revision>

# Apply migrations one at a time
docker exec language_learning_backend alembic upgrade +1
```

### Rollback Migrations

```bash
# Rollback one migration
docker exec language_learning_backend alembic downgrade -1

# Rollback to a specific revision
docker exec language_learning_backend alembic downgrade <revision>

# Rollback all migrations
docker exec language_learning_backend alembic downgrade base
```

### Create New Migration

```bash
# Auto-generate migration from model changes
docker exec language_learning_backend alembic revision --autogenerate -m "Description of changes"

# Create empty migration (manual)
docker exec language_learning_backend alembic revision -m "Description"
```

### View Migration Status

```bash
# Show current database revision
docker exec language_learning_backend alembic current

# Show migration history
docker exec language_learning_backend alembic history

# Show verbose history with details
docker exec language_learning_backend alembic history --verbose
```

### Advanced Commands

```bash
# Show SQL without executing
docker exec language_learning_backend alembic upgrade head --sql

# Mark database as being at a specific revision (without running migrations)
docker exec language_learning_backend alembic stamp head

# Show heads (latest revisions)
docker exec language_learning_backend alembic heads

# Show branches
docker exec language_learning_backend alembic branches
```

---

## Migration File Structure

```
backend/
├── alembic/
│   ├── versions/
│   │   ├── 20260107_0106-601469ba83db_initial_migration_user_tables.py
│   │   └── 20260107_0110-002_gamification_add_gamification_tables.py
│   ├── env.py          # Alembic environment configuration
│   ├── README          # Alembic documentation
│   └── script.py.mako  # Template for new migrations
├── alembic.ini         # Alembic configuration
└── app/
    └── models/
        ├── user.py           # User-related models
        └── gamification.py   # Gamification models
```

---

## Current Migrations

### Migration 001: Initial Tables (601469ba83db)
**Created:** 2026-01-07 01:06

**Tables:**
- `users` - User accounts
- `learning_plans` - Personalized study plans
- `user_progress` - Lesson completion tracking
- `speech_analyses` - Speech recognition results
- `writing_submissions` - Writing practice submissions
- `user_achievements` - Achievement unlocks
- `challenges` - User challenges

### Migration 002: Gamification Tables (002_gamification)
**Created:** 2026-01-07 01:10

**Tables:**
- `gamification_stats` - User XP, level, streaks
- `xp_transactions` - XP award audit trail

**Indexes:**
- `ix_gamification_stats_user_id` - Fast user lookups
- `ix_gamification_stats_total_xp` - Leaderboard queries
- `ix_xp_transactions_user_id` - User XP history
- `ix_xp_transactions_created_at` - Time-based queries

---

## Creating a New Migration

### 1. Modify Models

Edit or create model files in `backend/app/models/`:

```python
# backend/app/models/user.py

class UserPreferences(Base):
    __tablename__ = "user_preferences"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    theme = Column(String, default="light")
    notifications_enabled = Column(Boolean, default=True)
```

### 2. Import Models in env.py

Update `backend/alembic/env.py`:

```python
from app.models.user import (
    User,
    LearningPlan,
    UserPreferences  # Add new model
)
```

### 3. Generate Migration

```bash
docker exec language_learning_backend alembic revision --autogenerate -m "Add user preferences table"
```

### 4. Review Migration

Check the generated file in `backend/alembic/versions/`:

```python
def upgrade() -> None:
    op.create_table(
        'user_preferences',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), nullable=False),
        sa.Column('theme', sa.String(), nullable=True),
        sa.Column('notifications_enabled', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
```

### 5. Apply Migration

```bash
docker exec language_learning_backend alembic upgrade head
```

---

## Best Practices

### 1. Always Review Auto-generated Migrations
Auto-generate is helpful but not perfect. Always review the generated SQL.

### 2. Use Descriptive Migration Names
```bash
# Good
alembic revision -m "Add user preferences table"
alembic revision -m "Add index on user_email"

# Bad
alembic revision -m "Update"
alembic revision -m "Fix"
```

### 3. Test Migrations Locally First
```bash
# Apply migration
docker exec language_learning_backend alembic upgrade head

# Test rollback
docker exec language_learning_backend alembic downgrade -1

# Re-apply
docker exec language_learning_backend alembic upgrade head
```

### 4. Include Both Upgrade and Downgrade
Always implement `downgrade()` to enable rollbacks:

```python
def upgrade() -> None:
    op.create_table('example', ...)

def downgrade() -> None:
    op.drop_table('example')
```

### 5. Use Transactions
Alembic automatically uses transactions, but be aware of operations that don't:

```python
# These operations may not be transactional
op.create_index('idx_name', 'table', ['column'], postgresql_concurrently=True)
```

### 6. Handle Data Migrations Carefully
When migrating data, use `op.execute()`:

```python
def upgrade() -> None:
    # Add new column
    op.add_column('users', sa.Column('full_name', sa.String()))
    
    # Migrate data
    op.execute("""
        UPDATE users 
        SET full_name = first_name || ' ' || last_name
        WHERE full_name IS NULL
    """)
    
    # Drop old columns
    op.drop_column('users', 'first_name')
    op.drop_column('users', 'last_name')
```

---

## Troubleshooting

### Problem: Migration fails with "table already exists"

**Solution:** The database is out of sync with migrations.

```bash
# Option 1: Stamp current state
docker exec language_learning_backend alembic stamp head

# Option 2: Drop and recreate (DEVELOPMENT ONLY!)
docker-compose down -v
docker-compose up -d
docker exec language_learning_backend alembic upgrade head
```

### Problem: Can't import models in migrations

**Solution:** Check `alembic/env.py` has correct imports and path setup:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

### Problem: "No module named 'psycopg2'"

**Solution:** Install psycopg2-binary:

```bash
docker exec language_learning_backend pip install psycopg2-binary
```

### Problem: Async models with synchronous migrations

**Solution:** Use synchronous database URL in env.py:

```python
# Remove +asyncpg for migrations
config.set_main_option('sqlalchemy.url', settings.DATABASE_URL.replace('+asyncpg', ''))
```

---

## Migration Workflow

```mermaid
graph TD
    A[Modify Models] --> B[Update env.py imports]
    B --> C[Generate Migration]
    C --> D[Review Migration File]
    D --> E{Looks Good?}
    E -->|No| F[Edit Migration Manually]
    E -->|Yes| G[Apply Migration]
    F --> G
    G --> H[Test in Dev]
    H --> I{Works?}
    I -->|No| J[Rollback & Fix]
    I -->|Yes| K[Commit to Git]
    J --> D
    K --> L[Deploy to Production]
```

---

## Database Schema Version Control

### Development Workflow

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/add-user-preferences
   ```

2. **Modify Models**
   ```python
   # Edit app/models/user.py
   ```

3. **Generate Migration**
   ```bash
   docker exec language_learning_backend alembic revision --autogenerate -m "Add user preferences"
   ```

4. **Test Migration**
   ```bash
   docker exec language_learning_backend alembic upgrade head
   docker exec language_learning_backend alembic downgrade -1
   docker exec language_learning_backend alembic upgrade head
   ```

5. **Commit Changes**
   ```bash
   git add app/models/ alembic/versions/
   git commit -m "Add user preferences table"
   ```

### Production Deployment

1. **Backup Database**
   ```bash
   docker exec postgres pg_dump -U postgres language_learning > backup.sql
   ```

2. **Apply Migrations**
   ```bash
   docker exec language_learning_backend alembic upgrade head
   ```

3. **Verify**
   ```bash
   docker exec language_learning_backend alembic current
   ```

---

## Configuration

### alembic.ini

```ini
[alembic]
script_location = alembic
file_template = %%(year)d%%(month).2d%%(day).2d_%%(hour).2d%%(minute).2d-%%(rev)s_%%(slug)s

# Database URL (overridden by env.py)
sqlalchemy.url = postgresql+asyncpg://postgres:postgres@postgres/language_learning
```

### alembic/env.py

```python
# Import app configuration
from app.core.config import settings

# Override database URL for synchronous migrations
config.set_main_option('sqlalchemy.url', settings.DATABASE_URL.replace('+asyncpg', ''))

# Import all models for autogenerate
from app.models.user import User, LearningPlan
from app.models.gamification import GamificationStats

# Set metadata
target_metadata = Base.metadata
```

---

## Resources

- **Alembic Documentation:** https://alembic.sqlalchemy.org/
- **SQLAlchemy Documentation:** https://docs.sqlalchemy.org/
- **Migration Tutorial:** https://alembic.sqlalchemy.org/en/latest/tutorial.html

---

**Last Updated:** January 7, 2026  
**Current Migration:** 002_gamification  
**Database Version:** PostgreSQL 16
