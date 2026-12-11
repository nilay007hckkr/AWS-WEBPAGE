#!/usr/bin/env python
"""Draw the share images (1200x630 JPEG) into assets/share/ from card.html with Chromium: python tools/og/render.py
   Needs Playwright (pip install playwright; playwright install chromium) and ImageMagick. A changed image needs a new file name
   (home-2.jpg) and new og:image / twitter:image URLs, because Facebook and WhatsApp cache the picture by URL."""
import pathlib, subprocess
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE.parents[1] / 'assets/share'
# every word here is already on the page the card stands for
CARDS = {'home': dict(sky='sky-day', tag='AWS Student Builder Group · GEHU Bhimtal', h1='Build above <em>the clouds.</em>', sub='Cloud · AI · DevOps · Full stack · Certs'),
         'article-1': dict(sky='sky-dusk', tag='Article · Cloud fundamentals', h1='What Actually Runs the Internet?', sub="A student's guide to cloud computing &amp; AWS")}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
    for name, c in CARDS.items():
        pg.goto((HERE / 'card.html').as_uri())
        ok = pg.evaluate('''async c => { document.querySelector('.sky').src = `../../assets/sky/${c.sky}.webp`;
            for (const k of ['tag', 'h1', 'sub']) document.getElementById(k).innerHTML = c[k];
            await Promise.all(['400 88px "Roboto Serif"', '640 88px "Roboto Serif"', '500 21px "Roboto Mono"'].map(f => document.fonts.load(f)));
            await Promise.all([...document.images].map(i => i.decode()));
            return document.fonts.check('640 88px "Roboto Serif"') && document.fonts.check('500 21px "Roboto Mono"'); }''', c)
        assert ok, 'web fonts did not load'
        png = pg.screenshot()
        subprocess.run(['magick', 'png:-', '-strip', '-quality', '82', '-sampling-factor', '4:2:0', str(OUT / f'{name}.jpg')], input=png, check=True)
        assert (OUT / f'{name}.jpg').stat().st_size < 600_000, 'over WhatsApp\'s 600 KB limit'
    b.close()
