from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os
import shutil
import tempfile
import xml.etree.ElementTree as ET

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from lxml import etree


ROOT = Path(r"C:\Проекты\курсовая")
SOURCE = ROOT / "Пояснительная записка Ripple Stock.docx"
OUTPUT = ROOT / "Пояснительная записка Ripple Stock — дополненная.docx"
BLACK = RGBColor(0, 0, 0)
FONT_NAME = "Times New Roman"


def set_run_font(run, size=None):
    run.font.name = FONT_NAME
    run.font.color.rgb = BLACK
    if size is not None:
        run.font.size = Pt(size)
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attr}"), FONT_NAME)
    color = rpr.find(qn("w:color"))
    if color is None:
        color = OxmlElement("w:color")
        rpr.append(color)
    color.set(qn("w:val"), "000000")


def set_style_font(style):
    style.font.name = FONT_NAME
    style.font.color.rgb = BLACK
    rpr = style._element.get_or_add_rPr()
    fonts = rpr.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attr}"), FONT_NAME)
    color = rpr.find(qn("w:color"))
    if color is None:
        color = OxmlElement("w:color")
        rpr.append(color)
    color.set(qn("w:val"), "000000")


def insert_after(paragraph, text="", style=None):
    new_element = OxmlElement("w:p")
    paragraph._p.addnext(new_element)
    from docx.text.paragraph import Paragraph

    new_paragraph = Paragraph(new_element, paragraph._parent)
    if style:
        new_paragraph.style = style
    if text:
        new_paragraph.add_run(text)
    return new_paragraph


def add_code_after(paragraph, code, caption):
    caption_paragraph = insert_after(paragraph, caption, "PMRCaption")
    code_paragraph = caption_paragraph
    for line in code.splitlines():
        code_paragraph = insert_after(code_paragraph, line if line else " ", "PMRCode")
        code_paragraph.paragraph_format.left_indent = Inches(0.25)
        code_paragraph.paragraph_format.space_after = Pt(0)
        code_paragraph.paragraph_format.line_spacing = 1.0
        for run in code_paragraph.runs:
            set_run_font(run, 9.5)
    return code_paragraph


def find_paragraph(doc, starts_with):
    for paragraph in doc.paragraphs:
        if paragraph.text.startswith(starts_with):
            return paragraph
    raise ValueError(f"Не найден абзац для вставки: {starts_with}")


def set_all_document_fonts(doc):
    # Задаёт один шрифт и чёрный цвет для обычного текста, таблиц и заголовков.
    for style in doc.styles:
        try:
            set_style_font(style)
        except Exception:
            continue

    # Прямое форматирование также исправляет оставшиеся синие гиперссылки и фрагменты.
    parts = [doc.part]
    for section in doc.sections:
        parts.extend([section.header.part, section.footer.part])
        if section.first_page_header:
            parts.append(section.first_page_header.part)
        if section.first_page_footer:
            parts.append(section.first_page_footer.part)
        if section.even_page_header:
            parts.append(section.even_page_header.part)
        if section.even_page_footer:
            parts.append(section.even_page_footer.part)
    seen = set()
    for part in parts:
        if part.partname in seen:
            continue
        seen.add(part.partname)
        for rpr in part._element.iter(qn("w:rPr")):
            fonts = rpr.find(qn("w:rFonts"))
            if fonts is None:
                fonts = OxmlElement("w:rFonts")
                rpr.insert(0, fonts)
            for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
                fonts.set(qn(f"w:{attr}"), FONT_NAME)
            color = rpr.find(qn("w:color"))
            if color is None:
                color = OxmlElement("w:color")
                rpr.append(color)
            color.set(qn("w:val"), "000000")

    # Применяет шрифт и цвет напрямую ко всем текстовым фрагментам документа.
    for paragraph in doc.paragraphs:
        for run in paragraph.runs:
            set_run_font(run)
    for table in doc.tables:
        table.style = "Table Grid"
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        set_run_font(run)
    for section in doc.sections:
        for part in [section.header, section.footer, section.first_page_header, section.first_page_footer,
                     section.even_page_header, section.even_page_footer]:
            for paragraph in part.paragraphs:
                for run in paragraph.runs:
                    set_run_font(run)


def remove_unused_media(docx_path):
    # Удаляет из архива DOCX неиспользуемые старые изображения, чтобы не носить их с файлом.
    with ZipFile(docx_path, "r") as source_zip:
        files = {name: source_zip.read(name) for name in source_zip.namelist()}

    ns = {
        "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    }
    remove_relationships = []
    kept_media = set()
    for rels_path, rels_bytes in list(files.items()):
        if not rels_path.endswith(".rels"):
            continue
        if "/_rels/" not in rels_path:
            continue
        folder, rel_name = rels_path.rsplit("/_rels/", 1)
        source_xml = folder + "/" + rel_name[:-5]
        if source_xml not in files:
            continue
        root = ET.fromstring(rels_bytes)
        source_root = ET.fromstring(files[source_xml])
        used_ids = set()
        for element in source_root.iter():
            for attr_name, value in element.attrib.items():
                if attr_name.startswith("{" + ns["r"] + "}"):
                    used_ids.add(value)
        changed = False
        for relation in list(root):
            if relation.get("Type", "").endswith("/image"):
                target = relation.get("Target", "")
                rel_id = relation.get("Id")
                if rel_id not in used_ids:
                    root.remove(relation)
                    changed = True
                    remove_relationships.append((rels_path, rel_id))
                elif target:
                    media_path = target.lstrip("/") if target.startswith("/") else folder + "/" + target
                    media_path = os.path.normpath(media_path).replace("\\", "/")
                    kept_media.add(media_path)
        if changed:
            files[rels_path] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    for path in list(files):
        if path.startswith("word/media/") and path not in kept_media:
            del files[path]

    # Нормализует также неиспользуемые стили Word, чтобы тема не подставила цветной текст.
    for path, data in list(files.items()):
        if not path.endswith(".xml"):
            continue
        try:
            root = etree.fromstring(data)
        except Exception:
            continue
        changed = False
        for fonts in root.iter(qn("w:rFonts")):
            for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
                fonts.set(qn(f"w:{attr}"), FONT_NAME)
            for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme", "csTheme"):
                theme_attr = qn(f"w:{attr}")
                if theme_attr in fonts.attrib:
                    del fonts.attrib[theme_attr]
            changed = True
        for color in root.iter(qn("w:color")):
            color.set(qn("w:val"), "000000")
            for attr in ("themeColor", "themeTint", "themeShade"):
                theme_attr = qn(f"w:{attr}")
                if theme_attr in color.attrib:
                    del color.attrib[theme_attr]
            changed = True
        if changed:
            files[path] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

    temp_path = str(docx_path) + ".tmp"
    with ZipFile(temp_path, "w", ZIP_DEFLATED) as output_zip:
        for name, data in files.items():
            output_zip.writestr(name, data)
    os.replace(temp_path, docx_path)


doc = Document(SOURCE)

# Вставляет фрагмент запроса из текущего js/catalog.js.
p = find_paragraph(doc, "В публичную выборку входят опубликованные товары")
p = insert_after(
    p,
    "Фрагмент ниже взят из js/catalog.js. Он запрашивает только опубликованные товары с положительным остатком и сортирует фотографии по порядку показа.",
    "Normal",
)
catalog_code = """const { data, error } = await supabaseClient
  .from('products')
  .select('id, group_id, name, size, description, price, quantity, is_published, created_at, product_groups(name), product_images(url, sort_order)')
  .eq('is_published', true)
  .gt('quantity', 0)
  .order('created_at', { ascending: false })
  .order('sort_order', { referencedTable: 'product_images', ascending: true });"""
p = add_code_after(p, catalog_code, "Фрагмент 1 — запрос каталога из js/catalog.js")

# Показывает фактический SQL-фрагмент функции расчёта остатка на дату.
p = find_paragraph(doc, "Ведомость сотрудника и общий расход используют v_sales_report")
p = insert_after(
    p,
    "Функция stock_on_date из schema-simple.sql суммирует изменения журнала до выбранной даты. Это SQL, по которому строится ведомость остатков.",
    "Normal",
)
stock_sql = """select g.name, p.name, coalesce(sum(o.quantity_change), 0)::bigint
from products p
join product_groups g on g.id = p.group_id
left join operations o on o.product_id = p.id and o.op_date <= p_date
group by g.name, p.name
order by g.name, p.name;"""
p = add_code_after(p, stock_sql, "Фрагмент 2 — запрос функции stock_on_date из schema-simple.sql")

# Добавляет определение реального представления для отчёта по продажам.
p = find_paragraph(doc, "Акт сверки использует v_supplier_reconciliation")
p = insert_after(
    p,
    "Представление v_sales_report определено в schema-simple.sql и рассчитывает сумму строки по количеству и цене за одну штуку.",
    "Normal",
)
sales_view_sql = """create view v_sales_report with (security_invoker = true) as
select s.doc_date, s.id as doc_number, e.full_name as employee,
       p.name as product, s.quantity, s.price,
       s.quantity * s.price as amount
from sales s
join employees e on e.id = s.employee_id
join products p on p.id = s.product_id;"""
p = add_code_after(p, sales_view_sql, "Фрагмент 3 — определение v_sales_report из schema-simple.sql")

# Показывает проверку остатка и запись в журнал в реальном триггере продаж.
p = find_paragraph(doc, "Триггер apply_receipt() увеличивает остаток")
p = insert_after(
    p,
    "Следующий фрагмент приведён из apply_sale() в schema-simple.sql. Обновление выполняется только при достаточном остатке; иначе PostgreSQL отменяет вставку документа.",
    "Normal",
)
trigger_sql = """update products set quantity = quantity - new.quantity
where id = new.product_id and quantity >= new.quantity;

if not found then
  raise exception 'Недостаточно товара на складе';
end if;

insert into operations
  (op_date, op_type, product_id, quantity_change, employee_id, doc_id)
values
  (new.doc_date, 'sale', new.product_id, -new.quantity,
   new.employee_id, new.id);"""
p = add_code_after(p, trigger_sql, "Фрагмент 4 — списание остатка и запись в operations")

# Показывает код административного отчёта, который передаёт фильтры в Supabase.
p = find_paragraph(doc, "Сначала выполняется запрос. При ошибке база возвращает сообщение")
p = insert_after(
    p,
    "В js/admin/reports.js запрос ведомости продаж строится из представления v_sales_report. Период и выбранный сотрудник добавляются как условия запроса.",
    "Normal",
)
report_code = """let query = supabaseClient.from('v_sales_report')
  .select('*').order('doc_date').order('doc_number');
if (from) query = query.gte('doc_date', from);
if (to) query = query.lte('doc_date', to);
if (type === 'employee-sales') {
  const selectedName = container.querySelector(
    '[data-report-employee] option:checked'
  ).textContent;
  query = query.eq('employee', selectedName);
}
const { data, error } = await query;"""
p = add_code_after(p, report_code, "Фрагмент 5 — запрос отчёта из js/admin/reports.js")

# Применяет единый Times New Roman и чёрный цвет ко всем абзацам и таблицам.
set_all_document_fonts(doc)
doc.save(OUTPUT)
remove_unused_media(OUTPUT)

print(f"Готово: {OUTPUT}")
