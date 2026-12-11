"""Losslessly drop metadata chunks from WebP (EXIF, XMP, ICCP) and PNG (text, time, exif).
Image data chunks are copied byte for byte, so pixels cannot change.
usage: python3 tools/strip_meta.py IN OUT"""
import sys, struct, zlib
DROP_WEBP = {b'EXIF', b'XMP ', b'ICCP'}   # ICCP: none here; drop only if it is absent from the source, else colours could shift
DROP_PNG = {b'tEXt', b'zTXt', b'iTXt', b'tIME', b'eXIf'}
def webp(b):
    assert b[:4] == b'RIFF' and b[8:12] == b'WEBP'
    i, out = 12, []
    while i + 8 <= len(b):
        cid, n = b[i:i+4], struct.unpack('<I', b[i+4:i+8])[0]
        chunk = bytearray(b[i:i+8+n+(n & 1)])
        if cid == b'VP8X': chunk[8] &= ~(0x08 | 0x04)          # clear EXIF and XMP flag bits
        if cid not in DROP_WEBP: out.append(bytes(chunk))
        i += 8 + n + (n & 1)
    body = b'WEBP' + b''.join(out)
    return b'RIFF' + struct.pack('<I', len(body)) + body
def png(b):
    assert b[:8] == b'\x89PNG\r\n\x1a\n'
    i, out = 8, [b[:8]]
    while i < len(b):
        n = struct.unpack('>I', b[i:i+4])[0]; cid = b[i+4:i+8]
        if cid not in DROP_PNG: out.append(b[i:i+12+n])
        i += 12 + n
    return b''.join(out)
src = open(sys.argv[1], 'rb').read()
if b'ICCP' in src[:64]: DROP_WEBP.discard(b'ICCP')   # keep colour profile if present
res = webp(src) if src[:4] == b'RIFF' else png(src)
for tag in (b'EXIF', b'XMP ', b'tEXt', b'tIME', b'xpacket', b'Photoshop'):  # self-check
    assert tag not in res, tag
open(sys.argv[2], 'wb').write(res)
print(f'{sys.argv[1].split("/")[-1]}: {len(src)} -> {len(res)} bytes')
