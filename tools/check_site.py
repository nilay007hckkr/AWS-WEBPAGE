#!/usr/bin/env python3
"""Checks the website before it goes live:  python3 tools/check_site.py   (from the project folder; needs only Python 3)

GitHub runs it on every pull request and every push to main (.github/workflows/check.yml). A red X there means the change
would break something; each line of the output says which file, often which line, and what to do (instructions.md, section 9).
Exit code 0 = all good. Lines starting with "note:" are reminders and do not fail the check.

It checks: tags are closed in order and not swallowed by a missing quote; every file a page or stylesheet points to exists;
photos are prepared (WebP, right size, no camera/GPS data, lower-case names) and every one is used; template placeholders are
filled in; the team count matches the cards; each photo strip has at least 3 photos; the Next launch card is complete and its
calendar file matches when dates are filled in; nothing loads from or sends visitors to other websites; vercel.json keeps its
strict security headers and nothing else; no passwords, keys, tokens, private files or server code are in the repository."""
import sys, re, json, hashlib, pathlib, subprocess, urllib.parse, datetime as dt
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools')); import ics   # the calendar-file rules (tools/ics.py)
SITE = 'https://www.awsclubgehu.in'
NOT_SITE = ('tools/', '.github/', '.git/')            # not part of the website (see .vercelignore)
PHOTO_DIRS = ('assets/img/team/', 'assets/img/events/')
PHOTO_NAME = re.compile(r'[a-z0-9]+(-[a-z0-9]+)*\.webp')
IMG_MAX = 300_000                                     # bytes; the biggest picture today is 267 KB
BIG_OK = {'assets/docs/Handbook.pdf', 'assets/audio/theme.mp3'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
BANNED = {'iframe', 'form', 'object', 'embed', 'base', 'frame', 'frameset'}
PLACEHOLDER = re.compile(r'>(FULL NAME|ROLE)<|· (WINNER|RUNNER-UP|THIRD)<|"(LINKEDIN-URL|DESCRIPTION|WIDTH|HEIGHT)"|PHOTO-FILE|FILE-\d|EVENT NAME|SHORT DETAIL|DD Mon YYYY|Two words\.')
ISO = r'\d{4}-\d\d-\d\dT([01]\d|2[0-3]):[0-5]\d\+05:30'
VERCEL_JSON = '4ddf0ba509dbcd7111effd2b17f15a1b0aedeed61a73ec53e7ece6f389f28501'   # fingerprint of the reviewed vercel.json (see the end)
VERCELIGNORE = ('/tools', '/.git*', '/README.md', '/instructions.md')   # never published: the check skips tools/
errors, notes = [], []
def err(where, msg): errors.append(f'{where}: {msg}')

def listed():
    """Every file git would commit (tracked + new, not ignored), or every file when there is no git."""
    try:
        top = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        if pathlib.Path(top).resolve() == ROOT:
            git = lambda *a: subprocess.run(['git', 'ls-files', '-z', *a], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8', 'surrogateescape').split('\0')[:-1]
            new = git('--others', '--exclude-standard')
            if new: notes.append(f'{len(new)} new file(s) not added to git yet ({", ".join(new[:3])}{", ..." if len(new) > 3 else ""}): GitHub only checks what you add (git add -A)')
            return git('--cached') + new
    except (OSError, subprocess.CalledProcessError): pass
    notes.append('no git here: checking every file in the folder')
    return [p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.parts]
FILES = sorted({f for f in listed() if (ROOT / f).is_file()})   # a file deleted but not yet committed is gone

# ---------- picture files: size in pixels, hidden metadata ----------
def le(b, i, n): return int.from_bytes(b[i:i + n], 'little')
def image_info(b):
    """(width, height, [metadata found]) of a WebP, PNG or JPEG; (None, None, [...]) when unknown."""
    meta = []
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        w = h = None; i = 12
        while i + 8 <= len(b):
            cid, n = b[i:i + 4], le(b, i + 4, 4)
            if cid == b'VP8X': w, h = le(b, i + 12, 3) + 1, le(b, i + 15, 3) + 1
            elif cid == b'VP8 ' and w is None: w, h = le(b, i + 14, 2) & 0x3fff, le(b, i + 16, 2) & 0x3fff
            elif cid == b'VP8L' and w is None: v = le(b, i + 9, 4); w, h = (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
            elif cid in (b'EXIF', b'XMP '): meta.append(cid.decode().strip())
            i += 8 + n + (n & 1)
        return w, h, meta
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        i = 8
        while i + 8 <= len(b):
            n, cid = int.from_bytes(b[i:i + 4], 'big'), b[i + 4:i + 8]
            if cid in (b'eXIf', b'tEXt', b'zTXt', b'iTXt'): meta.append(cid.decode())
            i += 12 + n
        return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big'), meta
    if b[:2] == b'\xff\xd8':
        i, w, h = 2, None, None
        while i + 4 <= len(b) and b[i] == 0xff:
            m, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], 'big')
            if m == 0xe1 and (b[i + 4:i + 8] == b'Exif' or b'ns.adobe.com/xap' in b[i + 4:i + 40]): meta.append('EXIF/XMP')
            if 0xc0 <= m <= 0xcf and m not in (0xc4, 0xc8, 0xcc): h, w = int.from_bytes(b[i + 5:i + 7], 'big'), int.from_bytes(b[i + 7:i + 9], 'big'); break
            if m == 0xda: break
            i += 2 + n
        return w, h, meta
    return None, None, (['EXIF/XMP'] if b'Exif\0\0' in b or b'<x:xmpmeta' in b else [])
# a 2x3 lossless WebP with an EXIF chunk, and a 2x3 PNG: the readers must see both
_webp = b'RIFF\0\0\0\0WEBP' + b'VP8L\x05\0\0\0\x2f' + ((1) | (2 << 14)).to_bytes(4, 'little') + b'\0' + b'EXIF\x02\0\0\0ab'
assert image_info(_webp) == (2, 3, ['EXIF']), image_info(_webp)
assert image_info(b'\x89PNG\r\n\x1a\n\0\0\0\x0dIHDR' + (2).to_bytes(4, 'big') + (3).to_bytes(4, 'big') + b'\0' * 9)[:2] == (2, 3)

INFO, NOT_READY = {}, set()
for f in FILES:
    if f.startswith(NOT_SITE): continue
    p, low, name = ROOT / f, f.lower(), f.rsplit('/', 1)[-1]
    size, is_pic = p.stat().st_size, low.endswith(('.webp', '.png', '.jpg', '.jpeg', '.avif', '.gif', '.heic'))
    if is_pic: b = p.read_bytes(); INFO[f] = w, h, meta = image_info(b)
    if f.startswith(('api/', 'node_modules/')) or name in ('package.json', 'middleware.js', 'middleware.ts', 'vercel.ts', '.npmrc', '.yarnrc', '.yarnrc.yml', '.gitmodules'):
        err(f, 'server code, a build step, a package setting or a submodule: this site is plain files only and the check cannot see inside those; remove it')
    if low.endswith(('.htm', '.xhtml', '.shtml')): err(f, 'name pages .html, so the check reads them')
    if f.startswith(PHOTO_DIRS):                       # one line per photo, with everything that is wrong with it
        probs = []
        if not is_pic: probs.append('only photos belong in this folder')
        else:
            if not PHOTO_NAME.fullmatch(name): probs.append('its name must use only a-z, 0-9 and - and end in .webp (like jane-doe.webp)')
            if not (b[:4] == b'RIFF' and b[8:12] == b'WEBP'): probs.append('it is not a WebP file' + (' (a JPEG or PNG renamed to .webp)' if low.endswith('.webp') else ''))
            if meta: probs.append('it carries camera/GPS data')
            if size > IMG_MAX: probs.append(f'it is {size // 1000} KB (at most {IMG_MAX // 1000} KB)')
            if w and f.startswith('assets/img/team/') and (w, h) != (480, 600): probs.append(f'it is {w} x {h} pixels (team photos: exactly 480 x 600)')
            if w and f.startswith('assets/img/events/') and max(w, h) > 1200: probs.append(f'it is {w} x {h} pixels (the longer side must be 1200 or less)')
        if probs:
            NOT_READY.add(f)
            err(f, 'this photo is not ready: ' + '; '.join(probs) + '. Prepare it as in instructions.md section 3 and upload it (with the same name it replaces this file; with a new name, delete this one)'
                + ('. It was uploaded with its GPS location: tell a maintainer (instructions.md section 1)' if is_pic and meta else ''))
        continue
    if size > 1_000_000 and f not in BIG_OK: err(f, f'{size // 1000} KB is too big for a website file; make it smaller')
    if is_pic and meta: err(f, f'carries hidden data ({", ".join(meta)}); export it again without metadata (ImageMagick: add -strip)')
    if is_pic and size > IMG_MAX: err(f, f'{size // 1000} KB; pictures must be at most {IMG_MAX // 1000} KB')

# ---------- pages ----------
class Page(HTMLParser):
    def __init__(self, f):
        super().__init__(convert_charrefs=True)
        self.f, self.stack, self.ids, self.refs, self.imgs, self.faces, self.rails, self.curly = f, [], {}, [], [], 0, {}, set()
    def where(self): return f'{self.f} line {self.getpos()[0]}'
    def handle_startendtag(self, tag, attrs):
        if tag not in VOID and not any(t in ('svg', 'math') for t, _, _ in self.stack):
            err(self.where(), f'<{tag}/> does not close itself in HTML; write <{tag}></{tag}>')
        self.handle_starttag(tag, attrs); self.handle_endtag(tag)
    def handle_starttag(self, tag, attrs):
        raw, line = self.get_starttag_text() or '', self.getpos()[0]
        if re.search(r'=\s*[“”‘’]', raw):
            if line not in self.curly: self.curly.add(line); err(self.where(), 'curly quotes “ ” in this line (copied through WhatsApp, Word or Docs?): retype every quote in it as a plain "')
            attrs = [(k, v.strip('“”‘’') if v else v) for k, v in attrs]   # read it as meant, so this is the only message
        a = dict(attrs); cls = (a.get('class') or '').split()
        if '<' in raw[1:]: err(self.where(), f'<{tag}> swallows the next tag: a closing quote " is missing in it (or write < as &lt;)')
        if tag in BANNED or (tag == 'meta' and (a.get('http-equiv') or '').lower() == 'refresh'):
            err(self.where(), f'<{tag}{" http-equiv=refresh" if tag == "meta" else ""}> is not allowed on this site (it can send visitors elsewhere or load other sites); remove it')
        if tag == 'article' and any(t in ('article', 'figure') for t, _, _ in self.stack):
            err(self.where(), 'an <article> block starts inside another one; paste a new event right under the "Past events" comment, never between the lines of another event (instructions.md section 6)')
        if tag not in VOID: self.stack.append((tag, line, 'rail' in cls))
        if 'rail' in cls: self.rails[line] = 0
        if tag == 'figure' and 'print' in cls:
            rail = next((l for t, l, r in reversed(self.stack[:-1]) if r), None)
            if rail is not None: self.rails[rail] += 1
        if a.get('id'):
            if a['id'] in self.ids: err(self.where(), f'id="{a["id"]}" is used twice (also line {self.ids[a["id"]]}); ids must be unique')
            self.ids[a['id']] = line
        for k, v in a.items():
            if k.startswith('on'): err(self.where(), f'{k}="..." on <{tag}>: inline code is blocked by the security policy; put it in a .js file')
            if v and v.strip().lower().startswith('javascript:'): err(self.where(), f'{k}="javascript:..." is not allowed')
        if tag == 'style': err(self.where(), '<style> is blocked by the security policy; put the rules in a .css file under css/')
        if tag == 'script' and 'src' not in a and a.get('type') != 'application/ld+json':
            err(self.where(), '<script> with code inside is blocked by the security policy; put the code in a .js file under js/')
        if 'face' in cls: self.faces += 1
        if tag == 'a' and a.get('target') == '_blank' and not {'noopener', 'noreferrer'} & set((a.get('rel') or '').split()):
            err(self.where(), 'a link with target="_blank" needs rel="noopener noreferrer"')
        loads = {'script': ['src'], 'img': ['src', 'data-src', 'srcset'], 'source': ['src', 'srcset'], 'audio': ['src'], 'video': ['src', 'poster'],
                 'link': ['href'] if a.get('rel') not in ('canonical', 'alternate', 'me', 'author', 'license') else []}
        for k in loads.get(tag, []):
            for u in ([s.strip().split()[0] for s in a[k].split(',') if s.strip()] if k == 'srcset' and a.get(k) else [a.get(k)]):
                if not u: continue
                if re.match(r'(https?:)?//', u, re.I): err(self.where(), f'<{tag} {k}="{u}"> loads a file from another website, which the security policy blocks; download it into assets/ instead')
                else: self.refs.append((u, self.where()))
        if tag == 'a' and a.get('href'): self.refs.append((a['href'], self.where()))
        if tag == 'meta' and (a.get('content') or '').startswith(SITE + '/'): self.refs.append((a['content'][len(SITE):], self.where()))
        if tag == 'img':
            src = a.get('src') or a.get('data-src') or (a.get('srcset') or '').split(',')[0].split(' ')[0]
            for k in ('alt', 'width', 'height'):
                if k not in a: err(self.where(), f'<img src="{src}"> needs {k}="..."' + (' (alt="" for a picture that only decorates)' if k == 'alt' else ''))
            self.imgs.append((a.get('src') or a.get('data-src'), a.get('width'), a.get('height'), self.where()))
    def handle_endtag(self, tag):
        if tag in VOID: return
        if self.stack and self.stack[-1][0] == tag: self.stack.pop(); return
        if any(t == tag for t, _, _ in self.stack):
            while self.stack[-1][0] != tag:
                t, line, _ = self.stack.pop(); err(f'{self.f} line {line}', f'<{t}> is never closed (found </{tag}> at line {self.getpos()[0]} first)')
            self.stack.pop()
        else: err(self.where(), f'</{tag}> closes a tag that is not open')

def resolve(page, u):
    u = urllib.parse.unquote(re.split(r'[?#]', u)[0])
    if not u or re.match(r'^[a-z][a-z0-9+.-]*:', u, re.I) or u.startswith('//'): return None   # #anchor, https:, mailto:, tel:
    p = ((ROOT / u.lstrip('/')) if u.startswith('/') else (ROOT / page).parent / u).resolve()
    if p != ROOT and ROOT not in p.parents: return ROOT / '__outside_the_site__'
    return p / 'index.html' if p.is_dir() else p
SITE_FILES = {(ROOT / f).resolve() for f in FILES}
def missing(u, p, where):
    if re.match(r'(www\.)?[a-z0-9-]+(\.[a-z0-9-]+)+/', u, re.I):
        return err(where, f'"{u}" looks like a web address: write it in full, starting with https://')
    if PLACEHOLDER.search(u): return   # reported as a placeholder below
    twin = next((q for q in SITE_FILES if q.parent == p.parent and q.name.lower() == p.name.lower()), None)
    if twin: return err(where, f'"{u}" does not exist, but "{twin.name}" does (capitals differ): rename the file to lower case (delete it and upload it again), do not change the line')
    err(where, f'"{u}" points to a file that does not exist (check the spelling and the folder, or upload the file to your branch)')

used, card_dates, nxt, broken = set(), ('', ''), None, set()
pages = [f for f in FILES if f.endswith('.html') and not f.startswith(NOT_SITE)]
for f in pages:
    src = (ROOT / f).read_text(encoding='utf-8')
    if src.count('<!--') != src.count('-->'): err(f, 'a comment "<!--" is never closed with "-->" (or a "-->" has no "<!--"); everything after it disappears from the page')
    n0 = len(errors); pg = Page(f); pg.feed(src); pg.close()
    for t, line, _ in pg.stack: err(f'{f} line {line}', f'<{t}> is never closed')
    if src.count('<!--') != src.count('-->') or any('never closed' in e or 'does not close itself' in e for e in errors[n0:]): broken.add(f)
    if f == 'index.html':
        nxt = re.search(r'<article class="next[^"]*" id="next"[^>]*\bdata-start="([^"]*)"[^>]*\bdata-end="([^"]*)"', src)
        card_dates = nxt.groups() if nxt else ('', '')
    for u, where in pg.refs:
        if u == '/events/event-name.ics':                  # the template's example link
            if card_dates != ('', ''): err(where, 'change href="/events/event-name.ics" to your calendar file, like /events/aws-community-day.ics, or delete the Add to calendar button (instructions.md section 7, step 4)')
            continue
        p = resolve(f, u)
        if p is None: continue
        if p.resolve() not in SITE_FILES: missing(u, p, where)
        else: used.add(p.resolve())
    for src_, w, h, where in pg.imgs:
        p = src_ and resolve(f, src_)
        if not p or p.resolve() not in SITE_FILES: continue
        rel = p.resolve().relative_to(ROOT).as_posix(); fw, fh = INFO.get(rel, (None, None, []))[:2]
        if not (fw and fh and w and h) or rel.startswith('assets/img/team/') or rel in NOT_READY: continue   # SVG, unknown size; team and unready photos have their own message
        if not (w.isdigit() and h.isdigit() and int(h)): err(where, f'width and height must be plain numbers: width="{fw}" height="{fh}"'); continue
        same = (int(w), int(h)) == (fw, fh) if rel.startswith('assets/img/events/') else abs(int(w) / int(h) - fw / fh) < .01 * fw / fh   # a blur may be shown larger
        if not same: err(where, f'{rel} is {fw} x {fh} pixels, so write width="{fw}" height="{fh}" (it says {w} x {h})')
    for line, n in pg.rails.items():
        if n < 3: err(f'{f} line {line}', f'this photo strip has {n} photo(s); it needs at least 3, or the same photo repeats side by side (instructions.md section 6)')
    if f == 'index.html':
        for i, text in enumerate(src.split('\n'), 1):
            m = PLACEHOLDER.search(text)
            if m: err(f'{f} line {i}', f'still has the template text "{m.group(0)}"; replace it with the real text (instructions.md sections 4 to 6)')
        m = re.search(r'(\d+) people keep this running', src)
        if m and int(m.group(1)) != pg.faces and f not in broken: err(f, f'the team line says "{m.group(1)} people keep this running" but there are {pg.faces} team cards; change the number')
        blocks = re.search(r'<div class="next-on"( hidden)?>(.*?)</div>\s*<div class="next-off"( hidden)?>', src, re.S)
        if not nxt or not blocks: err(f, 'the Next launch card (id="next") has lost data-start / data-end or its blocks <div class="next-on"> / <div class="next-off">; undo your change to it')
        elif card_dates == ('', ''):
            if not blocks.group(1) or blocks.group(3): err(f, 'no Next launch dates are filled in, so write <div class="next-on" hidden> and <div class="next-off"> (instructions.md section 7)')
        else:
            start, end = card_dates
            try:
                s, e = dt.datetime.fromisoformat(start), dt.datetime.fromisoformat(end)
                ok = bool(re.fullmatch(ISO, start) and re.fullmatch(ISO, end)) and s < e
            except ValueError: ok = False
            if not ok:
                err(f, f'the Next launch dates must be real dates written like 2027-01-18T14:00+05:30 (year-month-day, T, 24-hour time, +05:30), end after start; they are "{start}" and "{end}"')
            elif e < dt.datetime.now(dt.timezone.utc):
                notes.append(f'the Next launch event ended {end}, so the site shows "being planned" again; tidy up when you can (instructions.md section 7, "After the event")')
            else:
                on = blocks.group(2)
                if blocks.group(1) or not blocks.group(3): err(f, 'the Next launch card is on (its dates are filled in): write <div class="next-on"> without hidden and <div class="next-off" hidden> (instructions.md section 7, step 3)')
                for ph in ('Event name', 'Day, date · time · place'):
                    if ph in on: err(f, f'the Next launch card still says "{ph}"; write the real name and date line (instructions.md section 7, step 1)')
                if 'data-countdown' not in on: err(f, 'the Next launch card has lost <span data-countdown></span>; put it back at the end of the date line (instructions.md section 7, step 1)')
                cal = re.search(r'href="/(events/[^"]+\.ics)"', on)
                try: text = cal and (ROOT / cal.group(1)).read_bytes().decode('utf-8').replace('\r\n ', '')
                except (OSError, UnicodeDecodeError): text = None   # reported with the file below
                if text:
                    got = dict(re.findall(r'^DT(START|END):(\S+)', text, re.M))
                    if got != {'START': ics.utc(start), 'END': ics.utc(end)}:
                        err(cal.group(1), f'this calendar file does not match the card ({start} to {end}); make the file again (instructions.md section 7, step 4)')

for f in FILES:                                        # stylesheets: url(...) must exist
    if f.endswith('.css') and not f.startswith(NOT_SITE):
        for i, line in enumerate((ROOT / f).read_text(encoding='utf-8').split('\n'), 1):
            for u in re.findall(r'url\(\s*[\'"]?([^\'")]+)', line):
                if re.match(r'(https?:)?//', u, re.I): err(f'{f} line {i}', f'url({u}) loads from another website, which the security policy blocks')
                elif (p := resolve(f, u)):
                    if p.resolve() in SITE_FILES: used.add(p.resolve())
                    else: err(f'{f} line {i}', f'url({u}) points to a file that does not exist')
for f in FILES:                                        # photos nobody shows: delete them (unless a page could not be read: fix that first)
    if f.startswith(PHOTO_DIRS) and (ROOT / f).resolve() not in used and not broken:
        err(f, 'no page shows this photo; delete it (open it on GitHub, "..." menu, Delete file), or add the line that shows it')
for f in FILES:                                        # calendar files
    if f.lower().endswith('.ics') and not f.startswith(NOT_SITE):
        try: ics.check((ROOT / f).read_bytes().decode('utf-8'))
        except UnicodeDecodeError: err(f, 'not UTF-8 text (made with PowerShell\'s ">"?); make it again in Command Prompt or Git Bash (instructions.md section 7)')
        except AssertionError as e: err(f, f'not a valid calendar file ({e}); make it again with tools/ics.py and upload it unchanged, never pasted into GitHub\'s editor')

# ---------- security headers (vercel.json) and what is never published (.vercelignore) ----------
try:
    got = hashlib.sha256(json.dumps(json.loads((ROOT / 'vercel.json').read_text()), sort_keys=True).encode()).hexdigest()
    if got != VERCEL_JSON:   # any change to the security headers needs a maintainer: they review it, then paste the new fingerprint above
        err('vercel.json', f'changed: it holds the site\'s security headers, so only a maintainer may change it (they set VERCEL_JSON = \'{got}\' in tools/check_site.py after reviewing)')
except (OSError, ValueError) as e:
    err('vercel.json', f'cannot be read ({e}); undo your change to it')
kept = (ROOT / '.vercelignore').read_text().split() if (ROOT / '.vercelignore').is_file() else []
for line in VERCELIGNORE:
    if line not in kept: err('.vercelignore', f'must keep the line {line}: the check skips that, so it must never be published')

# ---------- secrets and private files ----------
SECRET = re.compile(r'AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|PuTTY-User-Key-File-\d:|gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}'
                    r'|xox[abprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|sb_secret_[A-Za-z0-9_-]{10,}|sk_live_[0-9A-Za-z]{20,}'
                    r'|eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}'
                    r'|(?i:aws_secret_access_key\s*[:=]\s*[A-Za-z0-9/+]{40})'
                    r'|(?i:(?:password|passwd|secret|token)\s*[:=]\s*["\'][^"\'\s<>]{8,}["\'])')
assert SECRET.search('AKIA' + 'ABCDEFGHIJKLMNOP') and SECRET.search('pass' 'word = "hunter2hunter2"') and not SECRET.search('sb_publishable_xyz <publishable key>')
for f in FILES:
    name = f.rsplit('/', 1)[-1].lower()
    if name.startswith('.env') or name.endswith(('.pem', '.key', '.p12', '.pfx', '.ppk')) or name.startswith('id_rsa') or name == 'credentials' or f.startswith('.vercel/'):
        err(f, 'private file: it must never be in the repository; delete it and tell a maintainer')
    if (ROOT / f).stat().st_size > 2_000_000: continue
    try: text = (ROOT / f).read_bytes().decode('utf-8')
    except UnicodeDecodeError: continue                # photos, fonts, PDFs
    for i, line in enumerate(text.split('\n'), 1):
        if SECRET.search(line): err(f'{f} line {i}', 'looks like a password, key or token; never put one in the code. Remove it and tell a maintainer: it must be cancelled where it was made')

for n in notes: print('note: ' + n)
if errors:
    print(f'{len(errors)} problem(s) found:\n'); print('\n'.join('  - ' + e for e in errors)); sys.exit(1)
print(f'All checks passed: {len(pages)} pages, {len(INFO)} pictures, {len(FILES)} files.')
