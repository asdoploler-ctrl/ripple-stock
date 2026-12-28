from pathlib import Path
import re
for path in Path('.').glob('*.html'):
    text=path.read_text(encoding='utf-8')
    text=re.sub(r'^.*<link\b[^>]*\brel=["\'](?:icon|shortcut icon)["\'][^>]*>.*(?:\r?\n|$)', '', text, flags=re.I|re.M)
    link='  <link rel="icon" type="image/png" href="./favicon.png">\n'
    text=text.replace('</head>', link+'</head>', 1)
    path.write_text(text,encoding='utf-8',newline='')
print('Set one favicon.png link per HTML page.')
