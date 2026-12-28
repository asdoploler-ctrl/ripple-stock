from pathlib import Path
from docx import Document
p=Path('Пояснительная записка Ripple Stock — дополненная.docx')
d=Document(p)
content=next(x for x in d.paragraphs if x.text.strip()=='СОДЕРЖАНИЕ')
ordered=[
'ПРИДНЕСТРОВСКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ',
'им. Т.Г. Шевченко',
'БЕНДЕРСКИЙ ПОЛИТЕХНИЧЕСКИЙ ИНСТИТУТ',
'Кафедра «Программирование и информационные технологии»',
'РАСЧЁТНО-ПОЯСНИТЕЛЬНАЯ ЗАПИСКА',
'к курсовому проекту',
'ТЕМА: «Внедрение информационной системы учёта товаров',
'интернет-магазина Ripple Stock»',
'Выполнил: студент 4 курса',
'группы БК23АР52ИС2 (46А)',
'дневной формы обучения',
'специальности «Информационные системы и программирование»',
'Гидирим Михаил Викторович',
'Руководитель:',
'Качур Владимир Григорьевич',
'Бендеры, 2026',
]
by_text={x.text:x for x in d.paragraphs if x.text in ordered}
body=content._p.getparent()
for text in ordered:
    para=by_text[text]
    body.remove(para._p)
for text in ordered:
    content._p.addprevious(by_text[text]._p)
# Сохраняем переход к содержанию и выравниваем блок с реквизитами вправо.
content.paragraph_format.page_break_before=True
for text in ordered[8:15]:
    by_text[text].alignment=2

d.save(p)
print('Reordered title page:', len(ordered), 'lines')
print([x.text.encode('unicode_escape').decode() for x in d.paragraphs[:17]])
