from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r'C:\Проекты\курсовая')
DOCX = ROOT / 'Пояснительная записка Ripple Stock — дополненная.docx'
SCREEN_DIR = ROOT / 'screens'
doc = Document(DOCX)

# Эта функция вставляет изображение с подписью сразу после выбранного абзаца.
def insert_figure_after(anchor, image_name, caption, number):
    image_path = SCREEN_DIR / image_name
    picture_p = OxmlElement('w:p')
    anchor._p.addnext(picture_p)
    picture_paragraph = Paragraph(picture_p, anchor._parent)
    picture_paragraph.alignment = 1
    picture_paragraph.paragraph_format.keep_with_next = True
    picture_run = picture_paragraph.add_run()
    picture_run.add_picture(str(image_path), width=Inches(6.1))
    picture_run.font.name = 'Times New Roman'
    picture_run.font.color.rgb = RGBColor(0, 0, 0)
    drawing = picture_paragraph._p.xpath('.//wp:docPr')
    if drawing:
        drawing[0].set('descr', caption)
        drawing[0].set('title', f'Рисунок {number}. {caption}')

    caption_p = OxmlElement('w:p')
    picture_p.addnext(caption_p)
    caption_paragraph = Paragraph(caption_p, anchor._parent)
    caption_paragraph.alignment = 1
    caption_paragraph.paragraph_format.space_after = Pt(8)
    run = caption_paragraph.add_run(f'Рисунок {number} — {caption}')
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
    return caption_paragraph

# Запоминаем исходные абзацы до вставки рисунков, чтобы подписи не сдвинули ориентиры.
paragraphs = list(doc.paragraphs)
main_anchor = paragraphs[60]  # Описание публичного сайта
about_anchor = paragraphs[63] # Общие элементы и контакты
admin_anchor = paragraphs[65] # Описание административной панели

# Главные экраны сайта идут рядом с описанием публичной части.
anchor = main_anchor
for number, filename, caption in [
    (2, 'main.png', 'Главная страница магазина Ripple Stock'),
    (3, 'catalog.png', 'Каталог товаров с фильтрами и поиском'),
    (4, 'item-card.png', 'Карточка товара с фотографиями и формой заявки'),
]:
    anchor = insert_figure_after(anchor, filename, caption, number)

# Страницы «О нас» и «Контакты» размещены рядом с описанием этих разделов.
anchor = about_anchor
for number, filename, caption in [
    (5, 'about.png', 'Страница «О нас»'),
    (6, 'contacts.png', 'Страница «Контакты»'),
]:
    anchor = insert_figure_after(anchor, filename, caption, number)

# Скриншоты панели собраны около описания её рабочих разделов.
anchor = admin_anchor
for number, filename, caption in [
    (7, 'admin-items.png', 'Административная панель: раздел «Товары»'),
    (8, 'admin-groups.png', 'Административная панель: раздел «Группы»'),
    (9, 'admin-employees.png', 'Административная панель: раздел «Сотрудники»'),
    (10, 'admin-leads.png', 'Административная панель: раздел «Заявки»'),
    (11, 'admin-prihod.png', 'Административная панель: раздел «Приход»'),
    (12, 'admin-sales.png', 'Административная панель: раздел «Расход»'),
    (13, 'admin-docs.png', 'Административная панель: раздел «Отчёты»'),
]:
    anchor = insert_figure_after(anchor, filename, caption, number)

# Задаём шрифт и цвет всем новым элементам документа.
for paragraph in doc.paragraphs:
    for run in paragraph.runs:
        run.font.name = 'Times New Roman'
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

doc.save(DOCX)
print(f'Inserted {len(doc.inline_shapes)} screenshots/diagrams; saved {DOCX.stat().st_size} bytes')
