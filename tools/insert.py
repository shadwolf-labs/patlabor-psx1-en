"""Put the English adventure script into a test disc.

  python -X utf8 -I tools/insert.py NAME [--only 317,318]   -> test_NAME/Patlabor_NAME.cue

English: script/en/NNN.tsv, rows "ID<TAB>English" (ID as in script/ja, e.g. 317:9). "|" = forced new line;
lines are word-wrapped at 40 letters (20 cells of 12 px, the box width). {c:p} = a control code (kept as written).
A message with no English row stays Japanese.

Per script N (tools/script.py): English letters are written as PAIR codes (two letters per 12x12 glyph cell,
tools/font6.py); the character list (entry N+26) = the original codes + our pair codes, the glyph sheet
(entry N+52) = the original glyphs + ours (4 glyphs per 4-bit cell, one per bit plane).
"""
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import datadat
import script as scr
import font6
import build_disc
import plates
import voicesubs
import moviesubs
import pics

LINE = 38            # letters per line: the game wraps after 19 cells (checked on screen)
CELLS_PER_ROW = 21   # 252-px sheet row / 12
SHEET_X, SHEET_Y = 960, 256
MAX_ROWS = 10        # sheet rows (12 px): must stay above the palette row at y 379


def pair_codes():
    """Codes for our letter pairs: lead $89-$9E, trail $40-$7E/$80-$FC (in the game's accepted range, never a
    control byte, never 0)."""
    for lead in range(0x89, 0x9F):
        for trail in list(range(0x40, 0x7F)) + list(range(0x80, 0xFD)):
            yield lead << 8 | trail


def load_en():
    out = {}
    d = os.path.join(paths.ROOT, 'script', 'en')
    if not os.path.isdir(d):
        return out
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.tsv'):
            continue
        for line in open(os.path.join(d, fn), encoding='utf-8'):
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            mid, _, text = line.partition('\t')
            s, k = mid.split(':')
            out[(int(s), int(k))] = text
    return out


def wrap(text):
    """English -> list of items: ('t', line string) or ('c', code, param). Forced '|' breaks, word wrap at LINE."""
    items = []
    for part in re.split(r'(\{\d+:\d+\})', text):
        m = re.fullmatch(r'\{(\d+):(\d+)\}', part)
        if m:
            items.append(('c', int(m.group(1)), int(m.group(2))))
        elif part:
            items.append(('s', part))
    # word-wrap the text pieces (a tag does not take room)
    out = []
    col = 0
    for it in items:
        if it[0] == 'c':
            out.append(it)
            continue
        for k, para in enumerate(it[1].split('|')):
            if k:
                out.append(('c', 6, 0))
                col = 0
            words = para.split(' ')
            line = ''
            for w in words:
                cand = (line + ' ' + w) if line else w
                if col + len(cand) <= LINE:
                    line = cand
                else:
                    if line:
                        out.append(('t', line))
                    out.append(('c', 6, 0))
                    col = 0
                    line = w
            if line:
                out.append(('t', line))
                col += len(line)
    return out


def encode(text, codes):
    """English -> message bytes. codes: dict pair -> code (filled as needed)."""
    b = bytearray()
    pending = ''
    for it in wrap(text):
        if it[0] == 'c':
            b += bytes((it[1], it[2]))
            continue
        s = it[1]
        if len(s) % 2:
            s += ' '
        for k in range(0, len(s), 2):
            p = s[k:k + 2]
            if p not in codes:
                codes[p] = None
            b += b'\0\0'
            b[-2:] = p.encode('latin-1')   # placeholder, replaced in finish()
    return b


def charlist(codes):
    return struct.pack('<II', 12, len(codes)) + b''.join(struct.pack('<H', c) for c in codes)


def sheet_entry(orig, glyphs):
    """glyphs: list of 12 rows of 12-bit masks (glyph i = cell i // 4, bit i % 4). Keeps orig's palettes."""
    n_cells = (len(glyphs) + 3) // 4
    rows = max(1, (n_cells + CELLS_PER_ROW - 1) // CELLS_PER_ROW)
    if rows > MAX_ROWS:
        raise SystemExit(f"glyph sheet too big: {len(glyphs)} glyphs")
    w, h = CELLS_PER_ROW * 12, rows * 12
    px = bytearray(w * h // 2)
    for i, g in enumerate(glyphs):
        c, bit = i // 4, i % 4
        cx, cy = (c % CELLS_PER_ROW) * 12, (c // CELLS_PER_ROW) * 12
        for y in range(12):
            for x in range(12):
                if g[y] >> (11 - x) & 1:
                    X, Y = cx + x, cy + y
                    px[(Y * w + X) // 2] |= (1 << bit) << (4 * (X & 1))
    t = 0x24
    clen = struct.unpack_from('<I', orig, t + 8)[0]
    clut = orig[t + 8:t + 8 + clen]
    rect = struct.pack('<4H', SHEET_X, SHEET_Y, w // 4, h)
    head = struct.pack('<I', 4) + rect * 4
    img = struct.pack('<I', 12 + len(px)) + rect + bytes(px)
    return head + struct.pack('<II', 0x10, 8) + clut + img


def old_glyphs(orig, count):
    """The original glyphs of a sheet entry, as 12 rows of 12-bit masks."""
    t = 0x24
    clen = struct.unpack_from('<I', orig, t + 8)[0]
    p = t + 8 + clen
    _, x, y, w16, h = struct.unpack_from('<IHHHH', orig, p)
    w = w16 * 4
    px = orig[p + 12:p + 12 + w16 * 2 * h]
    out = []
    for i in range(count):
        c, bit = i // 4, i % 4
        cx, cy = (c % (w // 12)) * 12, (c // (w // 12)) * 12
        g = []
        for yy in range(12):
            row = 0
            for xx in range(12):
                X, Y = cx + xx, cy + yy
                if Y < h and (px[(Y * w + X) // 2] >> (4 * (X & 1))) >> bit & 1:
                    row |= 1 << (11 - xx)
            g.append(row)
        out.append(g)
    return out


def build_entries(only=None, log=print):
    arc = datadat.Archive()
    scripts = scr.load(arc)
    en = load_en()
    entries = {}
    stats = []
    for s, sc in scripts.items():
        if only and s not in only:
            continue
        mine = {k: t for (ss, k), t in en.items() if ss == s}
        if not mine or not sc.refs:
            continue
        lst = arc.get(1, s + 26, exact=True)
        n_old = struct.unpack_from('<I', lst, 4)[0]
        old_codes = [struct.unpack_from('<H', lst, 8 + 2 * k)[0] for k in range(n_old)]
        # keep Japanese glyphs only if some message stays Japanese
        keep_jp = any(k not in mine for k in range(len(sc.msgs)) if scr.decode(sc.msgs[k]).strip('{5:0}'))
        codes = list(old_codes) if keep_jp else []
        glyphs = old_glyphs(arc.get(1, s + 52, exact=True), n_old) if keep_jp else []
        pairs = {}
        new_msgs = []
        for k, m in enumerate(sc.msgs):
            if k in mine:
                t = mine[k]
                lead = re.match(r'(?:\{\d+:\d+\})*', scr.decode(m)).group(0)   # Japanese leading codes
                if lead and not t.startswith('{'):
                    t = lead + t
                new_msgs.append(encode(t, pairs))
            else:
                new_msgs.append(m)
        gen = (c for c in pair_codes() if c not in set(codes))
        pcode = {}
        for p in pairs:
            pcode[p] = next(gen)
            codes.append(pcode[p])
            glyphs.append(font6.pair(p[0], p[1]))
        # replace placeholders: every 2-byte unit that is a pair (not a control code) in the English messages
        final = []
        for k, m in enumerate(new_msgs):
            if k not in mine:
                final.append(bytes(m))
                continue
            out = bytearray()
            j = 0
            while j < len(m):
                if m[j] < 0x0B:
                    out += m[j:j + 2]
                else:
                    out += struct.pack('>H', pcode[m[j:j + 2].decode('latin-1')])
                j += 2
            final.append(bytes(out))
        entries[(1, s)] = sc.rebuild(final)
        entries[(1, s + 26)] = charlist(codes)
        entries[(1, s + 52)] = sheet_entry(arc.get(1, s + 52, exact=True), glyphs)
        stats.append((s, len(mine), len(pairs), len(codes)))
        log(f"script {s}: {len(mine)} English messages, {len(pairs)} letter pairs, {len(codes)} glyphs")
    return entries


def main():
    args = sys.argv[1:]
    only = None
    if '--only' in args:
        only = {int(x) for x in args[args.index('--only') + 1].split(',')}
    print(build_all(args[0], only))


def build_all(name, only=None, log=print):
    """Everything (script, plates, pictures, voice/movie subtitles, memory card) -> test_NAME/*.cue"""
    entries = build_entries(only, log=log)
    if os.environ.get('PAT_JUMP'):       # TEST ONLY: scenario 317 ends with "goto a, mode, b" (e.g. 904,3,828 = stage 1)
        import struct
        a, m, b = (int(x) for x in os.environ['PAT_JUMP'].split(','))
        e = bytearray(entries[(1, 317)])
        old = struct.pack('<HHI', 2, 0xFFFF, 825) + struct.pack('<HHI', 2, 0xFFFF, 2) + struct.pack('<HHI', 2, 0xFFFF, 825)
        k = e.rfind(old)
        assert k > 0 and e[k + 24:k + 32] == struct.pack('<HHI', 3, 0xFFC0, 63), 'jump command not found'
        e[k:k + 24] = struct.pack('<HHI', 2, 0xFFFF, a) + struct.pack('<HHI', 2, 0xFFFF, m) + struct.pack('<HHI', 2, 0xFFFF, b)
        entries[(1, 317)] = bytes(e)
        print('TEST BUILD: scenario 317 jumps to', a, m, b)
    pl, exe = plates.build()
    entries.update(pl)
    entries.update(pics.build())
    entries.update(voicesubs.build())
    exe = voicesubs.exe_patch(exe)
    files = {'/SLPS_022.39': exe, '/GRP_ADV.BIN': moviesubs.grp_adv()}
    return build_disc.build(name, entries, files=files, log=log)


if __name__ == '__main__':
    main()
