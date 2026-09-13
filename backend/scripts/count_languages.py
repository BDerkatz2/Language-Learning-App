"""Count languages in the language library"""
import sys
sys.path.insert(0, '.')

from app.core.language_config import LanguageConfig

langs = LanguageConfig.LANGUAGE_SUPPORT

print(f'\n{"="*60}')
print(f'LANGUAGE LEARNING APP - LANGUAGE LIBRARY')
print(f'{"="*60}\n')
print(f'✅ Total Languages Supported: {len(langs)}\n')

print('LANGUAGES BY CATEGORY:\n')

# Tonal Languages - Asia
tonal_asia = [
    k for k, v in langs.items()
    if any(x in v['name'] for x in ['Chinese', 'Vietnamese', 'Thai', 'Lao', 'Burmese', 'Hmong', 'Meitei', 'Hakka'])
]
print(f'🎵 TONAL LANGUAGES - ASIA ({len(tonal_asia)} languages):')
for k in sorted(tonal_asia):
    support = langs[k].get('tone_detection', 'N/A')
    tones = langs[k].get('tone_system')
    tone_count = tones.number_of_tones if tones else 0
    print(f'  • {langs[k]["name"]:25} ({k:8}) - {tone_count} tones - {support}')

# Tonal Languages - Africa
tonal_africa = [
    k for k, v in langs.items()
    if any(x in v['name'] for x in ['Yoruba', 'Igbo', 'Ewe', 'Luganda', 'Zulu', 'Hausa', 'Lingála', 'Bambara', 'Akan'])
]
print(f'\n🎵 TONAL LANGUAGES - AFRICA ({len(tonal_africa)} languages):')
for k in sorted(tonal_africa):
    support = langs[k].get('tone_detection', 'N/A')
    tones = langs[k].get('tone_system')
    tone_count = tones.number_of_tones if tones else 0
    print(f'  • {langs[k]["name"]:25} ({k:8}) - {tone_count} tones - {support}')

# Pitch Accent Languages
pitch_accent = [
    k for k, v in langs.items()
    if any(x in v['name'] for x in ['Serbo', 'Norwegian', 'Swedish', 'Lithuanian', 'Japanese'])
]
print(f'\n📈 PITCH ACCENT LANGUAGES ({len(pitch_accent)} languages):')
for k in sorted(pitch_accent):
    support = langs[k].get('tone_detection', 'N/A')
    print(f'  • {langs[k]["name"]:25} ({k:8}) - {support}')

# Tonal Languages - Americas
tonal_americas = [
    k for k, v in langs.items()
    if any(x in v['name'] for x in ['Navajo', 'Cherokee', 'Maya', 'Quechua'])
]
print(f'\n🎵 TONAL LANGUAGES - AMERICAS ({len(tonal_americas)} languages):')
for k in sorted(tonal_americas):
    support = langs[k].get('tone_detection', 'N/A')
    tones = langs[k].get('tone_system')
    tone_count = tones.number_of_tones if tones else 0
    print(f'  • {langs[k]["name"]:25} ({k:8}) - {tone_count} tones - {support}')

# Non-tonal Languages
others = [
    k for k in langs.keys()
    if k not in tonal_asia + tonal_africa + pitch_accent + tonal_americas
]
print(f'\n🗣️  NON-TONAL LANGUAGES ({len(others)} languages):')
for k in sorted(others):
    support = langs[k].get('speech_recognition', 'N/A')
    print(f'  • {langs[k]["name"]:25} ({k:8}) - {support}')

# Feature Support Summary
print(f'\n{"="*60}')
print('FEATURE SUPPORT SUMMARY:')
print(f'{"="*60}')

full_support = [k for k, v in langs.items() if v.get('tone_detection') == 'full']
partial_support = [k for k, v in langs.items() if v.get('tone_detection') == 'partial']
experimental = [k for k, v in langs.items() if v.get('tone_detection') == 'experimental']

print(f'\n✅ Full Tone Detection Support: {len(full_support)} languages')
for k in full_support:
    print(f'   • {langs[k]["name"]} ({k})')

print(f'\n⚠️  Partial/Experimental Support: {len(partial_support) + len(experimental)} languages')

print(f'\n📊 STATISTICS:')
print(f'   • Tonal Languages (Asia): {len(tonal_asia)}')
print(f'   • Tonal Languages (Africa): {len(tonal_africa)}')
print(f'   • Tonal Languages (Americas): {len(tonal_americas)}')
print(f'   • Pitch Accent Languages: {len(pitch_accent)}')
print(f'   • Non-Tonal Languages: {len(others)}')
print(f'   • TOTAL: {len(langs)} languages')

print(f'\n{"="*60}\n')
