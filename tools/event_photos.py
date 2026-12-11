"""Phone copies of the event photos:  python3 tools/event_photos.py   (from the project folder; needs ImageMagick)

A print is clamp(210px, 54vw, 400px) tall (css: .print img), which is about 630 device pixels on a phone. So every event
photo 800 px or taller gets a 693 px tall "-phone" copy, and its <img> in index.html gets srcset + sizes: phones and
ordinary laptops fetch the copy, sharp large screens keep the original. Run it again after adding a photo."""
import re, math, os, subprocess

TALL = 693

def sizes(w, h):
    """The print's width at each screen width: its height (210 px, then 54vw, then 400 px) times w/h."""
    r = w / h
    return f'(max-width: 389px) {math.ceil(210 * r)}px, (max-width: 740px) {math.ceil(54 * r)}vw, {math.ceil(400 * r)}px'

assert sizes(900, 1200) == '(max-width: 389px) 158px, (max-width: 740px) 41vw, 300px'

def img(m):
    src, w, h = m[1], int(m[2]), int(m[3])
    if h < 800: return m[0]  # already about phone-sized: a copy would save almost nothing
    small = src.replace('.webp', '-phone.webp')
    if not os.path.exists(small): subprocess.run(['magick', src, '-resize', f'x{TALL}', '-quality', '78', small], check=True)
    return f'<img src="{src}" srcset="{small} {round(w * TALL / h)}w, {src} {w}w" sizes="{sizes(w, h)}" width="{w}" height="{h}"'

html = open('index.html').read()
out = re.sub(r'<img src="(assets/img/events/[^"]+\.webp)"(?: srcset="[^"]*" sizes="[^"]*")? width="(\d+)" height="(\d+)"', img, html)
if out != html: open('index.html', 'w').write(out)
print('changed index.html' if out != html else 'index.html already up to date')
