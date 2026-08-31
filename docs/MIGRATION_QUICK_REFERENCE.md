# Quick Migration Reference

## Current Database State

**Revision:** 31c2bb1ee7b3 (head)  
**Tables:** 13  
**Last Updated:** January 7, 2026

### All Tables

1. ✅ `users` - User accounts (7 columns + 2 indexes)
2. ✅ `learning_plans` - Personalized study plans (7 columns + 2 indexes)
3. ✅ `user_progress` - Lesson completion tracking (7 columns + 3 indexes)
4. ✅ `speech_analyses` - Speech recognition results (11 columns + 3 indexes)
5. ✅ `writing_submissions` - Writing practice (8 columns + 3 indexes)
6. ✅ `user_achievements` - Achievement unlocks (4 columns + 2 indexes)
7. ✅ `challenges` - User challenges (10 columns + 5 indexes)
8. ✅ `gamification_stats` - User XP and levels (9 columns + 2 indexes)
9. ✅ `xp_transactions` - XP audit trail (6 columns + 2 indexes)
10. ✅ `user_preferences` - App settings (18 columns + 1 unique index)
11. ✅ `vocabulary_items` - Vocabulary tracking (21 columns + 3 indexes)
12. ✅ `vocabulary_reviews` - Review history (10 columns + 3 indexes)
13. ✅ `alembic_version` - Migration tracking (system table)

---

## Quick Commands

### View Status
```powershell
# Current version
docker exec language_learning_backend alembic current

# Migration history
docker exec language_learning_backend alembic history

# Verbose history
docker exec language_learning_backend alembic history --verbose
```

### Apply Migrations
```powershell
# Apply all pending
docker exec language_learning_backend alembic upgrade head

# Apply one at a time
docker exec language_learning_backend alembic upgrade +1

# Apply to specific revision
docker exec language_learning_backend alembic upgrade <revision_id>
```

### Rollback Migrations
```powershell
# Rollback one
docker exec language_learning_backend alembic downgrade -1

# Rollback to specific
docker exec language_learning_backend alembic downgrade <revision_id>

# Rollback all
docker exec language_learning_backend alembic downgrade base
```

### Create New Migrations
```powershell
# Auto-generate from model changes
docker exec language_learning_backend alembic revision --autogenerate -m "Description"

# Create empty (manual)
docker exec language_learning_backend alembic revision -m "Description"
```

### Database Inspection
```powershell
# List all tables
docker exec language_learning_postgres psql -U postgres -d language_learning -c "\dt"

# Show table structure
docker exec language_learning_postgres psql -U postgres -d language_learning -c "\d table_name"

# List indexes
docker exec language_learning_postgres psql -U postgres -d language_learning -c "\di"
```

---

## Helper Scripts

### Load PowerShell helpers
```powershell
. .\backend\scripts\db_migrations.ps1
```

**Available commands:**
- `db-upgrade` - Apply all pending migrations
- `db-downgrade` - Rollback one migration
- `db-current` - Show current revision
- `db-history` - Show migration history
- `db-migrate "message"` - Create new migration
- `db-stamp <rev>` - Mark database at revision
- `db-sql <rev>` - Show SQL without running
- `db-reset <rev>` - Reset to specific revision
- `db-help` - Show all commands

---

## Migration Workflow

### Standard Workflow
```powershell
# 1. Modify models
# Edit backend/app/models/*.py

# 2. Update env.py imports
# Add new models to backend/alembic/env.py

# 3. Generate migration
docker exec language_learning_backend alembic revision --autogenerate -m "Add feature"

# 4. Review migration file
# Check backend/alembic/versions/<timestamp>-<rev>_add_feature.py

# 5. Apply migration
docker exec language_learning_backend alembic upgrade head

# 6. Verify
docker exec language_learning_backend alembic current
```

### Test Migration Rollback
```powershell
# 1. Apply migration
docker exec language_learning_backend alembic upgrade head

# 2. Test rollback
docker exec language_learning_backend alembic downgrade -1

# 3. Verify database state
docker exec language_learning_backend alembic current

# 4. Re-apply
docker exec language_learning_backend alembic upgrade head
```

---

## Common Patterns

### Add New Table
```python
# 1. Create model file
# backend/app/models/new_feature.py
class NewFeature(Base):
    __tablename__ = "new_features"
    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), index=True)

# 2. Import in env.py
from app.models.new_feature import NewFeature

# 3. Generate & apply
docker exec language_learning_backend alembic revision --autogenerate -m "Add new feature"
docker exec language_learning_backend alembic upgrade head
```

### Add Column
```python
# 1. Update model
class User(Base):
    timezone = Column(String, default="UTC")  # NEW

# 2. Generate & apply
docker exec language_learning_backend alembic revision --autogenerate -m "Add timezone"
docker exec language_learning_backend alembic upgrade head
```

### Add Index
```python
# 1. Create manual migration
docker exec language_learning_backend alembic revision -m "Add email index"

# 2. Edit migration file
def upgrade():
    op.create_index('ix_users_email', 'users', ['email'])

def downgrade():
    op.drop_index('ix_users_email')

# 3. Apply
docker exec language_learning_backend alembic upgrade head
```

---

## Troubleshooting

### "Target database is not up to date"
**Solution:** Apply pending migrations first
```powershell
docker exec language_learning_backend alembic upgrade head
```

### "Table already exists"
**Solution:** Database out of sync with migrations
```powershell
# Stamp current state (if tables are correct)
docker exec language_learning_backend alembic stamp head

# OR drop and recreate (DEVELOPMENT ONLY!)
docker-compose down -v
docker-compose up -d
docker exec language_learning_backend alembic upgrade head
```

### "No module named 'psycopg2'"
**Solution:** Install psycopg2-binary
```powershell
docker exec language_learning_backend pip install psycopg2-binary
```

### Auto-generate detects unwanted changes
**Solution:** Edit migration file to remove unnecessary changes
1. Review generated migration
2. Remove unintended DROP/CREATE operations
3. Keep only desired changes
4. Test migration

---

## Migration Files

Located in: `backend/alembic/versions/`

**Naming Convention:**  
`YYYYMMDD_HHMM-<revision>_<description>.py`

**Example:**  
`20260107_0112-31c2bb1ee7b3_add_user_preferences_and_vocabulary_.py`

**Structure:**
```python
"""Migration description

Revision ID: <hash>
Revises: <parent_hash>
Create Date: <timestamp>
"""

revision: str = '<hash>'
down_revision: Union[str, None] = '<parent_hash>'

def upgrade() -> None:
    # Forward migration SQL
    pass

def downgrade() -> None:
    # Rollback SQL
    pass
```

---

## Production Deployment Checklist

Before deploying migrations to production:

1. ✅ **Backup Database**
   ```bash
   docker exec language_learning_postgres pg_dump -U postgres language_learning > backup_$(date +%Y%m%d).sql
   ```

2. ✅ **Test on Staging**
   - Apply migration to staging environment
   - Verify application functionality
   - Test rollback procedure

3. ✅ **Review Migration SQL**
   ```powershell
   docker exec language_learning_backend alembic upgrade head --sql
   ```

4. ✅ **Schedule Maintenance Window**
   - Plan for low-traffic period
   - Notify users if downtime expected
   - Have rollback plan ready

5. ✅ **Apply Migration**
   ```powershell
   docker exec language_learning_backend alembic upgrade head
   ```

6. ✅ **Monitor Application**
   - Check error logs
   - Verify database queries
   - Monitor performance

7. ✅ **Rollback Plan**
   ```powershell
   # If issues occur
   docker exec language_learning_backend alembic downgrade -1
   
   # Restore from backup if needed
   docker exec -i language_learning_postgres psql -U postgres language_learning < backup.sql
   ```

---

## Resources

- **Full Guide:** [DATABASE_MIGRATIONS.md](DATABASE_MIGRATIONS.md)
- **Evolution Examples:** [MIGRATION_EVOLUTION.md](MIGRATION_EVOLUTION.md)
- **Alembic Docs:** https://alembic.sqlalchemy.org/
- **SQLAlchemy Docs:** https://docs.sqlalchemy.org/

---

**Current Status:** ✅ All migrations applied successfully  
**Database Version:** 31c2bb1ee7b3 (head)  
**Total Migrations:** 4  
**Last Migration:** User preferences and vocabulary tracking
