from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math

OUT = Path('.docx_render/physical-model.png')
W, H = 2600, 1810
im = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(im)
font = ImageFont.truetype(r'C:\Windows\Fonts\times.ttf', 28)
small = ImageFont.truetype(r'C:\Windows\Fonts\times.ttf', 25)
bold = ImageFont.truetype(r'C:\Windows\Fonts\timesbd.ttf', 36)
title = ImageFont.truetype(r'C:\Windows\Fonts\timesbd.ttf', 46)
ink = (0, 0, 0)
header_fill = (235, 235, 235)

def arrow(points, label=None, label_at=None, dashed=False):
    # Стрелка показывает направление связи и заканчивается у таблицы-потомка.
    for (x1, y1), (x2, y2) in zip(points[:-1], points[1:]):
        dx, dy = x2-x1, y2-y1
        length = max(1, math.hypot(dx, dy))
        ux, uy = dx/length, dy/length
        pos = 0
        while pos < length - 14:
            end = min(pos + (18 if dashed else length), length - 14)
            d.line((x1+ux*pos, y1+uy*pos, x1+ux*end, y1+uy*end), fill=ink, width=3)
            pos = end + (11 if dashed else length)
    x1, y1 = points[-2]
    x2, y2 = points[-1]
    angle = math.atan2(y2-y1, x2-x1)
    size = 17
    d.polygon([(x2,y2), (x2-size*math.cos(angle-.55), y2-size*math.sin(angle-.55)),
               (x2-size*math.cos(angle+.55), y2-size*math.sin(angle+.55))], fill=ink)
    if label and label_at:
        box = d.textbbox(label_at, label, font=bold, anchor='mm')
        d.rectangle((box[0]-8, box[1]-5, box[2]+8, box[3]+5), fill='white')
        d.text(label_at, label, font=bold, fill=ink, anchor='mm')

def table(x, y, w, name, fields):
    # Таблица оформлена как физическая сущность: поле, тип данных и ограничения.
    row_h, head_h = 39, 54
    height = head_h + row_h * len(fields)
    d.rectangle((x, y, x+w, y+height), outline=ink, width=3)
    d.rectangle((x+1, y+1, x+w-1, y+head_h), fill=header_fill)
    d.line((x, y+head_h, x+w, y+head_h), fill=ink, width=2)
    d.text((x+w/2, y+head_h/2), name, font=bold, fill=ink, anchor='mm')
    for i, (field, data_type, constraint) in enumerate(fields):
        yy = y + head_h + i*row_h
        if i:
            d.line((x, yy, x+w, yy), fill=(145,145,145), width=1)
        d.text((x+16, yy+row_h/2), field, font=small, fill=ink, anchor='lm')
        d.text((x+w*.59, yy+row_h/2), data_type, font=small, fill=ink, anchor='mm')
        d.text((x+w-15, yy+row_h/2), constraint, font=small, fill=ink, anchor='rm')
    return height

# Заголовок модели.
d.text((W/2, 22), 'ФИЗИЧЕСКАЯ МОДЕЛЬ ДАННЫХ ИС «RIPPLE STOCK»', font=title, fill=ink, anchor='mt')
d.text((W/2, 82), 'PostgreSQL / Supabase', font=font, fill=ink, anchor='mt')

# Основные связи рисуются в свободных промежутках между таблицами.
arrow([(485, 267), (650, 267)], '1 — N', (565, 235))
arrow([(1250, 229), (1800, 283)], '1 — N', (1525, 250))
arrow([(720, 563), (720, 625), (290, 625), (290, 690)], '1 — N', (505, 625))
arrow([(960, 563), (960, 690)], '1 — N', (1015, 625))
arrow([(1120, 563), (1120, 625), (1575, 625), (1575, 690)], '1 — N', (1370, 625))
arrow([(1250, 575), (1940, 575), (1940, 880)], '1 — N', (1800, 575))
arrow([(515, 900), (700, 900)], '1 — 0..1', (607, 855))
arrow([(1490, 1510), (2560, 1510), (2560, 958), (2400, 958)], '1 — N', (1970, 1510))
arrow([(1060, 1375), (1060, 1240), (1100, 1036)], '1 — N', (1015, 1190))
arrow([(1390, 1375), (1390, 1240), (1560, 1036)], '1 — N', (1450, 1190))
arrow([(495, 1460), (720, 1460), (930, 1487)], '0..1 — 0..1', (710, 1420))

# Каталог: группы, карточки товаров и фотографии товара.
table(35, 190, 450, 'product_groups', [
    ('id', 'bigint', 'PK'), ('name', 'text', 'UQ, NN'),
])
table(650, 155, 600, 'products', [
    ('id', 'bigint', 'PK'), ('group_id', 'bigint', 'FK, NN'), ('name', 'text', 'NN'),
    ('size', 'text', ''), ('description', 'text', ''), ('price', 'numeric(10,2)', 'NN, CK'),
    ('quantity', 'integer', 'NN, CK'), ('is_published', 'boolean', 'NN'), ('created_at', 'timestamptz', 'NN'),
])
table(1800, 190, 600, 'product_images', [
    ('id', 'bigint', 'PK'), ('product_id', 'bigint', 'FK, NN'), ('url', 'text', 'NN'), ('sort_order', 'integer', 'NN'),
])

# Заявки и документы магазина.
table(35, 690, 480, 'leads', [
    ('id', 'bigint', 'PK'), ('product_id', 'bigint', 'FK, NN'), ('quantity', 'integer', 'NN, CK'),
    ('client_name', 'text', ''), ('contact_type', 'text', 'NN, CK'), ('contact_value', 'text', 'NN'),
    ('comment', 'text', ''), ('status', 'text', 'NN, CK'), ('created_at', 'timestamptz', 'NN'),
])
table(700, 690, 520, 'sales', [
    ('id', 'bigint', 'PK'), ('doc_date', 'date', 'NN'), ('product_id', 'bigint', 'FK, NN'),
    ('quantity', 'integer', 'NN, CK'), ('price', 'numeric(10,2)', 'NN, CK'), ('customer_name', 'text', ''),
    ('lead_id', 'bigint', 'FK, UQ'), ('employee_id', 'bigint', 'FK, NN'),
])
table(1320, 690, 550, 'receipts', [
    ('id', 'bigint', 'PK'), ('doc_date', 'date', 'NN'), ('supplier', 'text', 'NN'),
    ('product_id', 'bigint', 'FK, NN'), ('quantity', 'integer', 'NN, CK'),
    ('purchase_price', 'numeric(10,2)', 'NN, CK'), ('paid_amount', 'numeric(10,2)', 'NN, CK'),
    ('employee_id', 'bigint', 'FK, NN'),
])
table(1940, 690, 460, 'operations', [
    ('id', 'bigint', 'PK'), ('op_date', 'date', 'NN'), ('op_type', 'text', 'NN, CK'),
    ('product_id', 'bigint', 'FK, NN'), ('quantity_change', 'integer', 'NN'),
    ('employee_id', 'bigint', 'FK'), ('doc_id', 'bigint', 'NN'),
])

# Пользовательская учётная запись связывается с карточкой сотрудника.
table(35, 1400, 460, 'auth.users (Supabase)', [('id', 'uuid', 'PK')])
table(930, 1375, 560, 'employees', [
    ('id', 'bigint', 'PK'), ('user_id', 'uuid', 'FK, UQ'), ('full_name', 'text', 'NN'),
    ('position', 'text', ''), ('phone', 'text', ''),
])

# Легенда отделяет реальные внешние ключи от записи журнала через триггер.
d.text((W/2, 1640), 'PK — первичный ключ; FK — внешний ключ; NN — NOT NULL; UQ — UNIQUE; CK — CHECK.', font=font, fill=ink, anchor='mm')
d.text((W/2, 1685), 'Связь leads → sales — необязательная и уникальная; операции создаются триггерами из receipts / sales.', font=small, fill=ink, anchor='mm')
d.text((W/2, 1725), 'operations.doc_id вместе с op_type указывает на документ; внешний ключ для этой пары не задан.', font=small, fill=ink, anchor='mm')
im.save(OUT, dpi=(220, 220), optimize=True)
print(OUT, im.size)



