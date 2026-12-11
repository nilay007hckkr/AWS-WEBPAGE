-- Counts for the club website: one row per counted thing. The browser can add rows and can do nothing else.
-- Run once in the Supabase SQL editor. It makes one new table and touches no other table or policy.
create table public.events (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  name text not null check (name in ('view', 'scene', 'out', 'read')),
  label text not null check (label ~ '^[A-Za-z0-9/._-]{1,40}$') -- a page path or a word: no spaces, no markup
);

alter table public.events enable row level security;

-- Supabase gives new tables to the browser roles in full; take that back and allow only adding the two fields,
-- so a visitor's browser cannot read rows, change them, delete them or set the time itself.
revoke all on public.events from anon, authenticated;
revoke all on sequence public.events_id_seq from anon, authenticated; -- else they can read the running total, or setval it to the end and stop every insert
grant insert (name, label) on public.events to anon;
create policy events_insert on public.events for insert to anon with check (true);

-- Reading the totals (in the SQL editor, which is not bound by the rules above):
--   select name, label, count(*) from public.events group by 1, 2 order by 3 desc;
