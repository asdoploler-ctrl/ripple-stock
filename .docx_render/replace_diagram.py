from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os
root = Path(r'C:\Проекты\курсовая')
docx = root / 'Пояснительная записка Ripple Stock — дополненная.docx'
image = root / '.docx_render' / 'er-diagram-times.png'
tmp = docx.with_name(docx.stem + '.tmp.docx')
with ZipFile(docx, 'r') as src, ZipFile(tmp, 'w', ZIP_DEFLATED) as dst:
    for item in src.infolist():
        data = src.read(item.filename)
        if item.filename == 'word/media/image16.png':
            data = image.read_bytes()
        dst.writestr(item, data)
os.replace(tmp, docx)
print('ER diagram replaced')
