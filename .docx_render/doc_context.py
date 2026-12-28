from docx import Document
d=Document('Пояснительная записка Ripple Stock — дополненная.docx')
open('.docx_render/fig-context.txt','w',encoding='utf-8').write('\n'.join(f'{i} {p.text!r} PICS={len(p._p.xpath(".//a:blip"))}' for i,p in enumerate(d.paragraphs) if i<55))
