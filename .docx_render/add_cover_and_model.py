from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r'C:\Проекты\курсовая')
DOCX = ROOT / 'Пояснительная записка Ripple Stock — дополненная.docx'
MODEL = ROOT / '.docx_render' / 'physical-model.png'
BACKUP = ROOT / '.docx_render' / 'before-title-and-model.docx'
if not BACKUP.exists():
    BACKUP.write_bytes(DOCX.read_bytes())

doc = Document(DOCX)

# Эта функция задаёт для строки нужное выравнивание и одинаковое оформление Times New Roman.
def set_paragraph_text(paragraph, text, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER,
                       before=0, after=0, right_indent=0, page_break_after=False):
    paragraph.alignment = align
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = 1.15
    if right_indent:
        paragraph.paragraph_format.left_indent = Inches(right_indent)
    paragraph.paragraph_format.keep_together = True
    paragraph.paragraph_format.page_break_after = page_break_after
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.rFonts
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    for name in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
        fonts.set(qn(f'w:{name}'), 'Times New Roman')
    color = rpr.find(qn('w:color'))
    if color is None:
        color = OxmlElement('w:color')
        rpr.append(color)
    color.set(qn('w:val'), '000000')

# Текст титульного листа составлен по приложенному образцу и данным автора из записки.
cover_lines = [
    ('ПРИДНЕСТРОВСКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ', 12, False, 0, 2, 0, False),
    ('им. Т.Г. Шевченко', 12, False, 0, 2, 0, False),
    ('БЕНДЕРСКИЙ ПОЛИТЕХНИЧЕСКИЙ ИНСТИТУТ', 12, False, 0, 2, 0, False),
    ('Кафедра «Программирование и информационные технологии»', 12, False, 0, 0, 0, False),
    ('РАСЧЁТНО-ПОЯСНИТЕЛЬНАЯ ЗАПИСКА', 14, True, 48, 2, 0, False),
    ('к курсовому проекту', 12, False, 0, 0, 0, False),
    ('ТЕМА: «Внедрение информационной системы учёта товаров', 12, False, 28, 2, 0, False),
    ('интернет-магазина Ripple Stock»', 12, False, 0, 0, 0, False),
    ('Выполнил: студент 4 курса', 12, False, 38, 2, 3.2, False),
    ('группы БК23АР52ИС2 (46А)', 12, False, 0, 2, 3.2, False),
    ('дневной формы обучения', 12, False, 0, 2, 3.2, False),
    ('специальности «Информационные системы и программирование»', 12, False, 0, 2, 3.2, False),
    ('Гидирим Михаил Викторович', 12, False, 0, 0, 3.2, False),
    ('Руководитель:', 12, False, 30, 2, 3.2, False),
    ('Качур Владимир Григорьевич', 12, False, 0, 0, 3.2, False),
    ('Бендеры, 2026', 12, False, 55, 0, 0, True),
]
first_paragraph = doc.paragraphs[0]
# Вставляем строки в обратном порядке перед содержанием, чтобы первая строка осталась первой.
for text, size, is_bold, before, after, indent, page_break_after in reversed(cover_lines):
    paragraph_xml = OxmlElement('w:p')
    first_paragraph._p.addprevious(paragraph_xml)
    paragraph = Paragraph(paragraph_xml, first_paragraph._parent)
    set_paragraph_text(paragraph, text, size, is_bold, before=before, after=after,
                       right_indent=indent, page_break_after=page_break_after)

# Создаёт границу раздела, чтобы схема занимала одну альбомную страницу между книжными страницами.
def make_section_break(paragraph, landscape=False):
    p_pr = paragraph._p.get_or_add_pPr()
    sect = deepcopy(doc.sections[-1]._sectPr)
    section_type = sect.find(qn('w:type'))
    if section_type is None:
        section_type = OxmlElement('w:type')
        page_size = sect.find(qn('w:pgSz'))
        if page_size is not None:
            sect.insert(sect.index(page_size), section_type)
        else:
            sect.append(section_type)
    section_type.set(qn('w:val'), 'nextPage')
    if landscape:
        page_size = sect.find(qn('w:pgSz'))
        if page_size is None:
            page_size = OxmlElement('w:pgSz')
            sect.append(page_size)
        page_size.set(qn('w:w'), '16838')
        page_size.set(qn('w:h'), '11906')
        page_size.set(qn('w:orient'), 'landscape')
        page_margins = sect.find(qn('w:pgMar'))
        if page_margins is None:
            page_margins = OxmlElement('w:pgMar')
            sect.append(page_margins)
        for side in ('top', 'right', 'bottom', 'left', 'header', 'footer'):
            page_margins.set(qn(f'w:{side}'), '720')
        page_margins.set(qn('w:gutter'), '0')
    else:
        page_size = sect.find(qn('w:pgSz'))
        if page_size is not None:
            page_size.set(qn('w:w'), '11906')
            page_size.set(qn('w:h'), '16838')
            page_size.attrib.pop(qn('w:orient'), None)
    p_sect = OxmlElement('w:sectPr')
    for child in list(sect):
        p_sect.append(deepcopy(child))
    p_pr.append(p_sect)

# Находим существующую схему, ставим перед ней переход в альбомную ориентацию и меняем подпись.
caption = next(p for p in doc.paragraphs if p.text.strip() == 'Рисунок 1 — Схема связей базы данных Ripple Stock')
caption.text = 'Рисунок 1 — Физическая модель данных ИС «Ripple Stock»'
caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in caption.runs:
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.rFonts
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    for name in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
        fonts.set(qn(f'w:{name}'), 'Times New Roman')
image_paragraph = next(p for p in doc.paragraphs if p._p.xpath('.//a:blip'))
previous_paragraph = caption._p.getprevious()
before_break_xml = OxmlElement('w:p')
caption._p.addprevious(before_break_xml)
before_break = Paragraph(before_break_xml, caption._parent)
make_section_break(before_break, landscape=False)
# Схема первая среди изображений в документе. Масштабируем её под альбомную страницу.
diagram_shape = doc.inline_shapes[0]
diagram_shape.width = Inches(9.7)
diagram_shape.height = int(diagram_shape.width * 1810 / 2600)
# После абзаца с диаграммой возвращаем обычную книжную ориентацию.
after_break_xml = OxmlElement('w:p')
image_paragraph._p.addnext(after_break_xml)
after_break = Paragraph(after_break_xml, image_paragraph._parent)
make_section_break(after_break, landscape=True)

doc.save(DOCX)

# Заменяет старую картинку схемы на подготовленную физическую модель.
tmp = DOCX.with_name(DOCX.stem + '.tmp.docx')
with ZipFile(DOCX, 'r') as source, ZipFile(tmp, 'w', ZIP_DEFLATED) as target:
    for item in source.infolist():
        data = source.read(item.filename)
        if item.filename == 'word/media/image16.png':
            data = MODEL.read_bytes()
        target.writestr(item, data)
os.replace(tmp, DOCX)
print(f'Saved {DOCX} ({DOCX.stat().st_size} bytes)')
