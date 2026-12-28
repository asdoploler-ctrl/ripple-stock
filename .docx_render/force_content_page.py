from pathlib import Path
from docx import Document
p=Path('Пояснительная записка Ripple Stock — дополненная.docx')
d=Document(p)
# Начинает содержание с новой страницы после титульного листа.
content=next(x for x in d.paragraphs if x.text.strip()=='СОДЕРЖАНИЕ')
content.paragraph_format.page_break_before=True
d.save(p)
