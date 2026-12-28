from pathlib import Path
from docx import Document
from docx.shared import Inches
from docx.oxml.ns import qn
p=Path('Пояснительная записка Ripple Stock — дополненная.docx')
doc=Document(p)
caption=next(x for x in doc.paragraphs if x.text.strip()=='Рисунок 1 — Физическая модель данных ИС «Ripple Stock»')
caption.paragraph_format.page_break_before=True
image_paragraph=next(x for x in doc.paragraphs if x._p.xpath('.//a:blip'))
# Возвращает размер схемы к ширине книжной страницы, сохраняя пропорции.
shape=doc.inline_shapes[0]
shape.width=Inches(6.1)
shape.height=int(shape.width*1810/2600)
# Удаляет вставленные границы альбомных разделов, чтобы весь файл остался вертикальным.
for para in list(doc.paragraphs):
    if para._p.pPr is not None and para._p.pPr.find(qn('w:sectPr')) is not None:
        para._p.getparent().remove(para._p)
doc.save(p)
print('Removed paragraph section breaks, set diagram to portrait width.')
print('sections=',len(doc.sections))
for section in doc.sections:
    print('page=',round(section.page_width/914400,2),'x',round(section.page_height/914400,2),'orientation=',section.orientation)
