-- =====================================================================
-- Ripple Stock: УПРОЩЁННАЯ схема (8 таблиц)
-- Запускать целиком в Supabase -> SQL Editor (новый проект)
-- Упрощения: один документ = один товар, фото вынесены отдельно, поставщик = текст
-- =====================================================================


-- ---------------------------------------------------------------------
-- 1. ТАБЛИЦЫ
-- ---------------------------------------------------------------------

-- Сотрудники (привязаны к аккаунтам Supabase Auth)
create table employees (
  id        bigint generated always as identity primary key,
  user_id   uuid unique references auth.users(id) on delete set null,
  full_name text not null,
  position  text,
  phone     text
);

-- Группы товаров (справочник)
create table product_groups (
  id   bigint generated always as identity primary key,
  name text not null unique
);

-- Товары (остаток quantity меняют ТОЛЬКО триггеры ниже)
create table products (
  id           bigint generated always as identity primary key,
  group_id     bigint not null references product_groups(id),
  name         text not null,
  size         text,
  description  text,
  price        numeric(10,2) not null check (price >= 0),
  quantity     integer not null default 0 check (quantity >= 0),
  is_published boolean not null default true,      -- показывать ли в публичном каталоге
  created_at   timestamptz not null default now()
);

-- У одного товара может быть несколько фотографий; sort_order задаёт порядок галереи
create table product_images (
  id         bigint generated always as identity primary key,
  product_id bigint not null references products(id) on delete cascade,
  url        text not null,
  sort_order integer not null default 0
);

-- Заявки клиентов с сайта / Mini App
create table leads (
  id            bigint generated always as identity primary key,
  product_id    bigint not null references products(id),
  quantity      integer not null default 1 check (quantity > 0),
  client_name   text,
  contact_type  text not null check (contact_type in ('telegram', 'phone', 'instagram', 'other')),
  contact_value text not null,
  comment       text,
  status        text not null default 'new' check (status in ('new', 'in_progress', 'closed')),
  created_at    timestamptz not null default now()
);

-- Приходные документы (закупка): один документ = один товар
create table receipts (
  id             bigint generated always as identity primary key,   -- он же номер документа
  doc_date       date not null default current_date,
  supplier       text not null,                                     -- поставщик простым текстом
  product_id     bigint not null references products(id),
  quantity       integer not null check (quantity > 0),
  purchase_price numeric(10,2) not null check (purchase_price >= 0),
  paid_amount    numeric(10,2) not null default 0 check (paid_amount >= 0),  -- сколько оплачено поставщику
  employee_id    bigint not null references employees(id)
);

-- Расходные документы (продажа): один документ = один товар
create table sales (
  id            bigint generated always as identity primary key,
  doc_date      date not null default current_date,
  product_id    bigint not null references products(id),
  quantity      integer not null default 1 check (quantity > 0),
  price         numeric(10,2) not null check (price >= 0),
  customer_name text,
  lead_id       bigint unique references leads(id) on delete set null,   -- из какой заявки родилась продажа
  employee_id   bigint not null references employees(id)
);

-- Журнал текущих операций (заполняется триггерами, руками не правится)
create table operations (
  id              bigint generated always as identity primary key,
  op_date         date not null,
  op_type         text not null check (op_type in ('receipt', 'sale')),
  product_id      bigint not null references products(id),
  quantity_change integer not null,                 -- + приход, - расход
  employee_id     bigint references employees(id) on delete set null,
  doc_id          bigint not null                   -- id приходного или расходного документа
);

create index on products (group_id);
create index on product_images (product_id);
create index on leads (status, created_at desc);
create index on operations (op_date, product_id);


-- ---------------------------------------------------------------------
-- 2. ТРИГГЕРЫ: пересчёт остатков + запись в журнал
--    security definer: триггер сам меняет products и operations
-- ---------------------------------------------------------------------

create or replace function apply_receipt() returns trigger
language plpgsql security definer set search_path = pg_catalog, public as $$
begin
  update products set quantity = quantity + new.quantity where id = new.product_id;

  insert into operations (op_date, op_type, product_id, quantity_change, employee_id, doc_id)
  values (new.doc_date, 'receipt', new.product_id, new.quantity, new.employee_id, new.id);

  return new;
end $$;

create trigger trg_receipt_apply
  after insert on receipts
  for each row execute function apply_receipt();


create or replace function apply_sale() returns trigger
language plpgsql security definer set search_path = pg_catalog, public as $$
begin
  -- списываем, только если хватает остатка
  update products set quantity = quantity - new.quantity
  where id = new.product_id and quantity >= new.quantity;

  if not found then
    raise exception 'Недостаточно товара на складе (product_id = %)', new.product_id;
  end if;

  insert into operations (op_date, op_type, product_id, quantity_change, employee_id, doc_id)
  values (new.doc_date, 'sale', new.product_id, -new.quantity, new.employee_id, new.id);

  return new;
end $$;

create trigger trg_sale_apply
  after insert on sales
  for each row execute function apply_sale();


-- ---------------------------------------------------------------------
-- 3. ФУНКЦИЯ: закрыть заявку и сразу оформить расходный документ
--    Вызов из JS: supabase.rpc('close_lead_as_sale', { p_lead_id: 1, p_employee_id: 1, p_price: 1000 })
-- ---------------------------------------------------------------------

create or replace function close_lead_as_sale(
  p_lead_id     bigint,
  p_employee_id bigint,
  p_price       numeric default null     -- если не передать, берётся цена из каталога
) returns bigint
language plpgsql set search_path = pg_catalog, public as $$
declare
  v_lead leads%rowtype;
  v_sale bigint;
begin
  if not exists (
    select 1 from public.employees e
    where e.id = p_employee_id and e.user_id = (select auth.uid())
  ) then
    raise exception 'Продажу может оформить только текущий сотрудник';
  end if;
  if p_price is not null and p_price < 0 then
    raise exception 'Цена за штуку не может быть отрицательной';
  end if;

  select * into v_lead from public.leads where id = p_lead_id for update;
  if not found then
    raise exception 'Заявка не найдена';
  end if;
  if v_lead.status = 'closed' then
    raise exception 'Заявка уже закрыта';
  end if;

  insert into sales (product_id, quantity, price, customer_name, lead_id, employee_id)
  select v_lead.product_id, v_lead.quantity, coalesce(p_price, p.price), v_lead.client_name, p_lead_id, p_employee_id
  from products p where p.id = v_lead.product_id
  returning id into v_sale;                -- триггер спишет остаток и запишет в журнал

  update leads set status = 'closed' where id = p_lead_id;

  return v_sale;
end $$;


-- ---------------------------------------------------------------------
-- 4. ОТЧЁТЫ (фильтр по периоду / сотруднику делается в запросе .gte/.lte/.eq)
--    security_invoker: права проверяются по тому, кто запрашивает
-- ---------------------------------------------------------------------

-- Отчёт 1: ведомость остатков по группам на дату
create or replace function stock_on_date(p_date date)
returns table (group_name text, product_name text, quantity bigint)
language sql stable as $$
  select g.name, p.name, coalesce(sum(o.quantity_change), 0)::bigint
  from products p
  join product_groups g on g.id = p.group_id
  left join operations o on o.product_id = p.id and o.op_date <= p_date
  group by g.name, p.name
  order by g.name, p.name;
$$;

-- Отчёт 2: ведомость прихода за период
create view v_receipts_report with (security_invoker = true) as
select r.doc_date, r.id as doc_number, r.supplier, p.name as product,
       r.quantity, r.purchase_price, r.quantity * r.purchase_price as amount
from receipts r
join products p on p.id = r.product_id;

-- Отчёты 3 и 4: ведомость расхода за период и реализация по сотруднику
create view v_sales_report with (security_invoker = true) as
select s.doc_date, s.id as doc_number, e.full_name as employee, p.name as product,
       s.quantity, s.price, s.quantity * s.price as amount
from sales s
join employees e on e.id = s.employee_id
join products p  on p.id = s.product_id;

-- Отчёт 5: акт сверки с поставщиком (поставлено / оплачено / долг)
create view v_supplier_reconciliation with (security_invoker = true) as
select r.supplier, r.doc_date, r.id as doc_number,
       r.quantity * r.purchase_price                    as delivered,
       r.paid_amount                                    as paid,
       r.quantity * r.purchase_price - r.paid_amount    as debt
from receipts r;

-- Требования на закупку: группы, где за 30 дней продали больше, чем лежит в наличии
create view v_purchase_requirements with (security_invoker = true) as
select g.name as group_name,
       sold.units                                  as sold_30d,
       coalesce(stock.units, 0)                    as in_stock,
       sold.units - coalesce(stock.units, 0)       as to_buy
from product_groups g
join (
  select p.group_id, sum(-o.quantity_change) as units
  from operations o join products p on p.id = o.product_id
  where o.op_type = 'sale' and o.op_date >= current_date - 30
  group by p.group_id
) sold on sold.group_id = g.id
left join (
  select group_id, sum(quantity) as units from products group by group_id
) stock on stock.group_id = g.id
where sold.units > coalesce(stock.units, 0);


-- ---------------------------------------------------------------------
-- 5. БЕЗОПАСНОСТЬ (RLS)
--    Посетитель: читает опубликованные товары и создаёт заявку.
--    Сотрудник (есть в таблице employees): работает со всем остальным.
-- ---------------------------------------------------------------------

create or replace function is_staff() returns boolean
language sql security definer stable set search_path = pg_catalog, public as $$
  select exists (select 1 from public.employees where user_id = (select auth.uid()));
$$;

alter table employees      enable row level security;
alter table product_groups enable row level security;
alter table products       enable row level security;
alter table product_images enable row level security;
alter table leads          enable row level security;
alter table receipts       enable row level security;
alter table sales          enable row level security;
alter table operations     enable row level security;

create policy "staff manage employees" on employees for all using (is_staff()) with check (is_staff());

create policy "public read groups"     on product_groups for select to anon, authenticated using (true);
create policy "staff manage groups"    on product_groups for all using (is_staff()) with check (is_staff());

create policy "public read products"   on products for select to anon, authenticated using (is_published and quantity > 0);
create policy "staff manage products"  on products for all using (is_staff()) with check (is_staff());

create policy "public read images" on product_images for select to anon, authenticated
  using (exists (select 1 from public.products p where p.id = product_id and p.is_published and p.quantity > 0));
create policy "staff manage images" on product_images for all
  using (is_staff()) with check (is_staff());

-- заявку может создать кто угодно (только со статусом new), читает и ведёт персонал
create policy "anyone creates lead" on leads for insert to anon, authenticated with check (
  status = 'new'
  and quantity between 1 and 20
  and length(btrim(contact_value)) between 3 and 200
  and (client_name is null or length(client_name) <= 100)
  and (comment is null or length(comment) <= 3000)
  and exists (
    select 1 from public.products p
    where p.id = product_id and p.is_published and p.quantity >= leads.quantity
  )
);
create policy "staff manage leads"  on leads for all using (is_staff()) with check (is_staff());

-- документы: только просмотр и добавление (правок задним числом нет, иначе остатки разъедутся)
create policy "staff read receipts"  on receipts   for select using (is_staff());
create policy "staff add receipts"   on receipts   for insert with check (
  is_staff() and exists (select 1 from public.employees e where e.id = employee_id and e.user_id = (select auth.uid()))
);
create policy "staff read sales"     on sales      for select using (is_staff());
create policy "staff add sales"      on sales      for insert with check (
  is_staff() and exists (select 1 from public.employees e where e.id = employee_id and e.user_id = (select auth.uid()))
);
create policy "staff read operations" on operations for select using (is_staff());


-- ---------------------------------------------------------------------
-- 6. ХРАНИЛИЩЕ ФОТО ТОВАРОВ
-- ---------------------------------------------------------------------

insert into storage.buckets (id, name, public) values ('product-photos', 'product-photos', true);

create policy "public read photos"  on storage.objects for select
  using (bucket_id = 'product-photos');
create policy "staff manage photos" on storage.objects for all
  using (bucket_id = 'product-photos' and is_staff())
  with check (bucket_id = 'product-photos' and is_staff());

-- Посетитель читает каталог и создаёт заявки; сотрудник меняет только поля карточки,
-- а количество товара нельзя обновить напрямую через клиентский API.
revoke all on table public.products from anon;
grant select on table public.products to anon;
revoke update on table public.products from public, anon, authenticated;
grant update (group_id, name, size, description, price, is_published)
  on table public.products to authenticated;

-- Функции отчёта и закрытия заявки не должны вызываться без входа.
revoke execute on function public.close_lead_as_sale(bigint, bigint, numeric) from public, anon;
grant execute on function public.close_lead_as_sale(bigint, bigint, numeric) to authenticated;
revoke execute on function public.stock_on_date(date) from public, anon;
grant execute on function public.stock_on_date(date) to authenticated;
revoke execute on function public.is_staff() from public;
grant execute on function public.is_staff() to anon, authenticated;
revoke execute on function public.apply_receipt() from public, anon, authenticated;
revoke execute on function public.apply_sale() from public, anon, authenticated;


-- ---------------------------------------------------------------------
-- 7. ТЕСТОВЫЕ ДАННЫЕ (справочник групп: по ТЗ 5-7 записей)
-- ---------------------------------------------------------------------

insert into product_groups (name) values
  ('Верхняя одежда'), ('Худи и свитшоты'), ('Футболки и поло'),
  ('Джинсы и брюки'), ('Обувь'), ('Аксессуары');

-- Первого сотрудника добавить вручную ПОСЛЕ создания аккаунта в Authentication -> Users:
-- insert into employees (user_id, full_name, position)
-- values ('<UUID из Authentication -> Users>', 'Гидирим Михаил Викторович', 'Администратор');
