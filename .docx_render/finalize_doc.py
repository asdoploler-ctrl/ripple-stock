from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
root=Path(r'C:\Проекты\курсовая')
path=root/'Пояснительная записка Ripple Stock — дополненная.docx'
doc=Document(path)
# Выравнивает сведения об авторе и руководителе вправо, как в предоставленном образце.
for p in doc.paragraphs:
    if p.text.startswith(('Выполнил:', 'группы БК23', 'дневной формы', 'специальности «Информационные', 'Гидирим Михаил', 'Руководитель:', 'Качур Владимир')):
        p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    for run in p.runs:
        run.font.name='Times New Roman'
        run.font.color.rgb=RGBColor(0,0,0)
        rpr=run._element.get_or_add_rPr()
        fonts=rpr.rFonts
        if fonts is None:
            fonts=OxmlElement('w:rFonts'); rpr.insert(0,fonts)
        for key in ('ascii','hAnsi','eastAsia','cs'):
            fonts.set(qn('w:'+key),'Times New Roman')
doc.save(path)
model=root/'.docx_render'/'physical-model.png'
tmp=path.with_name(path.stem+'.tmp.docx')
with ZipFile(path,'r') as src, ZipFile(tmp,'w',ZIP_DEFLATED) as dst:
    for item in src.infolist():
        data=src.read(item.filename)
        if item.filename=='word/media/image16.png': data=model.read_bytes()
        dst.writestr(item,data)
os.replace(tmp,path)
print('Adjusted cover alignment and refreshed model diagram.')
