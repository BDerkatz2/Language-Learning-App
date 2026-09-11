"""
Script to populate language_profiles table with all 305 languages from Flutter app
Run this after applying the migration
"""

import asyncio
import asyncpg
import json
from datetime import datetime
import os
import sys

# Add parent directory to path to import extracted languages
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from extracted_languages import LANGUAGES


# AI Configuration templates per language type
def get_ai_config_for_language(lang: dict) -> dict:
    """Generate AI configuration based on language characteristics"""

    config = {
        "model": "claude-sonnet-4",
        "temperature": 0.7,
        "system_prompt_template": "",
        "features": {
            "grammar_explanations": True,
            "pronunciation_feedback": True,
            "cultural_context": True,
            "conversation_practice": True
        }
    }

    # Tonal language specific config
    if lang["is_tonal"]:
        config["system_prompt_template"] = f"""You are an expert {lang['name']} tutor specializing in tone accuracy and pronunciation.

        This language has {lang['number_of_tones']} tones. Pay special attention to:
        - Tone accuracy in user's speech
        - Common tone mistakes for English speakers
        - Tone pair practice (tone sandhi rules if applicable)
        - Provide gentle corrections with audio examples

        Teaching style: Encouraging and patient, break down complex tone patterns into simple steps."""

        config["features"]["tone_detection"] = True
        config["features"]["tone_drills"] = True
        config["features"]["minimal_pairs"] = True

    # Pitch accent languages
    elif lang.get("is_pitch_accent"):
        config["system_prompt_template"] = f"""You are an expert {lang['name']} tutor specializing in pitch accent patterns.

        Focus on:
        - Pitch accent placement in words
        - Downstep and register changes
        - Natural prosody patterns

        Teaching style: Patient and detail-oriented."""

        config["features"]["pitch_accent_training"] = True

    # Non-tonal languages
    else:
        config["system_prompt_template"] = f"""You are an expert {lang['name']} tutor.

        Focus on:
        - Grammar structures
        - Vocabulary building
        - Natural conversation flow
        - Pronunciation of difficult sounds

        Teaching style: Adaptive to learner's pace, use examples from their interests."""

    # Writing system specific features
    if "Chinese" in lang["writing_system"]:
        config["features"]["character_writing"] = True
        config["features"]["stroke_order"] = True
    elif "Arabic" in lang["writing_system"]:
        config["features"]["right_to_left"] = True
        config["features"]["script_connection"] = True
    elif "Devanagari" in lang["writing_system"]:
        config["features"]["abugida_training"] = True

    return config


async def populate_language_profiles():
    """Populate language_profiles table with all 305 languages"""

    # Database connection
    db_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost/language_learning")
    conn = await asyncpg.connect(db_url)

    try:
        print("🔄 Populating language_profiles table...")

        inserted_count = 0
        for lang in LANGUAGES:
            # Generate AI config
            ai_config = get_ai_config_for_language(lang)

            # Determine available features based on support level
            available_features = ["vocabulary", "grammar"]
            if lang["support_level"] == "FULL":
                available_features.extend(["speech", "writing", "games", "ai_tutoring", "progress_tracking"])
            elif lang["support_level"] == "BASIC":
                available_features.extend(["speech", "ai_tutoring"])
            # EXPERIMENTAL has minimal features

            # Insert into database
            await conn.execute("""
                INSERT INTO language_profiles (
                    language_code, language_name, region, is_tonal, is_pitch_accent,
                    number_of_tones, writing_system, support_level, estimated_speakers,
                    ai_model_config, available_features, created_at, updated_at
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
                ON CONFLICT (language_code) DO UPDATE SET
                    language_name = EXCLUDED.language_name,
                    region = EXCLUDED.region,
                    is_tonal = EXCLUDED.is_tonal,
                    is_pitch_accent = EXCLUDED.is_pitch_accent,
                    number_of_tones = EXCLUDED.number_of_tones,
                    writing_system = EXCLUDED.writing_system,
                    support_level = EXCLUDED.support_level,
                    estimated_speakers = EXCLUDED.estimated_speakers,
                    ai_model_config = EXCLUDED.ai_model_config,
                    available_features = EXCLUDED.available_features,
                    updated_at = EXCLUDED.updated_at
            """,
                lang["code"],
                lang["name"],
                lang["region"],
                lang["is_tonal"],
                lang.get("is_pitch_accent", False),
                lang.get("number_of_tones"),
                lang["writing_system"],
                lang["support_level"],
                lang["estimated_speakers"],
                json.dumps(ai_config),
                json.dumps(available_features),
                datetime.utcnow(),
                datetime.utcnow()
            )

            inserted_count += 1

            if inserted_count % 50 == 0:
                print(f"  ✓ Inserted {inserted_count} languages...")

        print(f"\n✅ Successfully populated {inserted_count} language profiles!")

        # Verify
        count = await conn.fetchval("SELECT COUNT(*) FROM language_profiles")
        tonal_count = await conn.fetchval("SELECT COUNT(*) FROM language_profiles WHERE is_tonal = true")

        print(f"\n📊 Database Statistics:")
        print(f"  • Total languages: {count}")
        print(f"  • Tonal languages: {tonal_count}")
        print(f"  • Non-tonal languages: {count - tonal_count}")

        # Show breakdown by support level
        support_levels = await conn.fetch("SELECT support_level, COUNT(*) as count FROM language_profiles GROUP BY support_level")
        print(f"\n  Support levels:")
        for row in support_levels:
            print(f"    - {row['support_level']}: {row['count']}")

    finally:
        await conn.close()


if __name__ == "__main__":
    print("=" * 60)
    print("Language Profiles Population Script")
    print("=" * 60)
    print("\n⚠️  NOTE: This script contains abbreviated language data.")
    print("   You need to add all 305 languages from your Flutter app.")
    print("   See language_library_service.dart for complete data.\n")

    asyncio.run(populate_language_profiles())
