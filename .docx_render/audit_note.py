from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.oxml.ns import qn

path = Path(r"C:\Проекты\курсовая\Пояснительная записка Ripple Stock — дополненная.docx")
doc = Document(path)
print("paras", len(doc.paragraphs), "tables", len(doc.tables), "pictures", len(doc.inline_shapes), "size", path.stat().st_size)
with ZipFile(path) as archive:
    media = [name for name in archive.namelist() if name.startswith("word/media/")]
    xml_parts = [name for name in archive.namelist() if name.endswith(".xml")]
    font_names = Counter()
    colors = Counter()
    for name in xml_parts:
        try:
            root = __import__("lxml.etree", fromlist=["etree"]).fromstring(archive.read(name))
        except Exception:
            continue
        for font in root.iter(qn("w:rFonts")):
            font_names.update([tuple(sorted(font.attrib.items()))])
        for color in root.iter(qn("w:color")):
            colors.update([color.get(qn("w:val"), "theme")])
print("media", media)
print("font declarations", font_names.most_common(3))
print("text colors", colors)
print("code paragraphs", sum(1 for p in doc.paragraphs if p.style.name == "PMRCode"))
