"""Glyph sheets of the dialogue font (DATA.DAT entries 316, 366-394): u32 4, 4 x RECT {x,y,w,h} (VRAM place,
w in 16-bit units), then a 4-bit TIM. Character lists (entries 315, 343-365): u32 advance, u32 count, u16 codes.
  python tools/glyphsheet.py ID OUT.png    render entry ID's sheet (grey view, 3x)"""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datadat

def sheet(b):
    t = 0x24
    assert struct.unpack_from('<I', b, t)[0] == 0x10
    clen = struct.unpack_from('<I', b, t + 8)[0]
    p = t + 8 + clen
    ilen, x, y, w, h = struct.unpack_from('<IHHHH', b, p)
    return x, y, w * 4, h, b[p + 12:p + 12 + w * 2 * h], b[t + 8 + 12:t + 8 + clen]

if __name__ == '__main__':
    from PIL import Image
    x, y, w, h, px, clut = sheet(datadat.Archive().get(1, int(sys.argv[1])))
    im = Image.new('L', (w, h))
    for yy in range(h):
        for xx in range(w):
            v = px[yy * w // 2 + xx // 2]
            im.putpixel((xx, yy), ((v >> (4 * (xx & 1))) & 15) * 17)
    im.resize((w * 3, h * 3), Image.NEAREST).save(sys.argv[2])
    print(x, y, w, h)
