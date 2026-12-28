-- RenewalWatch upgrade (Dec 2026): anonymous site statistics for the weekly report.
-- Run once in Supabase > SQL Editor. Safe to run again.
-- Stores no IP addresses, no cookies and nothing that identifies a person:
-- only the page, the referring website, country, phone/computer and a per-tab random id.

create table if not exists public.site_events (
  id bigserial primary key,
  at timestamptz not null default now(),
  kind text not null check (kind in ('view', 'tool')),
  path text,
  ref_host text,
  utm text,
  country text,
  device text,
  sid text,
  detail text
);
create index if not exists site_events_at on public.site_events (at);
alter table public.site_events enable row level security;   -- no policies: only the server can read or write
revoke all on public.site_events from anon, authenticated;
grant select, insert, delete on public.site_events to service_role;
grant usage, select on sequence public.site_events_id_seq to service_role;
