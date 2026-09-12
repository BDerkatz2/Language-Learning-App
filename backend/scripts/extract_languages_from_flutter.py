"""
Extract all 305 languages from Flutter language_library_service.dart
and generate Python dictionary for populate_language_profiles.py
"""

import re
import json


def parse_flutter_language_file(file_path: str) -> list:
    """
    Parse Flutter language_library_service.dart and extract all languages
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    languages = []

    # Find all Language( ... ) blocks
    pattern = r'Language\((.*?)\),'
    matches = re.finditer(pattern, content, re.DOTALL)

    for match in matches:
        lang_block = match.group(1)

        # Extract fields
        code = re.search(r"code:\s*'([^']+)'", lang_block)
        name = re.search(r"name:\s*'([^']+)'", lang_block)
        region = re.search(r"region:\s*'([^']+)'", lang_block)
        is_tonal = re.search(r"isTonal:\s*(true|false)", lang_block)
        is_pitch_accent = re.search(r"isPitchAccent:\s*(true|false)", lang_block)
        number_of_tones = re.search(r"numberOfTones:\s*(\d+)", lang_block)
        writing_system = re.search(r"writingSystem:\s*'([^']+)'", lang_block)
        support_level = re.search(r"supportLevel:\s*'([^']+)'", lang_block)
        estimated_speakers = re.search(r"estimatedSpeakers:\s*(\d+)", lang_block)

        if code and name:
            lang = {
                "code": code.group(1),
                "name": name.group(1),
                "region": region.group(1) if region else "",
                "is_tonal": is_tonal.group(1) == 'true' if is_tonal else False,
                "is_pitch_accent": is_pitch_accent.group(1) == 'true' if is_pitch_accent else False,
                "number_of_tones": int(number_of_tones.group(1)) if number_of_tones else None,
                "writing_system": writing_system.group(1) if writing_system else "",
                "support_level": support_level.group(1) if support_level else "EXPERIMENTAL",
                "estimated_speakers": int(estimated_speakers.group(1)) if estimated_speakers else 0
            }
            languages.append(lang)

    return languages


def generate_python_list(languages: list) -> str:
    """Generate Python list format for populate_language_profiles.py"""

    lines = ["LANGUAGES = ["]

    for lang in languages:
        lines.append(f'    {{"code": "{lang["code"]}", "name": "{lang["name"]}", "region": "{lang["region"]}", '
                    f'"is_tonal": {str(lang["is_tonal"])}, "is_pitch_accent": {str(lang["is_pitch_accent"])}, '
                    f'"number_of_tones": {lang["number_of_tones"]}, "writing_system": "{lang["writing_system"]}", '
                    f'"support_level": "{lang["support_level"]}", "estimated_speakers": {lang["estimated_speakers"]}}},')

    lines.append("]")

    return "\n".join(lines)


def main():
    # Path to your Flutter file
    flutter_file = r"c:\Users\braed\OneDrive\Documents\Language Learning App\mobile\lib\features\profile\services\language_library_service.dart"

    print("🔄 Parsing Flutter language file...")
    languages = parse_flutter_language_file(flutter_file)

    print(f"✅ Found {len(languages)} languages")

    # Generate Python format
    python_output = generate_python_list(languages)

    # Save to file
    output_file = "extracted_languages.py"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(python_output)

    print(f"✅ Saved to {output_file}")
    print(f"\n📋 Statistics:")
    print(f"  • Total languages: {len(languages)}")
    print(f"  • Tonal languages: {sum(1 for l in languages if l['is_tonal'])}")
    print(f"  • Pitch accent: {sum(1 for l in languages if l['is_pitch_accent'])}")

    # Count by support level
    support_levels = {}
    for lang in languages:
        level = lang['support_level']
        support_levels[level] = support_levels.get(level, 0) + 1

    print(f"\n  Support levels:")
    for level, count in sorted(support_levels.items()):
        print(f"    - {level}: {count}")

    print(f"\n✅ Copy the contents of {output_file} to replace the LANGUAGES list in")
    print(f"   backend/scripts/populate_language_profiles.py")


if __name__ == "__main__":
    main()
