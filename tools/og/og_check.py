#!/usr/bin/env python3
"""Read a page's share tags like a link-preview crawler and check them against the platforms' published limits.
   og_check.py PAGE_URL [PUBLIC_ORIGIN LOCAL_ORIGIN]   (the last two map the live domain to a local server)"""
import sys, subprocess, urllib.request, html.parser
url = sys.argv[1]; pub, loc = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ('', '')
raw = urllib.request.urlopen(url).read()
class P(html.parser.HTMLParser):
    m = {}
    def handle_starttag(self, t, a):
        a = dict(a); k = a.get('property') or a.get('name') or ''
        if t == 'meta' and k.split(':')[0] in ('og', 'twitter'): self.m.setdefault(k, (a.get('content') or '').strip())
p = P(); p.feed(raw.decode('utf-8', 'replace')); m = p.m; fails = []
def need(ok, msg): print(('PASS ' if ok else 'FAIL ') + msg); ok or fails.append(msg)
for k in ('og:title', 'og:type', 'og:url', 'og:description', 'og:image', 'og:image:alt', 'og:image:width', 'og:image:height', 'twitter:card'):
    need(bool(m.get(k)), f'{k} present')
need(0 <= raw.find(b'</head>') < 300_000, '</head> within the first 300 KB of HTML (WhatsApp)')
for k in ('og:url', 'og:image', 'twitter:image'): need(m.get(k, '').startswith('https://'), f'{k} is an absolute https URL: {m.get(k)!r}')
img = m.get('og:image', '')
if img.startswith('https://'):
    data = urllib.request.urlopen(img.replace(pub, loc, 1) if pub else img).read()
    fmt, w, h = subprocess.run(['identify', '-format', '%m %w %h\n', '-'], input=data, capture_output=True).stdout.decode().split()[:3]
    w, h = int(w), int(h); print(f'     image: {fmt} {w}x{h}, {len(data) / 1024:.0f} KB')
    need(fmt in ('JPEG', 'PNG'), 'image is JPEG or PNG')
    need((str(w), str(h)) == (m.get('og:image:width'), m.get('og:image:height')), 'og:image:width/height match the file')
    need(w >= 1200 and h >= 627, 'at least 1200x627 (LinkedIn minimum)')
    need(1.85 <= w / h <= 1.95, 'close to 1.91:1 (Facebook, LinkedIn)')
    need(len(data) < 600_000, 'under 600,000 bytes (WhatsApp)')
sys.exit(1 if fails else 0)
