r"""Memory-card messages in English (GRP_ADV.BIN). NOTES.md "Memory-card messages".

The messages are drawn by GRP_ADV with the console's kanji font (Krom2RawAdd), one 16-pixel cell per character;
single bytes 0x20-0x7F were turned into full-width characters first (0x80077680), so English would take 16 pixels
a letter (20 a line). Changes, all in GRP_ADV:
  - converter 0x80077680: bytes under 0x80 are copied as they are (no full-width conversion);
  - line splitter 0x8007A56C (tab = centre the line, newline, 3 lines): single bytes 0x20-0x7F are copied into the
    line (it dropped them), at most 32 a line;
  - line renderer 0x80077764: a single byte gets an 8-pixel cell, drawn from our 6x12 font (the adventure font,
    tools/font6.py) in the text colour. (The game's own glyph routines add a near-white 'bold' copy one or two
    pixels to the right, which fills thin letters, so they are not used.) The texture width was already 8 pixels
    a byte.
The English strings replace the Japanese ones: in place when they fit, else in the old string area freed by the
move; every reference (lui/addiu pairs in the code, the slot-name table) is updated.
Code and font live in the movie block (tools/moviesubs.py, ASM + layout).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

GRP_BASE = 0x8006A4E8
ROW0 = 1                    # our 12 rows start at glyph row 1 of 15

# offset in GRP_ADV.BIN: (Japanese for checking, English). \t = centre this line. Lines must stay under 32
# letters after %s (slot name) is filled in.
MESSAGES = {
    0x47C: ('メモリーカード差込口２', 'Slot 2'),
    0x494: ('メモリーカード差込口１', 'Slot 1'),
    0x4AC: ('\tセーブ中です。\nメモリーカードを抜かないで下さい。',
            '\tSaving...\n\tDo not remove the memory card.'),
    0x4F8: ('\tメモリーカードチェック中です。\nメモリーカードを抜き差ししないでください。',
            '\tChecking the memory card...\n\tDo not insert or remove\n\tany memory card.'),
    0x548: ('%sにメモリーカードが差されていません。', 'There is no memory card\nin %s.'),
    0x570: ('%sのメモリーカードが抜かれました。', 'The memory card in %s\nwas removed.'),
    0x594: ('%sのメモリーカードにセーブしますか？', 'Save to the memory card\nin %s?'),
    0x5BC: ('このデータに上書きしてよろしいですか？', 'Overwrite this data?'),
    0x5E4: ('%sのメモリーカードには空きブロックが不足しています。',
            'The memory card in %s\ndoes not have enough\nfree blocks.'),
    0x61C: ('%sのメモリーカードには空きブロックが有りません。', 'The memory card in %s\nhas no free blocks.'),
    0x650: ('%sのメモリーカードは未初期化です。初期化しますか？',
            'The memory card in %s\nis not formatted. Format it?'),
    0x684: ('メモリーカードを初期化します。メモリーカードを抜かないで下さい。',
            'Formatting the memory card.\nDo not remove the memory card.'),
    0x6C8: ('\t初期化に失敗しました。', '\tFormatting failed.'),
    0x6E0: ('%sのメモリーカードが認識できません。', 'The memory card in %s\ncannot be read.'),
    0x708: ('\tセーブに失敗しました。', '\tSaving failed.'),
    0x720: ('\tセーブが無事終了しました。', '\tSave complete.'),
    0x904: ('\tロード中です。\nメモリーカードを抜かないで下さい。',
            '\tLoading...\n\tDo not remove the memory card.'),
    0x938: ('%sのメモリーカードからロードしますか？', 'Load from the memory card\nin %s?'),
    0x960: ('%sのメモリーカードにはセーブデータが有りません。', 'The memory card in %s\nhas no save data.'),
    0x994: ('%sのメモリーカードは未初期化です。', 'Memory card in %s\nis not formatted.'),
    0x9C8: ('\tロードに失敗しました。', '\tLoading failed.'),
    0x9E0: ('Load failed. This saved data is damaged.', 'Load failed.\nThis saved data is damaged.'),
    0x46C: ('はい', 'Yes'),
    0x474: ('いいえ', 'No'),
}
SLOTNAME = 7                # longest slot name in English ("Slot 1" + margin)
# Room: each message's own old bytes (string + its alignment padding). English that does not fit in place goes
# into the room left over by the others (the debug strings and the jump table in between are not touched).

HOOKS = {  # address: (original word, new instruction text or None for a jump/call built from a symbol)
    0x8007769C: (0x2C620020, 'sltiu'),     # sltiu v0, v1, 0x20 -> 0x80: copy every single byte
    0x80077728: (0x2C620020, 'sltiu'),
    0x800776C0: (0x2C420060, 'never'),     # sltiu v0, v0, 0x60 -> 0: no full-width conversion
    0x8007A638: (0x0801E9AE, 'MYSPLIT'),   # j 0x8007A6B8 -> j MYSPLIT (delay slot: addiu s0, s0, 1 stays)
    0x800778B8: (0x00002821, 'MYASCII'),   # move a1, zero -> j MYASCII
    0x800778BC: (0x00003021, 'nop'),       # move a2, zero -> nop
}

ASM = r"""
MYSPLIT:                    # line splitter, single byte at -1(s0) (s0 already moved on); line at sp+0x90+s4
    lbu t0, -1(s0)
    nop
    sltiu t1, t0, 0x20
    bne t1, zero, MSP_OUT   # control bytes: dropped as before
    slti t1, s1, 0x20
    beq t1, zero, MSP_OUT   # line full (32): drop
    addu t2, sp, s4
    addiu t2, t2, 0x90
    addu t2, t2, s1
    sb t0, 0(t2)
    sb zero, 1(t2)
    addiu s1, s1, 1
MSP_OUT:
    j 0x8007a6b8
    nop

MYASCII:                    # line renderer, byte < 0x80 at (s1); a0 = sp+0x10 (rect: x, y, w 4, h 16)
    lbu t0, 0(s1)
    nop
    sltiu t1, t0, 0x20
    beq t1, zero, MA_LET
    nop
    move a1, zero           # control byte: as before (blank 16 pixels, skip 2 bytes)
    move a2, zero
    jal 0x80042118
    move a3, zero
    j 0x800778c8
    nop
MA_LET:                     # our letter, plain in the text colour (the game's bold passes fill thin letters)
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, MA_OK
    nop
    move t0, zero
MA_OK:
    sll t1, t0, 3           # 12 bytes a letter
    sll t2, t0, 2
    addu t1, t1, t2
    la t2, FONT8
    addu t1, t1, t2         # t1 = its rows
    andi t9, s3, 0xf        # colour
    addiu t0, sp, 0xb8      # 16 rows of 8 pixels (4 bits each) -> sp+0xb8
    move t2, zero           # row
MA_ROW:
    move t3, zero           # the row's word
    addiu t4, t2, NROW0     # (- ROW0)
    sltiu t5, t4, 12
    beq t5, zero, MA_PUT
    addu t4, t1, t4
    lbu t4, 0(t4)           # 8 pixels, bit 7 = left
    move t5, zero           # pixel
MA_PX:
    addiu t6, zero, 0x80
    srlv t6, t6, t5
    and t6, t6, t4
    beq t6, zero, MA_NX
    sll t7, t5, 2
    sllv t6, t9, t7
    or t3, t3, t6
MA_NX:
    addiu t5, t5, 1
    slti t6, t5, 8
    bne t6, zero, MA_PX
    nop
MA_PUT:
    sll t4, t2, 2
    addu t4, t0, t4
    sw t3, 0(t4)
    addiu t2, t2, 1
    slti t5, t2, 16
    bne t5, zero, MA_ROW
    nop
    addiu t0, zero, 2
    sh t0, 0x14(sp)         # rect width 2 (8 pixels)
    addiu a0, sp, 0x10
    jal 0x80042240          # LoadImage
    addiu a1, sp, 0xb8
    addiu t0, zero, 4
    sh t0, 0x14(sp)
    lhu v0, 0x10(sp)
    addiu s1, s1, 1
    addiu v0, v0, 2
    j 0x800778d8
    sh v0, 0x10(sp)

"""


def font8():
    """95 letters x 12 rows, one byte a row (bit 7 = left pixel): tools/font6.py letters."""
    import font6
    out = bytearray()
    for c in range(32, 127):
        rows = font6.glyph(chr(c))
        out += bytes((r << 2) & 0xFC for r in rows)
    return bytes(out)


def _refs(data, target):
    """Code offsets of lui/addiu pairs that build address target (same register, lui before)."""
    out, last = [], {}
    for o in range(0, len(data) - 3, 4):
        w = struct.unpack_from('<I', data, o)[0]
        op, rs, rt, imm = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
        if op == 0x0F:                          # lui
            last[rt] = (o, imm << 16)
        elif op == 0x09 and rs in last and o - last[rs][0] <= 64:     # addiu
            v = (last[rs][1] + (imm - 0x10000 if imm & 0x8000 else imm)) & 0xFFFFFFFF
            if v == target:
                out.append((last[rs][0], o))
    return out


def _check(data):
    for off, (ja, en) in MESSAGES.items():
        e = data.index(b'\0', off)
        assert data[off:e] == ja.encode('shift_jis'), (hex(off), data[off:e])
        for ln in en.replace('%s', 'x' * SLOTNAME).split('\n'):
            assert len(ln.lstrip('\t')) <= 31, ln
        assert all(32 <= ord(c) < 127 or c in '\t\n' for c in en), en


def patch(data, sym):
    """GRP_ADV.BIN (bytearray) -> English messages and the hooks (sym: the movie block's symbols)."""
    _check(data)
    span = {off: (len(ja.encode('shift_jis')) + 1 + 3) & ~3 for off, (ja, en) in MESSAGES.items()}
    for off in MESSAGES:                # never past the next string
        nxt = min([o for o in MESSAGES if o > off] + [off + span[off]])
        span[off] = min(span[off], nxt - off)
        n = len(MESSAGES[off][0].encode('shift_jis'))
        data[off:off + n] = bytes(n)
    places, moved, free = {}, [], []
    for off in sorted(MESSAGES):
        en = MESSAGES[off][1].encode('ascii') + b'\0'
        if len(en) <= span[off]:
            data[off:off + len(en)] = en
            places[off] = off
            rest = (off + len(en) + 3) & ~3
            if rest < off + span[off]:
                free.append([rest, off + span[off]])
        else:
            moved.append(off)
            free.append([off, off + span[off]])
    for off in sorted(moved, key=lambda o: -len(MESSAGES[o][1])):
        en = MESSAGES[off][1].encode('ascii') + b'\0'
        r = min((r for r in free if r[1] - r[0] >= len(en)), key=lambda r: r[1] - r[0], default=None)
        if r is None:
            raise ValueError('no room for ' + hex(off))
        new = r[0]
        r[0] = (r[0] + len(en) + 3) & ~3
        data[new:new + len(en)] = en
        old_a, new_a = GRP_BASE + off, GRP_BASE + new
        refs = _refs(data, old_a)
        assert refs, hex(off)
        for lo, ao in refs:
            hi = ((new_a + 0x8000) >> 16) & 0xFFFF
            w = struct.unpack_from('<I', data, lo)[0]
            struct.pack_into('<I', data, lo, (w & 0xFFFF0000) | hi)
            w = struct.unpack_from('<I', data, ao)[0]
            struct.pack_into('<I', data, ao, (w & 0xFFFF0000) | (new_a & 0xFFFF))
        places[off] = new
    for a, (orig, what) in HOOKS.items():
        o = a - GRP_BASE
        assert struct.unpack_from('<I', data, o)[0] == orig, hex(a)
        if what == 'sltiu':
            new = (orig & 0xFFFF0000) | 0x80
        elif what == 'never':
            new = orig & 0xFFFF0000
        elif what == 'nop':
            new = 0
        else:
            t = sym[what]
            new = ((3 if orig >> 26 == 3 else 2) << 26) | ((t >> 2) & 0x3FFFFFF)
        struct.pack_into('<I', data, o, new)
    return places


if __name__ == '__main__':
    import paths
    d = bytearray(open(os.path.join(paths.DISCDIR, 'GRP_ADV.BIN'), 'rb').read())
    _check(d)
    for off, (ja, en) in sorted(MESSAGES.items()):
        print(hex(off), len(ja.encode('shift_jis')), len(en), repr(en))
