-- RenewalWatch upgrade: sign-up log + instant "new sign-up" email.
-- Run once in Supabase > SQL Editor. Safe to run again.

-- 1. pg_net lets the database call your website when someone signs up.
create extension if not exists pg_net;

-- 2. Permanent log of every sign-up. Rows stay even if the user later deletes their account.
create table if not exists public.signups (
  id uuid primary key,                       -- same as the user's id
  email text not null,
  signed_up_at timestamptz not null default now(),
  source jsonb not null default '{}'::jsonb, -- where they came from: referrer, first page, utm
  notified_at timestamptz                    -- when the "new sign-up" email went out
);
alter table public.signups enable row level security;   -- no policies: only you (dashboard) and the server can read it
revoke all on public.signups from anon, authenticated;
grant select, insert, update on public.signups to service_role;

-- 3. When a user is created: log them and ask the website to send the notification email.
--    Wrapped so a problem here can never block someone from signing up.
create or replace function public.log_signup() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  begin
    insert into public.signups (id, email, signed_up_at, source)
      values (new.id, lower(new.email), coalesce(new.created_at, now()),
              coalesce(new.raw_user_meta_data -> 'source', '{}'::jsonb))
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

drop trigger if exists on_auth_user_logged on auth.users;
create trigger on_auth_user_logged after insert on auth.users
  for each row execute function public.log_signup();

-- 4. Add everyone who signed up before today (marked as already notified, so no flood of emails).
insert into public.signups (id, email, signed_up_at, notified_at)
  select id, lower(email), created_at, now() from auth.users
  on conflict (id) do nothing;

-- 5. One-stop view of all users. Open it in Table Editor (public > admin_users) or run:
--    select * from admin_users;
create or replace view public.admin_users with (security_invoker = on) as
select
  s.email,
  to_char(s.signed_up_at at time zone 'America/Toronto', 'YYYY-MM-DD HH24:MI') as signed_up_toronto,
  (u.email_confirmed_at is not null) as email_confirmed,
  to_char(u.last_sign_in_at at time zone 'America/Toronto', 'YYYY-MM-DD HH24:MI') as last_sign_in_toronto,
  w.name as workspace,
  coalesce(w.plan, 'deleted') as plan,
  (select count(*) from public.items i where i.workspace_id = w.id) as items,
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
