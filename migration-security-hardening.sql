-- Ужесточает доступ к товарам, заявкам и документам без изменения данных.
-- Выполни один раз в Supabase -> SQL Editor после проверки на резервной копии.

begin;

-- Оставляет публичное чтение только опубликованных товаров с положительным остатком.
drop policy if exists "public read products" on public.products;
create policy "public read products" on public.products
  for select to anon, authenticated
  using (is_published and quantity > 0);

drop policy if exists "public read images" on public.product_images;
create policy "public read images" on public.product_images
  for select to anon, authenticated
  using (
    exists (
      select 1
      from public.products p
      where p.id = product_id
        and p.is_published
        and p.quantity > 0
    )
  );

-- Даже вошедший сотрудник не может менять остаток через прямой UPDATE API.
revoke update on table public.products from public, anon, authenticated;
grant update (group_id, name, size, description, price, is_published)
  on table public.products to authenticated;
revoke all on table public.products from anon;
grant select on table public.products to anon;

-- Публичная форма может создать только заявку на опубликованный товар в наличии.
drop policy if exists "anyone creates lead" on public.leads;
create policy "anyone creates lead" on public.leads
  for insert to anon, authenticated
  with check (
    status = 'new'
    and quantity between 1 and 20
    and length(btrim(contact_value)) between 3 and 200
    and (client_name is null or length(client_name) <= 100)
    and (comment is null or length(comment) <= 3000)
    and exists (
      select 1
      from public.products p
      where p.id = product_id
        and p.is_published
        and p.quantity >= leads.quantity
    )
  );

-- Ограничения применяются к новым записям и не мешают миграции из-за старых данных.
do $$
begin
  if not exists (select 1 from pg_constraint where conname = 'leads_contact_value_length_check' and conrelid = 'public.leads'::regclass) then
    alter table public.leads add constraint leads_contact_value_length_check
      check (length(btrim(contact_value)) between 3 and 200) not valid;
  end if;
  if not exists (select 1 from pg_constraint where conname = 'leads_client_name_length_check' and conrelid = 'public.leads'::regclass) then
    alter table public.leads add constraint leads_client_name_length_check
      check (client_name is null or length(client_name) <= 100) not valid;
  end if;
  if not exists (select 1 from pg_constraint where conname = 'leads_comment_length_check' and conrelid = 'public.leads'::regclass) then
    alter table public.leads add constraint leads_comment_length_check
      check (comment is null or length(comment) <= 3000) not valid;
  end if;
end $$;

-- Запись приходов и продаж разрешена только от имени привязанного сотрудника.
drop policy if exists "staff add receipts" on public.receipts;
create policy "staff add receipts" on public.receipts
  for insert to authenticated
  with check (
    is_staff()
    and exists (
      select 1 from public.employees e
      where e.id = employee_id and e.user_id = (select auth.uid())
    )
  );

drop policy if exists "staff add sales" on public.sales;
create policy "staff add sales" on public.sales
  for insert to authenticated
  with check (
    is_staff()
    and exists (
      select 1 from public.employees e
      where e.id = employee_id and e.user_id = (select auth.uid())
    )
  );

-- Нельзя закрыть заявку, указав в RPC другого сотрудника.
create or replace function public.close_lead_as_sale(
  p_lead_id bigint,
  p_employee_id bigint,
  p_price numeric default null
) returns bigint
language plpgsql
set search_path = pg_catalog, public
as $$
declare
  v_lead public.leads%rowtype;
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

  select * into v_lead
  from public.leads
  where id = p_lead_id
  for update;

  if not found then
    raise exception 'Заявка не найдена';
  end if;
  if v_lead.status = 'closed' then
    raise exception 'Заявка уже закрыта';
  end if;

  insert into public.sales (product_id, quantity, price, customer_name, lead_id, employee_id)
  select v_lead.product_id, v_lead.quantity, coalesce(p_price, p.price),
         v_lead.client_name, p_lead_id, p_employee_id
  from public.products p
  where p.id = v_lead.product_id
  returning id into v_sale;

  update public.leads set status = 'closed' where id = p_lead_id;
  return v_sale;
end;
$$;

-- Скрывает служебные функции от анонимных API-вызовов, оставляя нужные вызовы админки.
create or replace function public.is_staff() returns boolean
language sql security definer stable
set search_path = pg_catalog, public
as $$
  select exists (
    select 1 from public.employees e
    where e.user_id = (select auth.uid())
  );
$$;
revoke execute on function public.is_staff() from public;
grant execute on function public.is_staff() to anon, authenticated;
revoke execute on function public.close_lead_as_sale(bigint, bigint, numeric) from public, anon;
grant execute on function public.close_lead_as_sale(bigint, bigint, numeric) to authenticated;
revoke execute on function public.stock_on_date(date) from public, anon;
grant execute on function public.stock_on_date(date) to authenticated;
alter function public.apply_receipt() set search_path = pg_catalog, public;
alter function public.apply_sale() set search_path = pg_catalog, public;
revoke execute on function public.apply_receipt() from public, anon, authenticated;
revoke execute on function public.apply_sale() from public, anon, authenticated;

commit;
