from pathlib import Path
import re
url='https://mincifra.gospmr.org/%D0%B4%D0%BE%D0%BA%D1%83%D0%BC%D0%B5%D0%BD%D1%82%D1%8B/%D1%81%D0%BC%D0%B8/%D0%B7%D0%B0%D0%BA%D0%BE%D0%BD%D1%8B-%D0%B2-%D0%BE%D0%B1%D0%BB%D0%B0%D1%81%D1%82%D0%B8-%D1%81%D0%BC%D0%B8-%D0%B8-%D1%80%D0%B5%D0%BA%D0%BB%D0%B0%D0%BC%D1%8B/%D0%BE-%D0%BF%D0%B5%D1%80%D1%81%D0%BE%D0%BD%D0%B0%D0%BB%D1%8C%D0%BD%D1%8B%D1%85-%D0%B4%D0%B0%D0%BD%D0%BD%D1%8B%D1%85/'
for path in Path('.').glob('*.html'):
    text=path.read_text(encoding='utf-8')
    pattern=r'<a\b(?=[^>]*\bclass="footer__policy")[^>]*>'
    def update(match):
        tag=match.group(0)
        tag=re.sub(r'\bhref="[^"]*"', f'href="{url}"', tag)
        if ' target=' in tag:
            tag=re.sub(r'\btarget="[^"]*"', 'target="_blank"', tag)
        else:
            tag=tag[:-1]+' target="_blank">'
        if ' rel=' in tag:
            tag=re.sub(r'\brel="[^"]*"', 'rel="noopener noreferrer"', tag)
        else:
            tag=tag[:-1]+' rel="noopener noreferrer">'
        return tag
    text,count=re.subn(pattern,update,text)
    if count:
        path.write_text(text,encoding='utf-8',newline='')
print('Updated policy links.')
