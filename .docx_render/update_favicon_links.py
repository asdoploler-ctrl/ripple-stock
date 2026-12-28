from pathlib import Path
for path in Path('.').glob('*.html'):
    text=path.read_text(encoding='utf-8')
    old='<link rel="icon" type="image/png" href="./img/logo.png">'
    new='<link rel="icon" type="image/png" href="./favicon.png">'
    if old in text:
        text=text.replace(old,new)
    elif new not in text:
        text=text.replace('</head>', '  <link rel="icon" type="image/png" href="./favicon.png">\n</head>', 1)
    path.write_text(text,encoding='utf-8',newline='')
print('Updated favicon link in every top-level HTML page.')
