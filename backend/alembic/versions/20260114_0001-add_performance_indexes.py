"""Add performance indexes to audio library tables

Revision ID: 20260114_0001
Revises: 20260107_0113
Create Date: 2026-01-14 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20260114_0001'
down_revision = '20260107_0113'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Composite indexes for common query patterns

    # Audio recordings - search by language and filters
    op.create_index(
        'ix_audio_recordings_language_quality',
        'audio_recordings',
        ['language', 'quality'],
        unique=False
    )

    op.create_index(
        'ix_audio_recordings_language_tone',
        'audio_recordings',
        ['language', 'tone'],
        unique=False
    )

    op.create_index(
        'ix_audio_recordings_speaker_language',
        'audio_recordings',
        ['speaker_id', 'language'],
        unique=False
    )

    # Audio recordings - filtering by approval status
    op.create_index(
        'ix_audio_recordings_approved_source',
        'audio_recordings',
        ['is_approved', 'source'],
        unique=False
    )

    # Audio recordings - premium filtering
    op.create_index(
        'ix_audio_recordings_premium_language',
        'audio_recordings',
        ['is_premium', 'language'],
        unique=False
    )

    # Native speakers - language and gender filtering
    op.create_index(
        'ix_native_speakers_language_gender',
        'native_speakers',
        ['language', 'gender'],
        unique=False
    )

    op.create_index(
        'ix_native_speakers_language_age',
        'native_speakers',
        ['language', 'age'],
        unique=False
    )

    # Audio collections - featured collections by language
    op.create_index(
        'ix_audio_collections_featured_language',
        'audio_collections',
        ['is_featured', 'language'],
        unique=False
    )

    op.create_index(
        'ix_audio_collections_category_language',
        'audio_collections',
        ['category', 'language'],
        unique=False
    )

    # Collection recordings - ordering within collections
    op.create_index(
        'ix_collection_recordings_collection_order',
        'collection_recordings',
        ['collection_id', 'order'],
        unique=False
    )

    # Full-text search indexes for text fields
    # Note: For PostgreSQL, we use GIN indexes for faster text search
    op.execute("""
        CREATE INDEX ix_audio_recordings_text_gin
        ON audio_recordings
        USING gin(to_tsvector('english', text))
    """)

    op.execute("""
        CREATE INDEX ix_audio_recordings_translation_gin
        ON audio_recordings
        USING gin(to_tsvector('english', translation))
    """)


def downgrade() -> None:
    # Drop all created indexes
    op.drop_index('ix_audio_recordings_translation_gin', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_text_gin', table_name='audio_recordings')
    op.drop_index('ix_collection_recordings_collection_order', table_name='collection_recordings')
    op.drop_index('ix_audio_collections_category_language', table_name='audio_collections')
    op.drop_index('ix_audio_collections_featured_language', table_name='audio_collections')
    op.drop_index('ix_native_speakers_language_age', table_name='native_speakers')
    op.drop_index('ix_native_speakers_language_gender', table_name='native_speakers')
    op.drop_index('ix_audio_recordings_premium_language', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_approved_source', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_speaker_language', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_language_tone', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_language_quality', table_name='audio_recordings')
