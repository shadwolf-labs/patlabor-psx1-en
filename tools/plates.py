"""Speaker name plates (【遊馬】 etc.) in English.

Plates image: DATA.DAT type-2 entry 505, raw 4-bit 256x106 at VRAM (896,256); rows 96-105 = the NEXT icon (kept).
Palettes: type-2 entry 506, raw 64x7 halfwords at VRAM (896,505); every plate has its own palette.
Table in SLPS_022.39 at 0x8005BEE8 (file 0x4C6E8): 21 x {u16 u, v, box w (x8), h 16, tpage 30, clut, drawn w, 0},
index = speaker number.

We redraw every plate: the bracket ends of the Ohta plate (palette 32569), English capitals (6x12 font) in
between, packed into the same image; all plate palettes become a copy of Ohta's; the table gets the new boxes.

  python -X utf8 tools/plates.py preview OUT.png
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import datadat
import font6

TABLE = 0x4C6E8
NAMES = ['HIGAYAMA', 'MATSUI', 'SHANGHAI-TEI OWNER', 'TRUCK DRIVER', 'GOTO', 'KUMAGAMI', 'US PILOT',
         'PS DETECTIVE', 'ASUMA', 'KRISHNA', 'CULPRIT', 'ALERT', 'OHTA', "MIDORI'S UNCLE", 'MIDORI', 'SHIGE',
         'NOA', 'HERCULES MASK', 'US COMMANDER', 'POLICE OFFICER', 'NEWSCASTER']
REF = (96, 48, 40)          # Ohta's plate: x, y, drawn width
REF_CLUT = 32569
BODY, BODY2, SHADOW = 2, 3, 0xC


def px(img, x, y):
    return img[y * 128 + x // 2] >> (4 * (x & 1)) & 15


def setpx(img, x, y, c):
    k = y * 128 + x // 2
    sh = 4 * (x & 1)
    img[k] = img[k] & ~(15 << sh) & 0xFF | c << sh


def plate(name, img):
    """-> list of 16 rows of indices."""
    rx, ry, rw = REF
    ref = [[px(img, rx + x, ry + y) for x in range(rw)] for y in range(16)]
    tw = 6 * len(name) - 1
    w = tw + 12
    rows = []
    for y in range(16):
        fill = ref[y][20]          # interior colour of that row (a / b / e / 0)
        rows.append(ref[y][:5] + [fill] * (w - 10) + ref[y][-5:])
    x0 = 6
    for k, ch in enumerate(name):
        g = font6.glyph(ch)
        for gy in range(12):
            for gx in range(6):
                if g[gy] >> (5 - gx) & 1:
                    y, x = gy, x0 + 6 * k + gx
                    if 1 <= y <= 10:
                        rows[y][x] = BODY if y <= 5 else BODY2
                        if y + 1 <= 11 and rows[y + 1][x + 1] not in (BODY, BODY2):
                            rows[y + 1][x + 1] = SHADOW
    # a shadow pixel may have been drawn before a letter pixel to its lower right: letters win
    return rows, w


def build():
    arc = datadat.Archive()
    img = bytearray(arc.get(2, 505))
    pal = bytearray(arc.get(2, 506))
    exe = bytearray(open(os.path.join(paths.DISCDIR, 'SLPS_022.39'), 'rb').read())
    plates = [plate(n, img) for n in NAMES]
    # pack: first fit, widest first. Kept as they are: the bar strip and end pieces the game draws next to
    # the plate (x 168-255 of row 32, x 240-255 of rows 48/64, x 248-255 of row 80) and the NEXT icon (y 96+).
    cap = [256, 256, 168, 240, 240, 248]
    order = sorted(range(len(plates)), key=lambda i: -plates[i][1])
    free = [0] * 6
    pos = {}
    for i in order:
        w = plates[i][1]
        for r in range(6):
            if free[r] + w <= cap[r]:
                pos[i] = (free[r], 16 * r)
                free[r] += w
                break
        else:
            raise SystemExit('plates do not fit: ' + NAMES[i])
    for r in range(6):
        for y in range(16 * r, 16 * r + 16):
            for x in range(cap[r]):
                setpx(img, x, y, 0)
    for i, (rows, w) in enumerate(plates):
        x0, y0 = pos[i]
        for y in range(16):
            for x in range(w):
                setpx(img, x0 + x, y0 + y, rows[y][x])
    # keep every palette (the bar strip drawn after a plate uses the plate's palette): draw each plate with the
    # nearest colours of its own palette
    def coff(c):
        return (((c >> 6) - 505) * 64 + (c & 63) * 16 - 896) * 2

    def colours(c):
        out = []
        for k in range(16):
            v = struct.unpack_from('<H', pal, coff(c) + 2 * k)[0]
            out.append((v & 31, v >> 5 & 31, v >> 10 & 31, v))
        return out
    ref = colours(REF_CLUT)
    for i in range(len(NAMES)):
        rec = TABLE + 16 * i
        c = struct.unpack_from('<H', exe, rec + 10)[0]
        mine = colours(c)
        remap = {}
        for k in range(16):
            if k == 0 or ref[k][3] == 0:
                remap[k] = k if mine[k][3] == ref[k][3] else min(
                    (j for j in range(16) if mine[j][3] == ref[k][3]), default=k)
                continue
            remap[k] = min(range(1, 16), key=lambda j: sum((mine[j][n] - ref[k][n]) ** 2 for n in range(3))
                           + (1000 if mine[j][3] == 0 else 0))
        rows, w = plates[i]
        x0, y0 = pos[i]
        for y in range(16):
            for x in range(w):
                setpx(img, x0 + x, y0 + y, remap[rows[y][x]])
        struct.pack_into('<HHH', exe, rec, x0, y0, w)
        struct.pack_into('<H', exe, rec + 12, w)
    return {(2, 505): bytes(img), (2, 506): bytes(pal)}, exe


def preview(out):
    from PIL import Image
    ents, exe = build()
    img = ents[(2, 505)]
    grey = {0: 0, 1: 120, 2: 176, 3: 152, 0xa: 64, 0xb: 32, 0xc: 16, 0xe: 0}
    im = Image.new('L', (256, 106))
    for y in range(106):
        for x in range(256):
            im.putpixel((x, y), grey.get(px(img, x, y), 100))
    im.resize((1024, 424), Image.NEAREST).save(out)


if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        preview(sys.argv[2])
