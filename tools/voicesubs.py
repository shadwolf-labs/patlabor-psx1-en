r"""Voice subtitles for clips that have no text box (stage radio, battle barks, ...).

Text: script/voices.tsv  (clip  start  end  japanese  english); clip = TABLE_INDEX as in work/voice_clips.tsv
(e.g. 241_086); start/end in seconds from the clip's start (empty = the whole clip). Several rows per clip = several
cards in turn.

How it works (NOTES.md "Voice subtitles"):
- Each voice table (DATA.DAT type-1 229-241, 'XADT', 8 + 8 x count bytes) gets a block appended: magic, code,
  font, the subtitles of that table's clips. The game loads the whole entry into its memory pool when it loads the
  table (slot 1 at 0x8005AD38), so the block lives exactly as long as the table: no extra file, no fixed memory.
- The XA player state (0x8005AD2C): +0x1C clip start sector, +0x24 frames since the clip started (counted in the
  vertical-blank interrupt, so real time), +0x2A channel, +0x2E flags (4 = playing).
- Program hook: libgpu DrawOTag (0x80042588) starts with `j DRAWHOOK` (in the unused libgpu MoveImage, 0x80044888,
  324 bytes). DRAWHOOK draws the game's list, then, if slot 1's table carries our block, calls the block's code
  (position independent: it runs wherever the table was loaded), which returns a packet chain for the current card
  (black box + letters as solid rectangles, no picture in video memory) or 0; that chain is drawn as a second list,
  on top. The chain is rebuilt only when the card changes (after DrawSync).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datadat
import paths
import voiceclips

ROOT = paths.ROOT
TEXT = os.path.join(ROOT, 'script', 'voices.tsv')
MAGIC = 0x31425553          # 'SUB1'
FPS = 60                    # card times in vertical blanks (NTSC)
SCREEN_W = 320
LH = 12
BOTTOM = 169                # bottom of the last line's box (above the pilot portrait and the gauges)
PADX, PADT, PADB = 5, 2, 3
MAXW = 300
PKTSIZE = 0x1C00            # packet space (7 KB: ~590 rectangles)
ORG = 0x80000000            # the block is assembled here (only differences of labels are used, plus calls into the
                            # program, which need the 0x8xxxxxxx region)

EXE = dict(DRAWOTAG=0x80042588, DRAWSYNC=0x80041F94, MOVEIMAGE=0x80044888, MOVEIMAGE_END=0x800449CC,
           SLOT1=0x8005AD38, XA=0x8005AD2C)

HOOK = r"""
DRAWHOOK:                   # DrawOTag(a0 = list); its first two instructions are in ORIG
    lui t0, 0x8006
    lw t1, -0x52c8(t0)      # slot 1 voice table ('XADT', count, entries) or 0
    nop
    beq t1, zero, ORIG
    nop
    lw t2, 4(t1)
    nop
    sll t2, t2, 3
    addu t1, t1, t2
    addiu t1, t1, 8         # just after the entries: our block?
    lw t3, 0(t1)
    lui t4, MAGIC_HI
    ori t4, t4, MAGIC_LO
    bne t3, t4, ORIG
    nop
    addiu sp, sp, -24
    sw ra, 16(sp)
    jal ORIG                # the game's list first
    sw t1, 20(sp)
    lw a0, 20(sp)
    nop
    addiu t9, a0, 4         # block code
    jalr t9
    nop
    beq v0, zero, DH_OUT
    nop
    jal ORIG                # our chain, drawn after (on top)
    move a0, v0
DH_OUT:
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 24
ORIG:
    lui v0, 0x8006
    j DRAWOTAG8
    lbu v0, 0x1d56(v0)
"""

RENDER_ASM = r"""
RENDER:                     # a0 = packed text -> packet chain at PKT (s7 = BASE); uses s0-s6
    addiu sp, sp, -24
    sw ra, 16(sp)
    addiu s6, s7, FONT-BASE
    lw s4, CX2V-BASE(s7)    # twice the centre x of the lines
    addiu a1, s7, TXT-BASE  # unpack the text (byte pairs, codes 128-255) into TXT
    addiu t2, s7, DSTK-BASE
    move t3, t2
D_NEXT:
    beq t3, t2, D_SRC
    nop
    addiu t3, t3, -1
    lbu t0, 0(t3)
    b D_C
    nop
D_SRC:
    lbu t0, 0(a0)
    addiu a0, a0, 1
D_C:
    sltiu t1, t0, 128
    bne t1, zero, D_LIT
    addiu t1, t0, -128
    sll t1, t1, 1
    addiu t4, s7, PAIRS-BASE
    addu t1, t1, t4
    lbu t0, 0(t1)
    lbu t4, 1(t1)
    nop
    sb t4, 0(t3)            # push the second half, go on with the first
    b D_C
    addiu t3, t3, 1
D_LIT:
    sb t0, 0(a1)
    bne t0, zero, D_NEXT
    addiu a1, a1, 1
    addiu t0, s7, TXT-BASE  # line widths -> LWID, lines -> s5, widest -> t5
    addiu t1, s7, LWID-BASE
    move s5, zero
    move t2, zero
    move t5, zero
R_W:
    lbu t3, 0(t0)
    addiu t0, t0, 1
    beq t3, zero, R_WL
    addiu t4, t3, -10
    beq t4, zero, R_WL
    addiu t3, t3, -32
    sltiu t4, t3, 95
    bne t4, zero, R_WC
    nop
    move t3, zero
R_WC:
    addu t4, s6, t3
    lbu t4, 0(t4)
    b R_W
    addu t2, t2, t4
R_WL:                       # end of a line (t3 = 0 at the end of the text)
    sh t2, 0(t1)
    addiu t1, t1, 2
    addiu s5, s5, 1
    sltu t4, t5, t2
    beq t4, zero, R_WN
    nop
    move t5, t2
R_WN:
    bne t3, zero, R_W
    move t2, zero
    sll t0, s5, 3           # lines * LH (12)
    sll t1, s5, 2
    addu t6, t0, t1
    lw s3, BOTV-BASE(s7)    # bottom of the last line
    nop
    subu s3, s3, t6         # s3 = top of the first line
    lw t7, APPV-BASE(s7)
    nop
    bne t7, zero, R_BOX     # APPV: add to the chain built so far (several boxes)
    nop
    addiu s0, s7, PKT-BASE  # chain: s0 = write pointer, s1 = current packet, s2 = words in it
    move s1, s0
    addiu s0, s0, 4
    move s2, zero
R_BOX:
    lhu t7, BOXV+4-BASE(s7) # BOXV: fixed box (x, y, w, h), text top TOPV; width 0 = box around the text
    nop
    beq t7, zero, R_AUTO
    nop
    lh a0, BOXV-BASE(s7)
    lh a1, BOXV+2-BASE(s7)
    move a2, t7
    lhu a3, BOXV+6-BASE(s7)
    lw s3, TOPV-BASE(s7)
    b R_EMB
    nop
R_AUTO:
    subu t0, s4, t5         # box
    sra t0, t0, 1
    addiu a0, t0, MPADX
    addiu a2, t5, PADX2
    addiu a1, s3, MPADT
    addiu a3, t6, PADTB
R_EMB:
    bal EMIT
    lui v1, 0x6000          # black
    addiu t0, s7, LWID-BASE
    sw t0, 8(sp)            # RENDER's frame: 0 pen x, 4 advance, 8 line width pointer
    addiu s5, s7, TXT-BASE
R_LINE:
    lw t1, 8(sp)
    nop
    lhu t0, 0(t1)
    addiu t1, t1, 2
    sw t1, 8(sp)
    subu t0, s4, t0
    sra t0, t0, 1
    sw t0, 0(sp)            # pen x
R_CH:
    lbu t0, 0(s5)
    addiu s5, s5, 1
    beq t0, zero, R_END
    addiu t1, t0, -10
    bne t1, zero, R_GL
    nop
    lw t1, LHV-BASE(s7)     # line height
    nop
    b R_LINE
    addu s3, s3, t1
R_GL:
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, R_G2
    nop
    move t0, zero
R_G2:
    sll t1, t0, 1
    addu t1, t1, s6
    lhu t2, 96(t1)          # its first rectangle
    lhu t3, 98(t1)          # the next glyph's first
    addu t4, s6, t0
    lbu t4, 0(t4)           # advance
    nop
    sw t4, 4(sp)
R_R:
    beq t2, t3, R_ADV
    sll t5, t2, 2
    addu t5, t5, s6
    lb a0, 288(t5)          # x (signed), y, w, h
    lbu a1, 289(t5)
    lbu a2, 290(t5)
    lbu a3, 291(t5)
    lw t4, 0(sp)
    addu a1, a1, s3
    addu a0, a0, t4
    lui v1, 0x60e8
    bal EMIT
    ori v1, v1, 0xe8e8      # near white
    b R_R
    addiu t2, t2, 1
R_ADV:
    lw t4, 4(sp)
    lw t0, 0(sp)
    nop
    addu t0, t0, t4
    b R_CH
    sw t0, 0(sp)
R_END:
    sll t0, s2, 24          # last packet: its length, end of list
    lui t1, 0x00ff
    ori t1, t1, 0xffff
    or t0, t0, t1
    sw t0, 0(s1)
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 24

EMIT:                       # rectangle a0 = x, a1 = y, a2 = w, a3 = h, v1 = command + colour (keeps t0-t5)
    addiu t6, s7, PKTEND-BASE
    sltu t6, s0, t6
    beq t6, zero, EM_R      # packet space full: drop it
    addiu t6, zero, 15      # (a real GPU loses words of a packet longer than its 16-word command buffer)
    bne s2, t6, EM_1
    lui t7, 0x0f00          # packet full (15 words = 5 rectangles): close it, start the next
    lui t8, 0x00ff
    ori t8, t8, 0xffff
    and t9, s0, t8
    or t7, t7, t9
    sw t7, 0(s1)
    move s1, s0
    addiu s0, s0, 4
    move s2, zero
EM_1:
    sw v1, 0(s0)
    sll t7, a1, 16
    andi t9, a0, 0xffff
    or t7, t7, t9
    sw t7, 4(s0)
    sll t8, a3, 16
    or t8, t8, a2
    sw t8, 8(s0)
    addiu s0, s0, 12
    addiu s2, s2, 3
EM_R:
    jr ra
    nop


RVARS:                      # RENDER's settings (the defaults draw one card centred above BOTV)
CX2V:
    .word SCREEN_W
APPV:
    .word 0
TOPV:
    .word 0
LHV:
    .word LH
BOXV:
    .word 0
    .word 0
"""

CODE = r"""
BASE:
    .word MAGIC
ENTRY:                      # a0 = BASE (wherever it was loaded) -> v0 = chain to draw, or 0
    addiu sp, sp, -64
    sw ra, 16(sp)
    sw s0, 20(sp)
    sw s1, 24(sp)
    sw s2, 28(sp)
    sw s3, 32(sp)
    sw s4, 36(sp)
    sw s5, 40(sp)
    sw s6, 44(sp)
    sw s7, 48(sp)
    move s7, a0
    lui t0, 0x8006
    addiu t0, t0, -0x52d4   # XA player state
    lhu t1, 0x2e(t0)
    nop
    andi t1, t1, 4
    beq t1, zero, E_NONE    # nothing playing
    nop
    lw t2, 0x1c(t0)         # clip start sector
    lhu t3, 0x2a(t0)        # channel
    lw t4, 0x24(t0)         # frames since it started
    addiu t1, s7, CLIPS-BASE
E_CLIP:
    lw t5, 0(t1)
    lhu t6, 4(t1)
    beq t5, zero, E_NONE    # not one of ours
    nop
    bne t5, t2, E_NEXT
    nop
    beq t6, t3, E_FOUND
    nop
E_NEXT:
    b E_CLIP
    addiu t1, t1, 8
E_FOUND:
    lhu t1, 6(t1)           # its cards
    ori t9, zero, 0xffff
    addu t1, t1, s7
E_CARD:
    lhu t6, 0(t1)           # start frame
    lhu t7, 2(t1)           # end frame
    beq t6, t9, E_NONE
    sltu t8, t4, t6
    bne t8, zero, E_NONE    # before this card
    sltu t8, t4, t7
    bne t8, zero, E_SHOW
    nop
    b E_CARD
    addiu t1, t1, 6
E_SHOW:
    lhu s2, 4(t1)           # its text (offset from BASE)
    lw t1, VARS-BASE(s7)    # text in the chain now
    nop
    beq t1, s2, E_CHAIN
    nop
    jal DRAWSYNC            # the GPU may still be reading the chain
    move a0, zero
    sw s2, VARS-BASE(s7)
    bal RENDER
    addu a0, s7, s2
E_CHAIN:
    b E_OUT
    addiu v0, s7, PKT-BASE
E_NONE:
    move v0, zero
E_OUT:
    lw ra, 16(sp)
    lw s0, 20(sp)
    lw s1, 24(sp)
    lw s2, 28(sp)
    lw s3, 32(sp)
    lw s4, 36(sp)
    lw s5, 40(sp)
    lw s6, 44(sp)
    lw s7, 48(sp)
    jr ra
    addiu sp, sp, 64

""" + RENDER_ASM + r"""
    .align 2
VARS:
    .word -1                # text in the chain (-1 = none yet)
BOTV:
    .word BOTPB             # bottom of the last line (RENDER)
"""


def load_text(path=TEXT):
    """-> {clip 'T_III': [(start_s or None, end_s or None, english)]}"""
    out = {}
    if not os.path.exists(path):
        return out
    for ln in open(path, encoding='utf-8'):
        if ln.startswith('#') or not ln.strip() or ln.startswith('clip\t'):
            continue
        f = ln.rstrip('\n').split('\t')
        clip, st, en = f[0], f[1], f[2]
        eng = f[4].strip() if len(f) > 4 else ''
        if not eng:
            continue
        out.setdefault(clip, []).append((float(st) if st else None, float(en) if en else None, eng))
    return out


def wrap(text, maxlines=3):
    import subfont
    words = text.replace('|', ' | ').split()
    lines, cur = [], ''
    for w in words:
        if w == '|':
            lines.append(cur)
            cur = ''
            continue
        t = (cur + ' ' + w).strip()
        if subfont.width(t, False) <= MAXW:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    lines = [l for l in lines if l]
    if len(lines) == 2:     # balance two lines
        ws = text.replace('|', ' ').split()
        best = None
        for i in range(1, len(ws)):
            a, b = ' '.join(ws[:i]), ' '.join(ws[i:])
            w = max(subfont.width(a, False), subfont.width(b, False))
            if w <= MAXW and (best is None or w < best[0]):
                best = (w, [a, b])
        if best and '|' not in text:
            lines = best[1]
    assert len(lines) <= maxlines, text
    return lines


def pairs_pack(texts):
    """Byte-pair packing: codes 128-255 stand for two codes. -> (pair table 256 bytes, packed texts)."""
    seqs = [list(t) for t in texts]
    table = []
    for code in range(128, 256):
        cnt = {}
        for s in seqs:
            for a, b in zip(s, s[1:]):
                cnt[(a, b)] = cnt.get((a, b), 0) + 1
        if not cnt:
            break
        (a, b), n = max(cnt.items(), key=lambda kv: kv[1])
        if n < 3:
            break
        table.append((a, b))
        for i, s in enumerate(seqs):
            o, j = [], 0
            while j < len(s):
                if j + 1 < len(s) and s[j] == a and s[j + 1] == b:
                    o.append(code)
                    j += 2
                else:
                    o.append(s[j])
                    j += 1
            seqs[i] = o
    pt = bytearray(256)
    for k, (a, b) in enumerate(table):
        pt[2 * k], pt[2 * k + 1] = a, b
    return bytes(pt), [bytes(s) + b'\0' for s in seqs]


def clip_info():
    """{'T_III': (start sector, channel, length frames)} for every clip of tables 229-241."""
    out = {}
    for t, ents in voiceclips.tables().items():
        if t == 242:
            continue
        base = voiceclips.XA_FILES[voiceclips.TABLE_FILE[t]][0]
        cum = {}
        for i, (ch, ln, _) in enumerate(ents):
            k = cum.get(ch, 0)
            cum[ch] = k + ln
            out['%d_%03d' % (t, i)] = (base + 16 * k, ch, round(ln * 16 * 4032 / 37800 * 60 / 16))
    return out


def block(table, text, info):
    """The block appended to voice table `table` (None if none of its clips has text)."""
    import subfont
    from mipsasm import assemble
    mine = sorted(k for k in text if int(k.split('_')[0]) == table)
    if not mine:
        return None, 0
    cards, texts, index = {}, [], {}
    seen = set()
    for k in mine:
        key = info[k][:2]
        if key in seen:         # same audio listed twice in the table
            continue
        seen.add(key)
        lst = []
        rows = text[k]
        for n, (s, e, en) in enumerate(rows):
            s = 0 if s is None else s
            e = (info[k][2] / FPS + 0.5) if e is None else e
            t = '\n'.join(wrap(en))
            if t not in index:
                index[t] = len(texts)
                texts.append(t.encode('ascii'))
            lst.append([round(s * FPS), round(e * FPS), index[t]])
        lst.sort()
        for a, b in zip(lst, lst[1:]):
            if a[1] > b[0] or b[0] - a[1] < 0.6 * FPS:     # overlap or short gap: keep the first until the next
                a[1] = b[0]
        lst[-1][1] = 0xFFFE     # the last card stays until the clip stops
        cards[key] = lst
    ptab, packed = pairs_pack(texts)
    font = subfont.blob(False)

    def layout(code_len):
        lab = {}
        a = code_len
        a += -a % 4
        lab['PAIRS'] = a; a += 256
        lab['FONT'] = a; a += len(font); a += -a % 4
        lab['CLIPS'] = a; a += 8 * len(cards) + 8
        lab['CARDS'] = a; a += sum(6 * len(v) + 2 for v in cards.values()); a += -a % 4
        lab['TEXTS'] = a; a += sum(len(p) for p in packed); a += -a % 4
        lab['TXT'] = a; a += 256
        lab['DSTK'] = a; a += 128
        lab['LWID'] = a; a += 32
        lab['PKT'] = a; a += PKTSIZE
        lab['PKTEND'] = a - 16
        lab['END'] = a
        return {k: ORG + v for k, v in lab.items()}

    ext = dict(EXE, MAGIC=MAGIC, SCREEN_W=SCREEN_W, BOTPB=BOTTOM - PADB, MPADX=-PADX, PADX2=2 * PADX,
               MPADT=-PADT, PADTB=PADT + PADB, LH=LH)
    code, _ = assemble(CODE, ORG, dict(ext, **layout(0)))
    lab = layout(len(code))
    code, sym = assemble(CODE, ORG, dict(ext, **lab))
    lab = {k: v - ORG for k, v in lab.items()}
    assert lab['END'] < 0x8000
    out = bytearray(code)
    out += bytes(lab['PAIRS'] - len(out)) + ptab
    out += font + bytes(lab['CLIPS'] - lab['FONT'] - len(font))
    toff, a = [], lab['TEXTS']
    for p in packed:
        toff.append(a)
        a += len(p)
    cl, cd = bytearray(), bytearray()
    for key in sorted(cards):
        cl += struct.pack('<IHH', key[0], key[1], lab['CARDS'] + len(cd))
        for s, e, ti in cards[key]:
            cd += struct.pack('<HHH', s, e, toff[ti])
        cd += b'\xff\xff'
    out += cl + bytes(8)
    out += cd
    out += bytes(lab['TEXTS'] - len(out))
    for p in packed:
        out += p
    out += bytes(lab['END'] - len(out))
    return bytes(out), len(cards)


def build(arc=None, log=print):
    """-> ({(1, table): new entry bytes}, patched exe bytes or None)"""
    arc = arc or datadat.Archive()
    text = load_text()
    import glob
    for f in sorted(glob.glob(os.path.join(ROOT, 'script', 'voices', '*.tsv'))):   # one file per voice table
        for k, v in load_text(f).items():
            text.setdefault(k, []).extend(v)
    info = clip_info()
    if os.environ.get('PAT_SUBTEST'):       # test builds: every clip without a text box shows its number
        used = set()
        for ln in open(os.path.join(ROOT, 'work', 'voice_clips.tsv'), encoding='utf-8').readlines()[1:]:
            f = ln.rstrip('\n').split('\t')
            if f[6]:
                used.add('%s_%03d' % (f[0], int(f[1])))
        for k in info:
            if k not in text and k not in used:
                text[k] = [(None, None, '[%s]' % k)]
        log('voice subtitles: TEST labels on')
    bad = [k for k in text if k not in info]
    assert not bad, bad
    entries = {}
    for t in range(229, 242):
        b, n = block(t, text, info)
        if b is None:
            continue
        orig = arc.get(1, t, exact=True)
        assert len(orig) == 8 + 8 * struct.unpack_from('<I', orig, 4)[0]
        entries[(1, t)] = orig + b
        log('voice subtitles: table %d, %d clips, block %d bytes' % (t, n, len(b)))
    return entries


def exe_patch(exe):
    """DrawOTag -> DRAWHOOK (in MoveImage's place)."""
    from mipsasm import assemble
    exe = bytearray(exe)

    def off(a):
        return a - 0x80010000 + 0x800
    code, sym = assemble(HOOK, EXE['MOVEIMAGE'], dict(EXE, DRAWOTAG8=EXE['DRAWOTAG'] + 8,
                                                      MAGIC_HI=MAGIC >> 16, MAGIC_LO=MAGIC & 0xFFFF))
    assert EXE['MOVEIMAGE'] + len(code) <= EXE['MOVEIMAGE_END']
    o = off(EXE['MOVEIMAGE'])
    exe[o:o + len(code)] = code
    j, _ = assemble('j DRAWHOOK\nnop', EXE['DRAWOTAG'], {'DRAWHOOK': EXE['MOVEIMAGE']})
    o = off(EXE['DRAWOTAG'])
    assert exe[o:o + 8] == bytes.fromhex('0680023c561d4290'), exe[o:o + 8].hex()
    exe[o:o + 8] = j
    return bytes(exe)


if __name__ == '__main__':
    e = build()
    for k, v in e.items():
        print(k, len(v))
