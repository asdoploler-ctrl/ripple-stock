from pathlib import Path
for path in Path('.').glob('*.html'):
    text = path.read_text(encoding='utf-8')
    text = text.replace('href="./favicon.png"', 'href="./img/fav-icon.png"')
    path.write_text(text, encoding='utf-8', newline='')
print('Updated all top-level HTML favicon paths.')
