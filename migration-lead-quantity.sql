-- Добавляет количество в заявки и переносит его в расходный документ при продаже.
-- Выполни этот файл один раз в Supabase -> SQL Editor.

alter table public.leads
  add column if not exists quantity integer not null default 1;

do $$
begin
  if not exists (
    select 1
    from pg_constraint
    where conname = 'leads_quantity_positive_check'
      and conrelid = 'public.leads'::regclass
  ) then
    alter table public.leads
      add constraint leads_quantity_positive_check check (quantity > 0);
  end if;
end $$;

create or replace function public.close_lead_as_sale(
  p_lead_id bigint,
  p_employee_id bigint,
  p_price numeric default null
) returns bigint
language plpgsql as $$
declare
  v_lead public.leads%rowtype;
  v_sale bigint;
begin
  select * into v_lead from public.leads where id = p_lead_id for update;
  if not found then
    raise exception 'Заявка не найдена';
  end if;
  if v_lead.status = 'closed' then
    raise exception 'Заявка уже закрыта';
  end if;

  insert into public.sales (product_id, quantity, price, customer_name, lead_id, employee_id)
  select v_lead.product_id, v_lead.quantity, coalesce(p_price, p.price), v_lead.client_name, p_lead_id, p_employee_id
  from public.products p
  where p.id = v_lead.product_id
  returning id into v_sale;

  update public.leads set status = 'closed' where id = p_lead_id;
  return v_sale;
end $$;
