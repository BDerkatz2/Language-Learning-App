# Migration Evolution - Real-World Examples

This document demonstrates the complete migration workflow with real examples from the Language Learning App.

## Migration History

### Migration 001: Initial Migration (601469ba83db)
**Date:** 2026-01-07 01:06  
**Purpose:** Baseline for existing tables

**Why Empty?**  
The database tables already existed (created via `Base.metadata.create_all()`). This migration stamps the current state as the starting point for future schema evolution.

**Tables Included:**
- users
- learning_plans
- user_progress
- speech_analyses
- writing_submissions
- user_achievements
- challenges

---

### Migration 002: Gamification Tables (002_gamification)
**Date:** 2026-01-07 01:10  
**Purpose:** Add XP system and gamification features

**What Changed:**
- ✅ Added `gamification_stats` table (user level, XP, streaks)
- ✅ Added `xp_transactions` table (audit trail for XP awards)
- ✅ Created 5 indexes for fast queries
- ✅ CASCADE delete on user removal

**Models Added:**
```python
# backend/app/models/gamification.py
class GamificationStats(Base):
    level = Column(Integer, default=1)
    total_xp = Column(Integer, default=0, index=True)
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    
class XpTransaction(Base):
    activity = Column(String, nullable=False)
    xp_amount = Column(Integer, nullable=False)
    activity_metadata = Column(JSON)
```

**Migration Commands:**
```bash
# Create migration
docker exec language_learning_backend alembic revision -m "Add gamification tables"

# Apply migration
docker exec language_learning_backend alembic upgrade head
```

---

### Migration 003: Performance Indexes (8f90393a3f1b)
**Date:** 2026-01-07 01:11  
**Purpose:** Optimize query performance for common patterns

**What Changed:**
- ✅ Added 24 indexes across 7 tables
- ✅ Optimized user queries by language
- ✅ Improved leaderboard performance
- ✅ Faster progress tracking

**Indexes Added:**

**users table:**
- `ix_users_native_language` - Filter by native language
- `ix_users_is_premium` - Premium user queries

**learning_plans table:**
- `ix_learning_plans_user_id` - User's learning plans
- `ix_learning_plans_language` - Plans by language

**user_progress table:**
- `ix_user_progress_user_id` - User progress tracking
- `ix_user_progress_lesson_id` - Lesson analytics
- `ix_user_progress_completed` - Completion queries

**speech_analyses table:**
- `ix_speech_analyses_user_id` - User's speech history
- `ix_speech_analyses_language` - Language-specific analyses
- `ix_speech_analyses_created_at` - Time-based queries

**writing_submissions table:**
- `ix_writing_submissions_user_id` - User submissions
- `ix_writing_submissions_language` - Language filtering
- `ix_writing_submissions_created_at` - Recent submissions

**user_achievements table:**
- `ix_user_achievements_user_id` - User achievements
- `ix_user_achievements_achievement_id` - Achievement analytics

**challenges table:**
- `ix_challenges_creator_id` - User's created challenges
- `ix_challenges_language` - Language-specific challenges
- `ix_challenges_challenge_type` - Filter by type
- `ix_challenges_is_public` - Public vs private
- `ix_challenges_start_date` - Upcoming challenges

**Why Manual Migration?**
Performance indexes don't change the model structure, so we created a manual migration to add them without cluttering model definitions.

**Migration Code:**
```python
def upgrade() -> None:
    op.create_index('ix_users_native_language', 'users', ['native_language'])
    op.create_index('ix_users_is_premium', 'users', ['is_premium'])
    # ... 22 more indexes
    
def downgrade() -> None:
    op.drop_index('ix_challenges_start_date')
    op.drop_index('ix_challenges_is_public')
    # ... rollback all indexes
```

---

### Migration 004: User Preferences & Vocabulary (31c2bb1ee7b3)
**Date:** 2026-01-07 01:12  
**Purpose:** Add user settings and spaced repetition vocabulary system

**What Changed:**
- ✅ Added `user_preferences` table (app settings)
- ✅ Added `vocabulary_items` table (word tracking with SRS)
- ✅ Added `vocabulary_reviews` table (review history)
- ✅ Created 7 indexes for vocabulary queries

**Models Added:**

**UserPreferences** (14 fields):
```python
class UserPreferences(Base):
    # Display
    theme = Column(String, default="light")
    language_display = Column(String, default="native")
    
    # Notifications
    notifications_enabled = Column(Boolean, default=True)
    daily_reminder_time = Column(String)
    
    # Learning
    daily_goal_minutes = Column(Integer, default=15)
    speech_practice_enabled = Column(Boolean, default=True)
    
    # Audio
    playback_speed = Column(Float, default=1.0)
    
    # Privacy
    profile_visibility = Column(String, default="friends")
```

**VocabularyItem** (Spaced Repetition):
```python
class VocabularyItem(Base):
    word = Column(String, nullable=False)
    translation = Column(String, nullable=False)
    pronunciation = Column(String)
    
    # Learning progress
    mastery_level = Column(Integer, default=0)  # SRS level 0-5
    times_reviewed = Column(Integer, default=0)
    times_correct = Column(Integer, default=0)
    
    # Scheduling
    next_review_date = Column(DateTime, index=True)
    last_reviewed_at = Column(DateTime)
```

**VocabularyReview** (Analytics):
```python
class VocabularyReview(Base):
    was_correct = Column(Boolean, nullable=False)
    confidence_level = Column(Integer)  # 1-5
    time_taken_seconds = Column(Integer)
    previous_mastery_level = Column(Integer)
    new_mastery_level = Column(Integer)
```

**Workflow:**
```bash
# 1. Created new models file
# backend/app/models/preferences.py

# 2. Imported models in env.py
from app.models.preferences import (
    UserPreferences,
    VocabularyItem,
    VocabularyReview
)

# 3. Auto-generated migration
docker exec language_learning_backend alembic revision --autogenerate -m "Add user preferences and vocabulary tracking"

# 4. Reviewed and cleaned up migration file
# (Removed unnecessary index drops/recreates)

# 5. Applied migration
docker exec language_learning_backend alembic upgrade head
```

---

## Common Migration Patterns

### Pattern 1: Add New Table

**Step 1:** Create model
```python
# backend/app/models/new_feature.py
class NewFeature(Base):
    __tablename__ = "new_features"
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id"), index=True)
    data = Column(JSON)
```

**Step 2:** Import in env.py
```python
from app.models.new_feature import NewFeature
```

**Step 3:** Generate migration
```bash
docker exec language_learning_backend alembic revision --autogenerate -m "Add new feature table"
```

**Step 4:** Apply
```bash
docker exec language_learning_backend alembic upgrade head
```

---

### Pattern 2: Add Column to Existing Table

**Step 1:** Update model
```python
class User(Base):
    # ... existing columns ...
    timezone = Column(String, default="UTC")  # NEW
```

**Step 2:** Generate migration
```bash
docker exec language_learning_backend alembic revision --autogenerate -m "Add timezone to users"
```

**Generated migration:**
```python
def upgrade() -> None:
    op.add_column('users', sa.Column('timezone', sa.String(), nullable=True))
    
def downgrade() -> None:
    op.drop_column('users', 'timezone')
```

**Step 3:** Apply
```bash
docker exec language_learning_backend alembic upgrade head
```

---

### Pattern 3: Add Index for Performance

**Step 1:** Create manual migration
```bash
docker exec language_learning_backend alembic revision -m "Add index on user email"
```

**Step 2:** Edit migration file
```python
def upgrade() -> None:
    op.create_index('ix_users_email_search', 'users', ['email'])
    
def downgrade() -> None:
    op.drop_index('ix_users_email_search')
```

**Step 3:** Apply
```bash
docker exec language_learning_backend alembic upgrade head
```

---

### Pattern 4: Rename Column (with Data Migration)

**Step 1:** Create manual migration
```bash
docker exec language_learning_backend alembic revision -m "Rename user_name to full_name"
```

**Step 2:** Edit migration
```python
def upgrade() -> None:
    # Add new column
    op.add_column('users', sa.Column('full_name', sa.String()))
    
    # Migrate data
    op.execute("UPDATE users SET full_name = user_name WHERE full_name IS NULL")
    
    # Drop old column
    op.drop_column('users', 'user_name')
    
def downgrade() -> None:
    op.add_column('users', sa.Column('user_name', sa.String()))
    op.execute("UPDATE users SET user_name = full_name WHERE user_name IS NULL")
    op.drop_column('users', 'full_name')
```

---

### Pattern 5: Add Foreign Key Relationship

**Step 1:** Update models
```python
class VocabularyItem(Base):
    # Add relationship to user
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"))
```

**Step 2:** Generate migration
```bash
docker exec language_learning_backend alembic revision --autogenerate -m "Add user relationship to vocabulary"
```

**Generated migration:**
```python
def upgrade() -> None:
    op.create_foreign_key(
        'fk_vocabulary_items_user_id',
        'vocabulary_items',
        'users',
        ['user_id'],
        ['id'],
        ondelete='CASCADE'
    )
```

---

## Migration Testing Workflow

### Test Forward Migration
```bash
# 1. Check current state
docker exec language_learning_backend alembic current

# 2. Apply migration
docker exec language_learning_backend alembic upgrade head

# 3. Verify success
docker exec language_learning_backend alembic current
```

### Test Rollback (Downgrade)
```bash
# 1. Rollback one migration
docker exec language_learning_backend alembic downgrade -1

# 2. Verify database state
docker exec language_learning_backend alembic current

# 3. Re-apply migration
docker exec language_learning_backend alembic upgrade head
```

### Test Fresh Database Setup
```bash
# 1. Drop all tables (DEVELOPMENT ONLY!)
docker-compose down -v
docker-compose up -d postgres

# 2. Wait for postgres to start (5 seconds)
Start-Sleep -Seconds 5

# 3. Apply all migrations
docker exec language_learning_backend alembic upgrade head

# 4. Verify
docker exec language_learning_backend alembic current
```

---

## Migration Checklist

Before creating a migration:
- ✅ Models updated with new schema
- ✅ Models imported in `alembic/env.py`
- ✅ Docker container running
- ✅ Database is at latest revision

After generating migration:
- ✅ Review auto-generated SQL
- ✅ Remove unnecessary changes
- ✅ Ensure `downgrade()` works correctly
- ✅ Add data migrations if needed
- ✅ Test both upgrade and downgrade
- ✅ Commit migration file to git

For production:
- ✅ Backup database first
- ✅ Test migration on staging
- ✅ Apply during low-traffic window
- ✅ Monitor for errors
- ✅ Have rollback plan ready

---

## Database Schema Evolution Strategy

### Phase 1: Foundation (Completed)
- ✅ User authentication & profiles
- ✅ Learning plans & progress tracking
- ✅ Speech & writing analyses
- ✅ Achievements & challenges
- ✅ Gamification system (XP, levels, streaks)
- ✅ Performance indexes
- ✅ User preferences
- ✅ Vocabulary tracking with SRS

### Phase 2: Social Features (Future)
- User following/followers
- Social feed
- Comments on challenges
- Group learning rooms
- Friend XP comparison

### Phase 3: Advanced Learning (Future)
- Lesson content tables
- Quiz questions & answers
- Flashcard decks
- Study session tracking
- Learning analytics

### Phase 4: Monetization (Future)
- Subscription tiers
- Payment transactions
- Premium content access
- Gift purchases
- Referral tracking

---

## Summary

**Total Migrations:** 4  
**Current Revision:** 31c2bb1ee7b3  
**Total Tables:** 13  
**Total Indexes:** 30+

**Migration Files:**
1. `20260107_0106-601469ba83db_initial_migration_user_tables.py`
2. `20260107_0110-002_gamification_add_gamification_tables.py`
3. `20260107_0111-8f90393a3f1b_add_performance_indexes_to_existing_.py`
4. `20260107_0112-31c2bb1ee7b3_add_user_preferences_and_vocabulary_.py`

**Key Learnings:**
- Always review auto-generated migrations
- Test both upgrade and downgrade paths
- Use manual migrations for indexes and data changes
- Keep migrations focused on single purpose
- Document significant schema changes

The database schema is now fully versioned and ready for continued evolution! 🚀
