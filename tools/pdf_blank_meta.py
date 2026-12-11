"""Blank the Author and Keywords of a PDF in place: same-length overwrite with spaces, so the
cross-reference offsets stay valid and nothing else (pages, links, tags) changes.
usage: python3 tools/pdf_blank_meta.py IN OUT"""
import sys, re
b = bytearray(open(sys.argv[1], 'rb').read())
def blank(m):  # keep the delimiters, space out the value
    g = m.group(0); i = m.start(1) - m.start(0); j = m.end(1) - m.start(0)
    return g[:i] + b' ' * (j - i) + g[j:]
pats = [rb'/Author\s*\(([^)]*)\)', rb'/Keywords\s*\(([^)]*)\)',
        rb'pdf:Keywords="([^"]*)"', rb'<dc:creator>\s*<rdf:Seq>\s*<rdf:li>([^<]*)</rdf:li>']
n0 = len(b); hits = 0
for p in pats:
    b, k = re.subn(p, blank, bytes(b)); hits += k
assert len(b) == n0 and hits >= 4, (hits, len(b), n0)   # self-check: length unchanged, all four fields hit
open(sys.argv[2], 'wb').write(b); print('fields blanked:', hits)
