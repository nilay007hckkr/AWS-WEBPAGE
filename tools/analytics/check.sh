#!/bin/sh
# Proves events.sql on a throwaway Postgres in Docker, set up the way Supabase sets up its browser role (anon):
# valid rows go in, everything else is refused.  sh tools/analytics/check.sh
cd "$(dirname "$0")" || exit 1
C=events-check-$$
docker run -d --rm --name $C -e POSTGRES_PASSWORD=x postgres:17-alpine >/dev/null || exit 1
trap 'docker rm -f $C >/dev/null' EXIT
P="docker exec -i $C psql -h 127.0.0.1 -U postgres -v ON_ERROR_STOP=1 -qtA"
n=0; until $P -c 'select 1' >/dev/null 2>&1; do n=$((n + 1)); [ $n -gt 300 ] && { echo 'Postgres did not start'; exit 1; }; done
$P -c "create role anon nologin; create role authenticated nologin; grant usage on schema public to anon, authenticated;
       alter default privileges in schema public grant all on tables to anon, authenticated;
       alter default privileges in schema public grant all on sequences to anon, authenticated;" || exit 1
$P < events.sql || exit 1
fail=0
ok() { $P -c "set role $1; $2" >/dev/null 2>&1 && echo "ok       $1: $2" || { echo "FAIL (should work) $1: $2"; fail=1; }; }
no() { $P -c "set role $1; $2" >/dev/null 2>&1 && { echo "FAIL (should be refused) $1: $2"; fail=1; } || echo "refused  $1: $2"; }
ok anon "insert into public.events (name, label) values ('out', 'meetup')"
ok anon "insert into public.events (name, label) values ('view', '/'), ('scene', 'events'), ('read', 'handbook')"
no anon "insert into public.events (name, label) values ('enter', 'sound')"
no anon "insert into public.events (name, label) values ('x', 'y')"
no anon "insert into public.events (name, label) values ('out', repeat('a', 41))"
ok anon "insert into public.events (name, label) values ('out', repeat('a', 40))"
no anon "insert into public.events (name) values ('out')"
no anon "insert into public.events (name, label) values ('out', '')"
no anon "insert into public.events (name, label) values ('out', '<img src=x onerror=alert(1)>')"
no anon "insert into public.events (name, label) values ('out', 'Call 98765 43210')"
no anon "select last_value from public.events_id_seq"
no anon "select setval('public.events_id_seq', 9223372036854775807)"
no anon "insert into public.events (name, label, at) values ('out', 'old', '2020-01-01')"
no anon "insert into public.events (name, label) values ('out', 'peek') returning id"
no anon "select count(*) from public.events"
no anon "update public.events set label = 'x'"
no anon "delete from public.events"
no authenticated "insert into public.events (name, label) values ('out', 'meetup')"
no authenticated "select count(*) from public.events"
[ "$($P -c 'select count(*) from public.events')" = 5 ] && echo 'ok       5 rows stored' || { echo 'FAIL: row count'; fail=1; }
exit $fail
