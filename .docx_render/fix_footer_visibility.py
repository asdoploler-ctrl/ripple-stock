from pathlib import Path
for name in ('index.html','about.html','contacts.html','catalog.html','product.html','template.html'):
    path=Path(name)
    text=path.read_text(encoding='utf-8')
    text=text.replace('class="container footer__bottom reveal"', 'class="container footer__bottom"')
    path.write_text(text,encoding='utf-8',newline='')
print('Removed scroll-reveal from the footer bottom row on all site pages.')
