from pathlib import Path
from zipfile import ZipFile
from docx import Document
p=Path('Пояснительная записка Ripple Stock — дополненная.docx')
d=Document(p)
for para in d.paragraphs[:18]:
    print(para.text.encode('unicode_escape').decode(), 'align=', para.alignment, 'break_before=', para.paragraph_format.page_break_before)
print('inline_shapes=',len(d.inline_shapes),'diagram_inches=',round(d.inline_shapes[0].width/914400,2),round(d.inline_shapes[0].height/914400,2))
with ZipFile(p) as z:
    open('.docx_render/embedded_model.png','wb').write(z.read('word/media/image16.png'))
print('size=',p.stat().st_size)
