# Counting visits (switched off)

The site can count four things, and only for visitors who press "Allow" when asked:
a view of the home page or privacy.html (the article and the 404 page are not counted), a part of the home page reached, a click on a join link, and opening the Handbook or the article.
Each is one row in a table: a word (`view`, `scene`, `out`, `read`), a short label, and the time. No names, no IDs.

Today it is off. `STATS_URL` and `STATS_KEY` in `js/extras.js` are empty, so the site asks nothing,
sends nothing and stores nothing about counting.

## Switching it on

1. The faculty coordinator reads `privacy.html` first, including the part inside `id="stats-on"`:
   visitors only see that part once counting is on.
2. Run `events.sql` in the Supabase SQL editor. It adds one table and touches nothing else.
3. In `js/extras.js` paste the project URL (`https://<ref>.supabase.co`, no slash at the end) into `STATS_URL`
   and the **publishable** key (`sb_publishable_...`) into `STATS_KEY`. Never the secret key.
4. In `vercel.json`, add `connect-src https://<ref>.supabase.co;` to the `Content-Security-Policy` value (then run
   `python3 tools/check_site.py` and paste the new fingerprint it prints into `VERCEL_JSON` in that file):
   exactly that address, nothing wider. Without it the browser blocks every count.
5. On a preview deploy, press Allow, click a join link, and look for the row:
   `select name, label, count(*) from public.events group by 1, 2 order by 3 desc;`
   Then check the browser cannot read the table (this must return an error or `[]`, never rows):
   `curl 'https://<ref>.supabase.co/rest/v1/events' -H 'apikey: <publishable key>'`
   Last, open Logs → API Gateway in the dashboard, find that request, and see what it records (IP address? browser?).
   Make the Supabase paragraph in `privacy.html` say exactly that, and how long your plan keeps it
   (Free 1 day, Pro 7, Team 28, Enterprise 90: https://supabase.com/docs/guides/observability/logs).

To switch it off again, empty the two constants.

## What is known

- `sh tools/analytics/check.sh` runs `events.sql` on a throwaway Postgres in Docker and proves the rules:
  the browser's role can add valid rows; it cannot read, change or delete rows, set the time, or add other words or long labels.
- The page's requests were tested against PostgREST (the server behind Supabase's REST address) on a local machine,
  not against a real Supabase project. Step 5 is that test.
- From Supabase's own page on keys (https://supabase.com/docs/guides/api/api-keys): the publishable key is safe in a web
  page's source, goes in the `apikey` header, and runs as the `anon` role; a secret key does not work in a browser.
- Anyone who copies the publishable key can add junk rows. The table limits what a row can hold, not how many arrive:
  one request can add thousands of rows. Read the totals as rough numbers, and look at the table's size now and then.
- A label is a page path or a word (letters, digits, `/ . _ -`), but anyone can choose it: never paste labels into a web page
  or a spreadsheet without escaping them.
