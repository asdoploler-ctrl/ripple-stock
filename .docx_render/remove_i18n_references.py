from pathlib import Path
removed = []
for path in Path('.').glob('*.html'):
    lines = path.read_text(encoding='utf-8').splitlines(keepends=True)
    filtered = [line for line in lines if 'i18n.js' not in line.lower()]
    if len(filtered) != len(lines):
        path.write_text(''.join(filtered), encoding='utf-8', newline='')
        removed.append(path.name)
print('Removed i18n.js script tags from:', ', '.join(removed))
