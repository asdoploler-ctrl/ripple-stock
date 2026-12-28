from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

out = Path('.docx_render/er-diagram-times.png')
W, H = 1600, 1120
im = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(im)
reg = ImageFont.truetype(r'C:\Windows\Fonts\times.ttf', 28)
bold = ImageFont.truetype(r'C:\Windows\Fonts\timesbd.ttf', 42)
small_bold = ImageFont.truetype(r'C:\Windows\Fonts\timesbd.ttf', 26)
black = (0, 0, 0)
d.text((W//2, 36), 'СХЕМА СВЯЗЕЙ РЕЛЯЦИОННОЙ БАЗЫ ДАННЫХ', font=bold, fill=black, anchor='mt')
d.text((W//2, 94), 'Стрелка направлена от родительской записи к зависимым записям', font=reg, fill=black, anchor='mt')
rows = [
('auth.users.id', '1 — 0..1', 'employees.user_id (UNIQUE)'),
('product_groups.id', '1 — N', 'products.group_id'),
('products.id', '1 — N', 'product_images.product_id'),
('products.id', '1 — N', 'leads.product_id'),
('products.id', '1 — N', 'receipts.product_id'),
('products.id', '1 — N', 'sales.product_id'),
('products.id', '1 — N', 'operations.product_id'),
('employees.id', '1 — N', 'receipts.employee_id'),
('employees.id', '1 — N', 'sales.employee_id'),
('employees.id', '1 — N', 'operations.employee_id'),
('leads.id', '1 — 0..1', 'sales.lead_id (UNIQUE)'),
('receipts / sales', 'автоматически', 'operations (триггер: doc_id, op_type)'),
]
left_x, left_w = 40, 540
right_x, right_w = 1020, 540
row_top, row_h, gap = 164, 63, 12
for i, (left, rel, right) in enumerate(rows):
    y = row_top + i * (row_h + gap)
    d.rounded_rectangle((left_x, y, left_x + left_w, y + row_h), radius=7, outline=black, width=2)
    d.rounded_rectangle((right_x, y, right_x + right_w, y + row_h), radius=7, outline=black, width=2)
    d.text((left_x + 20, y + row_h // 2), left, font=reg, fill=black, anchor='lm')
    d.text((right_x + 20, y + row_h // 2), right, font=reg, fill=black, anchor='lm')
    mid_y = y + row_h // 2
    d.line((left_x + left_w + 16, mid_y, right_x - 20, mid_y), fill=black, width=3)
    d.polygon([(right_x - 20, mid_y), (right_x - 39, mid_y - 10), (right_x - 39, mid_y + 10)], fill=black)
    box = d.textbbox((800, mid_y), rel, font=small_bold, anchor='mm')
    d.rectangle((box[0] - 8, box[1] - 3, box[2] + 8, box[3] + 3), fill='white')
    d.text((800, mid_y), rel, font=small_bold, fill=black, anchor='mm')
im.save(out, dpi=(200, 200))
print(out)

