"""Add audio library tables

Revision ID: 20260107_0113
Revises: 31c2bb1ee7b3
Create Date: 2026-01-07 01:13:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '20260107_0113'
down_revision = '31c2bb1ee7b3'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create native_speakers table
    op.create_table(
        'native_speakers',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('language', sa.String(length=20), nullable=False),
        sa.Column('dialect', sa.String(length=50), nullable=True),
        sa.Column('gender', sa.Enum('male', 'female', 'other', name='speakergender'), nullable=True),
        sa.Column('age', sa.Enum('child', 'young', 'adult', 'senior', name='speakerage'), nullable=True),
        sa.Column('region', sa.String(length=100), nullable=True),
        sa.Column('avatar_url', sa.String(length=255), nullable=True),
        sa.Column('bio', sa.Text(), nullable=True),
        sa.Column('recording_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('rating', sa.Float(), nullable=True),
        sa.Column('is_verified', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('is_azure_voice', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('azure_voice_name', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_native_speakers_language', 'native_speakers', ['language'])
    op.create_index('ix_native_speakers_is_azure_voice', 'native_speakers', ['is_azure_voice'])
    op.create_index('ix_native_speakers_azure_voice_name', 'native_speakers', ['azure_voice_name'])

    # Create audio_recordings table
    op.create_table(
        'audio_recordings',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('speaker_id', sa.String(), nullable=False),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('translation', sa.Text(), nullable=True),
        sa.Column('language', sa.String(length=20), nullable=False),
        sa.Column('tone', sa.String(length=50), nullable=True),
        sa.Column('tags', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('audio_url', sa.String(length=255), nullable=False),
        sa.Column('quality', sa.Enum('low', 'medium', 'high', 'studio', name='audioquality'), nullable=False),
        sa.Column('duration_ms', sa.Integer(), nullable=True),
        sa.Column('sample_rate', sa.Integer(), nullable=True),
        sa.Column('format', sa.String(length=10), server_default='mp3', nullable=False),
        sa.Column('recorded_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('download_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('rating', sa.Float(), nullable=True),
        sa.Column('is_premium', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('source', sa.Enum('azure_tts', 'user_upload', 'imported', name='recordingsource'), nullable=False),
        sa.Column('extra_metadata', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('uploaded_by', sa.String(length=255), nullable=True),
        sa.Column('is_approved', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('moderation_notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['speaker_id'], ['native_speakers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audio_recordings_language', 'audio_recordings', ['language'])
    op.create_index('ix_audio_recordings_tone', 'audio_recordings', ['tone'])
    op.create_index('ix_audio_recordings_quality', 'audio_recordings', ['quality'])
    op.create_index('ix_audio_recordings_source', 'audio_recordings', ['source'])
    op.create_index('ix_audio_recordings_is_approved', 'audio_recordings', ['is_approved'])
    op.create_index('ix_audio_recordings_speaker_id', 'audio_recordings', ['speaker_id'])

    # Create audio_collections table
    op.create_table(
        'audio_collections',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('language', sa.String(length=20), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=True),
        sa.Column('cover_image_url', sa.String(length=255), nullable=True),
        sa.Column('recording_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('is_featured', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audio_collections_language', 'audio_collections', ['language'])
    op.create_index('ix_audio_collections_is_featured', 'audio_collections', ['is_featured'])

    # Create collection_recordings junction table
    op.create_table(
        'collection_recordings',
        sa.Column('collection_id', sa.String(), nullable=False),
        sa.Column('recording_id', sa.String(), nullable=False),
        sa.Column('order', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['collection_id'], ['audio_collections.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['recording_id'], ['audio_recordings.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('collection_id', 'recording_id')
    )
    op.create_index('ix_collection_recordings_collection_id', 'collection_recordings', ['collection_id'])
    op.create_index('ix_collection_recordings_recording_id', 'collection_recordings', ['recording_id'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('ix_collection_recordings_recording_id', table_name='collection_recordings')
    op.drop_index('ix_collection_recordings_collection_id', table_name='collection_recordings')
    op.drop_table('collection_recordings')

    op.drop_index('ix_audio_collections_is_featured', table_name='audio_collections')
    op.drop_index('ix_audio_collections_language', table_name='audio_collections')
    op.drop_table('audio_collections')

    op.drop_index('ix_audio_recordings_speaker_id', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_is_approved', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_source', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_quality', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_tone', table_name='audio_recordings')
    op.drop_index('ix_audio_recordings_language', table_name='audio_recordings')
    op.drop_table('audio_recordings')

    op.drop_index('ix_native_speakers_azure_voice_name', table_name='native_speakers')
    op.drop_index('ix_native_speakers_is_azure_voice', table_name='native_speakers')
    op.drop_index('ix_native_speakers_language', table_name='native_speakers')
    op.drop_table('native_speakers')

    # Drop enums
    sa.Enum(name='recordingsource').drop(op.get_bind())
    sa.Enum(name='audioquality').drop(op.get_bind())
    sa.Enum(name='speakerage').drop(op.get_bind())
    sa.Enum(name='speakergender').drop(op.get_bind())
