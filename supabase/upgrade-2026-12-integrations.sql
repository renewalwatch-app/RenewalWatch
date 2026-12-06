-- RenewalWatch upgrade (Dec 2026): 3 free domain/SSL monitors, Teams/Slack alerts,
-- Microsoft 365 licence sync, and names from Google sign-in.
-- Run once in Supabase > SQL Editor. Safe to run again.

-- ---------- 1. Free plan may track up to 3 domains or SSL certificates ----------
create or replace function public.enforce_item_limits() returns trigger
language plpgsql security definer set search_path = public as $$
declare
  p text;
  cnt int;
  free_cats text[] := array['computer','peripheral','printer','mobile','warranty','other_hw'];
  monitor_cats text[] := array['domain','ssl'];
begin
  new.updated_at := now();
  -- Let row level security reject non-members without revealing anything.
  if auth.uid() is not null and not is_member(new.workspace_id) then return new; end if;
  select plan into p from workspaces where id = new.workspace_id;
  if p = 'free' and (tg_op = 'INSERT' or old.category is distinct from new.category) then
    if new.category = any(monitor_cats) then
      select count(*) into cnt from items where workspace_id = new.workspace_id and category = any(monitor_cats);
      if cnt >= 3 then
        raise exception 'FREE_MONITOR_LIMIT: The free plan includes 3 domains or SSL certificates.';
      end if;
    elsif not (new.category = any(free_cats)) then
      raise exception 'PRO_CATEGORY: This category is part of the Pro plan.';
    end if;
  end if;
  if p = 'free' and tg_op = 'INSERT' then
    select count(*) into cnt from items where workspace_id = new.workspace_id;
    if cnt >= 25 then
      raise exception 'FREE_LIMIT: The free plan holds up to 25 items.';
    end if;
  end if;
  return new;
end;
$$;

-- ---------- 2. Teams / Slack alerts ----------
alter table public.workspaces add column if not exists chat_webhook text;
alter table public.workspaces drop constraint if exists chat_webhook_allowed;
alter table public.workspaces add constraint chat_webhook_allowed check (
  chat_webhook is null
  or chat_webhook ~ '^https://hooks\.slack\.com/'
  or chat_webhook ~ '^https://[a-z0-9.-]+\.(logic\.azure\.com|powerplatform\.com|webhook\.office\.com)(:443)?/'
);
grant update (chat_webhook) on public.workspaces to authenticated;

create or replace function public.enforce_workspace_settings() returns trigger
language plpgsql set search_path = public as $$
begin
  -- Custom reminders, extra recipients and chat alerts are Pro features.
  -- Only applies to signed-in users; the server (service role) can change anything.
  if new.plan = 'free' and coalesce(auth.jwt() ->> 'role', '') = 'authenticated'
     and (new.reminder_days is distinct from old.reminder_days
          or new.notify_emails is distinct from old.notify_emails
          or (new.chat_webhook is distinct from old.chat_webhook and new.chat_webhook is not null)) then
    raise exception 'PRO_SETTING: This setting is part of the Pro plan.';
  end if;
  return new;
end;
$$;

-- ---------- 3. Microsoft 365 connection (set only by the server after Microsoft verifies the admin) ----------
alter table public.workspaces add column if not exists m365_tenant_id text;
alter table public.workspaces add column if not exists m365_connected_at timestamptz;
alter table public.workspaces add column if not exists m365_last_sync timestamptz;
alter table public.workspaces add column if not exists m365_error text;
-- Users can read these (to show status) but never write them.
revoke update (m365_tenant_id, m365_connected_at, m365_last_sync, m365_error) on public.workspaces from authenticated;

-- ---------- 4. Keep the person's name from Google sign-in ----------
alter table public.signups add column if not exists name text;

create or replace function public.log_signup() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  begin
    insert into public.signups (id, email, name, signed_up_at, source)
      values (new.id, lower(new.email),
              nullif(coalesce(new.raw_user_meta_data ->> 'full_name', new.raw_user_meta_data ->> 'name'), ''),
              coalesce(new.created_at, now()),
              coalesce(new.raw_user_meta_data -> 'source',
                       case when new.raw_app_meta_data ->> 'provider' = 'google' then '{"via":"google"}'::jsonb else '{}'::jsonb end))
      on conflict (id) do nothing;
  exception when others then
    raise warning 'log_signup insert failed: %', sqlerrm;
  end;
  begin
    perform net.http_post(
      url := 'https://www.renewalwatch.ca/api/new-signup',
      body := jsonb_build_object('id', new.id),
      headers := '{"Content-Type": "application/json"}'::jsonb
    );
  exception when others then
    raise warning 'log_signup notify failed: %', sqlerrm;  -- the daily job sends it instead
  end;
  return new;
end;
$$;

-- Fill in names for anyone who already signed up with Google.
update public.signups s set name = nullif(coalesce(u.raw_user_meta_data ->> 'full_name', u.raw_user_meta_data ->> 'name'), '')
  from auth.users u where u.id = s.id and s.name is null;

drop view if exists public.admin_users;
create view public.admin_users with (security_invoker = on) as
select
  s.email,
  s.name,
  to_char(s.signed_up_at at time zone 'America/Toronto', 'YYYY-MM-DD HH24:MI') as signed_up_toronto,
  coalesce(u.raw_app_meta_data ->> 'provider', 'email') as signed_up_with,
  (u.email_confirmed_at is not null) as email_confirmed,
  to_char(u.last_sign_in_at at time zone 'America/Toronto', 'YYYY-MM-DD HH24:MI') as last_sign_in_toronto,
  w.name as workspace,
  coalesce(w.plan, 'deleted') as plan,
  (select count(*) from public.items i where i.workspace_id = w.id) as items,
  (w.m365_tenant_id is not null) as m365_connected,
  (w.chat_webhook is not null) as chat_alerts,
  s.source ->> 'ref' as came_from,
  s.source ->> 'landing' as first_page,
  s.source ->> 'utm' as campaign,
  s.id as user_id
from public.signups s
left join auth.users u on u.id = s.id
left join public.members m on m.user_id = s.id and m.role = 'owner'
left join public.workspaces w on w.id = m.workspace_id
order by s.signed_up_at desc;
revoke all on public.admin_users from anon, authenticated;
