# Measures the size-adjust each local serif needs to set the hero's pitch as wide as Roboto Serif at 16 px, and checks css/style.css:
#   python3 tools/fallback_fit.py http://127.0.0.1:PORT
# Needs a served copy of the site, Playwright (pip install playwright; playwright install chromium) and the local fonts (Liberation Serif stands in for
# Times New Roman: same widths). Roboto Serif narrows as it grows (optical size), so one value fits body text, not every size.
import sys, re
from playwright.sync_api import sync_playwright
ASC, DESC = 92.70, 24.40  # Roboto Serif's ascent and descent, % of the em
JS = """async f => { await document.fonts.load('16px "Roboto Serif"'); const s = document.createElement('span'); s.textContent = document.querySelector('.pitch').textContent;
  s.style.cssText = 'position: absolute; white-space: nowrap; font: 400 16px "Roboto Serif"'; document.body.append(s); const w = s.offsetWidth; s.style.fontFamily = `"${f}"`; return w / s.offsetWidth * 100; }"""
css = open(__file__.rsplit('/tools/', 1)[0] + '/css/style.css').read()
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(); pg.goto(sys.argv[1].rstrip('/') + '/')
    bad = 0
    for local, face in [('Liberation Serif', 'Roboto Serif Fallback'), ('Noto Serif', 'Roboto Serif Noto')]:
        need = pg.evaluate(JS, local)
        have = float(re.search(rf'"{face}";[^}}]*size-adjust: ([\d.]+)%', css)[1])
        print(f'{local}: size-adjust {need:.2f}% ascent-override {ASC / need * 100:.2f}% descent-override {DESC / need * 100:.2f}% (css has {have}%)')
        bad += abs(need - have) >= 1.5
    b.close()
assert not bad, 'a fallback is off by 1.5% or more: paste the values above into css/style.css'
