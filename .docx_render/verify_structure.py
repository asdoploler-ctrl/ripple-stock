from docx import Document
from docx.oxml.ns import qn
from zipfile import ZipFile
from lxml import etree
p='Пояснительная записка Ripple Stock — дополненная.docx'
d=Document(p)
print('COVER:')
for x in d.paragraphs[:18]:
    print(repr(x.text), x.alignment, x.paragraph_format.page_break_before, x.paragraph_format.left_indent)
with ZipFile(p) as z:
    root=etree.fromstring(z.read('word/document.xml'))
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    for s in root.xpath('//w:sectPr',namespaces=ns):
        print('SECTION',s.xpath('string(w:pgSz/@w:w)',namespaces=ns),s.xpath('string(w:pgSz/@w:h)',namespaces=ns),s.xpath('string(w:pgSz/@w:orient)',namespaces=ns),s.xpath('string(w:type/@w:val)',namespaces=ns))
    print('figure1 caption', [t for t in root.xpath('//w:t/text()',namespaces=ns) if t.startswith('Рисунок 1')])

