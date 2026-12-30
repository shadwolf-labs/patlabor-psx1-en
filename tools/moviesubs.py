r"""Movie subtitles (opening narration MOV_P_OP; staff roll ROLL_S captions). NOTES.md "Movie subtitles".

The movie player is in GRP_ADV.BIN (loaded at 0x8006A4E8): start 0x80070C8C(movie number), movie table
0x800803FC (40 bytes each: name, ..., +0x10 last frame), current record pointer at 0x800804D0, decoder state at
0x80094918 (+0x48 = number of the frame being shown, from the stream, so timing follows the movie at any CD speed).
Pictures are 16-bit 320x224, decoded in 16-pixel column strips that an MDEC callback uploads with LoadImage.

Our block lives at EXT (0x800B0000): GRP_ADV.BIN is padded up to it (its variables end at ~0x800AF980; the mode
overlay starts at 0x800B7844), so the file grows and moves to the spare area of the disc (tools/build_disc.py).
Hooks in GRP_ADV:
  0x80070FFC jal DecDCTin -> jal MOVFRAME (main loop, once per frame): picks the card for (movie, frame); when it
             changes, renders the packet chain (black box + letters as rectangles, tools/voicesubs.RENDER_ASM).
  0x8007144C jal LoadImage -> jal MOVSLICE (strip callback): uploads the strip; after the last strip of a frame,
             queues our chain with DrawOTag, drawing area and offset set to that frame's buffer.
Subtitles: script/movies.json {"MOV_P_OP": [[start_s, end_s, "English"], ...]} (seconds, 15 frames a second).
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import mcard
import voicesubs
from mipsasm import assemble

SUBS = os.path.join(paths.ROOT, 'script', 'movies.json')
ROLL_TEXT = os.path.join(paths.ROOT, 'script', 'roll.tsv')          # staff roll English, per credit block
ROLL_GEOM = os.path.join(paths.ROOT, 'script', 'roll_geom.json')    # where the blocks are (tools/rollgeom.py)
ROLL_MOVIE = 4
SMAX = 3480                  # the roll's last scroll position
MARGIN = 8
GRP_BASE = 0x8006A4E8
EXT = 0x800B0000
EXT_END = 0x800B7844
FPS = 15
MOVIES = {'MOV_P_OP': 0, 'MOV_P_3A': 1, 'MOV_P_1A': 2, 'MOV_P_2A': 3, 'ROLL_S': 4}
TABLE = 0x800803FC
BOTTOM = 170                 # box bottom: above the black strip with the copyright / logo
HOOKS = {0x80070FFC: (0x0C01FA57, 'MOVFRAME'), 0x8007144C: (0x0C010890, 'MOVSLICE')}
ADDR = dict(DECDCTIN=0x8007E95C, LOADIMAGE=0x80042240, DRAWOTAG=0x80042588, DRAWSYNC=0x80041F94)

ASM = r"""
BASE:
MOVFRAME:                   # DecDCTin(a0, a1) in the player's main loop: keep a0, a1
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
    sw a0, 52(sp)
    sw a1, 56(sp)
    la s7, BASE
    lui t0, 0x8008
    lw t1, 0x4d0(t0)        # this movie's record
    lui t0, 0x8009
    lw t4, 0x4960(t0)       # frame number
    la t0, ROLLREC
    beq t1, t0, ROLL        # the staff roll: boxes that scroll with it
    nop
    addiu t2, s7, MOVLIST-BASE
MF_MOV:
    lw t5, 0(t2)
    nop
    beq t5, zero, MF_NONE
    nop
    beq t5, t1, MF_FOUND
    nop
    b MF_MOV
    addiu t2, t2, 8
MF_FOUND:
    lw t1, 4(t2)            # its cards
    ori t9, zero, 0xffff
    addu t1, t1, s7
MF_CARD:
    lhu t6, 0(t1)
    lhu t7, 2(t1)
    beq t6, t9, MF_NONE
    sltu t8, t4, t6
    bne t8, zero, MF_NONE
    sltu t8, t4, t7
    bne t8, zero, MF_SHOW
    nop
    b MF_CARD
    addiu t1, t1, 6
MF_SHOW:
    sw zero, SCV-BASE(s7)
    addiu t0, zero, -1
    sw t0, RFIRST-BASE(s7)
    lhu s2, 4(t1)
    lw t1, VARS-BASE(s7)
    nop
    beq t1, s2, MF_ON
    nop
    sw zero, ON-BASE(s7)    # the strip callback must not queue a half-built chain
    jal DRAWSYNC
    move a0, zero
    sw s2, VARS-BASE(s7)
    bal RENDER
    addu a0, s7, s2
MF_ON:
    addiu t0, zero, 1
    b MF_OUT
    sw t0, ON-BASE(s7)
MF_NONE:
    addiu t0, zero, -1
    sw t0, RFIRST-BASE(s7)
    sw zero, ON-BASE(s7)
MF_OUT:
    lw ra, 16(sp)
    lw s0, 20(sp)
    lw s1, 24(sp)
    lw s2, 28(sp)
    lw s3, 32(sp)
    lw s4, 36(sp)
    lw s5, 40(sp)
    lw s6, 44(sp)
    lw s7, 48(sp)
    lw a0, 52(sp)
    lw a1, 56(sp)
    j DECDCTIN
    addiu sp, sp, 64

ROLL:                       # t4 = frame. The roll scrolls 11 pixels every 15 frames from frame 409:
    sll t0, t4, 3           # scroll = clamp((11 * frame - 4605) / 15, 0, SMAX)
    sll t2, t4, 1
    addu t0, t0, t2
    addu t0, t0, t4
    addiu t0, t0, -4605      # (-4500: the decoded pictures; the screen shows the roll 7 lines behind)
    bgez t0, RL_POS
    nop
    move t0, zero
RL_POS:
    addiu t2, zero, 15
    divu t0, t2
    mflo s3                 # s3 = scroll (roll line at the top of the screen)
    nop
    nop
    slti t2, s3, SMAX+1
    bne t2, zero, RL_VIS
    nop
    addiu s3, zero, SMAX
RL_VIS:                     # boxes on screen: s0 = first, s1 = last (-1 = none)
    addiu t1, s7, ROLLITEMS-BASE
    addiu t9, zero, NITEMS
    addiu t3, s3, 224
    addiu s0, zero, -1
    addiu s1, zero, -1
    move t2, zero
RL_L:
    beq t2, t9, RL_D
    nop
    lh t5, 2(t1)            # box y
    lhu t6, 6(t1)           # box height
    nop
    addu t6, t5, t6
    slt t7, s3, t6          # bottom below the top of the screen
    slt t8, t5, t3          # top above the bottom
    and t7, t7, t8
    beq t7, zero, RL_N
    nop
    bgez s0, RL_LAST
    nop
    move s0, t2
RL_LAST:
    move s1, t2
RL_N:
    addiu t2, t2, 1
    b RL_L
    addiu t1, t1, 16
RL_D:
    bltz s0, MF_NONE
    nop
    lw t0, RFIRST-BASE(s7)
    lw t1, RLAST-BASE(s7)
    nop
    bne t0, s0, RL_NEW
    nop
    beq t1, s1, RL_SC       # same boxes: only the scroll changes
    nop
RL_NEW:
    sw zero, ON-BASE(s7)    # the strip callback must not queue a half-built chain
    sw s3, RS-BASE(s7)
    sw s0, RFIRST-BASE(s7)
    sw s1, RLAST-BASE(s7)
    sw s0, RI-BASE(s7)
    jal DRAWSYNC
    move a0, zero
    addiu t0, zero, -1
    sw t0, VARS-BASE(s7)    # (another movie's card must be drawn again)
    lw t0, RI-BASE(s7)
    nop
    sll t0, t0, 4
    addu t0, t0, s7
    lh t0, ROLLITEMS+2-BASE(t0)
    nop
    sw t0, RBASE-BASE(s7)   # the chain is drawn relative to the first box's top
    sw zero, APPV-BASE(s7)
RL_IT:
    lw t0, RI-BASE(s7)
    lw t2, RBASE-BASE(s7)
    sll t1, t0, 4
    addu t1, t1, s7
    addiu t1, t1, ROLLITEMS-BASE
    lh t3, 0(t1)            # item: x, y, w, h, text top, 2 x centre, line height, text
    lh t4, 2(t1)
    lhu t5, 4(t1)
    lhu t6, 6(t1)
    subu t4, t4, t2
    sh t3, BOXV-BASE(s7)
    sh t4, BOXV+2-BASE(s7)
    sh t5, BOXV+4-BASE(s7)
    sh t6, BOXV+6-BASE(s7)
    lh t3, 8(t1)
    lhu t5, 10(t1)
    lhu t6, 12(t1)
    lhu a0, 14(t1)
    subu t3, t3, t2
    sw t3, TOPV-BASE(s7)
    sw t5, CX2V-BASE(s7)
    sw t6, LHV-BASE(s7)
    bal RENDER
    addu a0, a0, s7
    addiu t0, zero, 1
    sw t0, APPV-BASE(s7)
    lw t0, RI-BASE(s7)
    lw t9, RLAST-BASE(s7)
    nop
    beq t0, t9, RL_DONE
    addiu t0, t0, 1
    b RL_IT
    sw t0, RI-BASE(s7)
RL_DONE:
    addiu t0, zero, SCREEN_W   # RENDER's defaults back (the other movies)
    sw t0, CX2V-BASE(s7)
    sw zero, APPV-BASE(s7)
    addiu t0, zero, LH
    sw t0, LHV-BASE(s7)
    sw zero, BOXV+4-BASE(s7)
    lw s3, RS-BASE(s7)
RL_SC:
    lw t0, RBASE-BASE(s7)
    nop
    subu t0, s3, t0
    sw t0, SCV-BASE(s7)     # the strip callback moves the chain up by this
    b MF_ON
    nop

MOVSLICE:                   # LoadImage(a0 = rect, a1 = strip pixels), in the MDEC callback
    addiu sp, sp, -32
    sw ra, 16(sp)
    jal LOADIMAGE
    sw a0, 20(sp)
    lw a0, 20(sp)
    la t0, ON
    lw t1, 0(t0)
    lh t2, 0(a0)            # strip x
    beq t1, zero, MS_OUT
    lh t3, 4(a0)            # strip width
    lh t5, 2(a0)            # frame buffer y
    addu t2, t2, t3
    slti t4, t2, 320
    bne t4, zero, MS_OUT    # not the last strip of the frame
    nop
    la t0, PRE
    sll t6, t5, 10          # drawing area top-left (0, y)
    lui t7, 0xe300
    or t6, t6, t7
    sw t6, 4(t0)
    addiu t6, t5, 223       # bottom-right (319, y + 223)
    sll t6, t6, 10
    ori t6, t6, 319
    lui t7, 0xe400
    or t6, t6, t7
    sw t6, 8(t0)
    lw t8, SCV-PRE(t0)      # drawing offset (0, y - scroll)
    nop
    subu t6, t5, t8
    andi t6, t6, 0x7ff
    sll t6, t6, 11
    lui t7, 0xe500
    or t6, t6, t7
    sw t6, 12(t0)
    jal DRAWOTAG
    move a0, t0
MS_OUT:
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 32
""" + voicesubs.RENDER_ASM + mcard.ASM + r"""
    .align 2
VARS:
    .word -1                # text in the chain
BOTV:
    .word BOTPB             # bottom of the last line (RENDER)
ON:
    .word 0                 # 1: the chain holds the current card
SCV:
    .word 0                 # staff roll: scroll relative to the chain
RFIRST:
    .word -1                # staff roll: boxes in the chain
RLAST:
    .word -1
RBASE:
    .word 0
RS:
    .word 0
RI:
    .word 0
PRE:
    .word PREHEAD           # 3 words (area, area, offset) -> the chain
    .word 0
    .word 0
    .word 0
"""


def load():
    if not os.path.exists(SUBS):
        return {}
    return json.load(open(SUBS, encoding='utf-8'))


def roll_items():
    """Staff roll boxes: [(x, y, w, h, text top, 2 x centre, line height, text)], y in roll lines, sorted."""
    import subfont
    if not (os.path.exists(ROLL_TEXT) and os.path.exists(ROLL_GEOM)):
        return []
    blocks = json.load(open(ROLL_GEOM))['blocks']
    out = []
    for ln in open(ROLL_TEXT, encoding='utf-8'):
        if ln.startswith('#') or ln.startswith('block\t') or not ln.strip():
            continue
        b, rng, en = ln.rstrip('\n').split('\t')
        lines = blocks[int(b)]['lines']
        lo, hi = -1 << 20, 1 << 20          # lines of the block left uncovered (logos) limit the box
        if rng:
            a, z = (int(v) for v in rng.split('-'))
            if a > 1:
                lo = lines[a - 2][1] + 1
            if z < len(lines):
                hi = lines[z][0] - 1
            lines = lines[a - 1:z]
        y0, y1 = lines[0][0], lines[-1][1]
        x0, x1 = min(l[2] for l in lines), max(l[3] for l in lines)
        txt = en.split('|')
        ew = max(subfont.width(t, False) for t in txt)
        assert ew <= 310, en
        n = len(txt)
        # margin: the movie's compression ripples reach up to 7 pixels from the letters
        top_, bot = max(lo, y0 - MARGIN), min(hi, y1 + MARGIN)
        need = n * voicesubs.LH + 5
        if bot - top_ < need:
            top_ -= (need - (bot - top_)) // 2
            bot = top_ + need
        y, h = top_, bot - top_
        lh = min(16, max(voicesubs.LH, (h - 5) // n))
        w = max(x1 - x0 + 2 * MARGIN, ew + 2 * voicesubs.PADX)
        cx = (x0 + x1) // 2
        x = max(0, min(320 - w, cx - w // 2))
        cx = x + w // 2
        top = y + (h - (n - 1) * lh - 12) // 2
        out.append((x, y, w, h, top, 2 * cx, lh, '\n'.join(txt)))
    return sorted(out, key=lambda t: t[1])


def block():
    """-> bytes at EXT (or None if there are no subtitles)."""
    import subfont
    subs = load()
    roll = roll_items()
    if not subs and not roll:
        return None
    texts, index, lists = [], {}, {}
    for it in roll:
        if it[7] not in index:
            index[it[7]] = len(texts)
            texts.append(it[7].encode('ascii'))
    for name, cards in subs.items():
        lst = []
        for s, e, en in cards:
            t = '\n'.join(voicesubs.wrap(en))
            if t not in index:
                index[t] = len(texts)
                texts.append(t.encode('ascii'))
            lst.append((round(s * FPS), round(e * FPS), index[t]))
        lists[name] = sorted(lst)
    assert max(len(t) for t in texts) < 255
    ptab, packed = voicesubs.pairs_pack(texts)
    font = subfont.blob(False)
    font8 = mcard.font8()

    def layout(code_len):
        lab = {}
        a = EXT + code_len
        a += -a % 4
        lab['PAIRS'] = a; a += 256
        lab['FONT'] = a; a += len(font); a += -a % 4
        lab['MOVLIST'] = a; a += 8 * len(lists) + 8
        lab['CARDS'] = a; a += sum(6 * len(v) + 2 for v in lists.values()); a += -a % 4
        lab['FONT8'] = a; a += len(font8)             # memory-card letters (tools/mcard.py)
        lab['ROLLITEMS'] = a; a += 16 * len(roll)
        lab['TEXTS'] = a; a += sum(len(p) for p in packed); a += -a % 4
        lab['TXT'] = a; a += 256                      # one unpacked text (the longest is checked below)
        lab['DSTK'] = a; a += 128
        lab['LWID'] = a; a += 32
        lab['PKT'] = a; a = EXT_END - 0x40      # packet space: the rest
        a -= a % 4
        lab['PKTEND'] = a - 16
        lab['END'] = a
        return lab

    ext = dict(ADDR, SCREEN_W=320, BOTPB=BOTTOM - voicesubs.PADB, MPADX=-voicesubs.PADX,
               PADX2=2 * voicesubs.PADX, MPADT=-voicesubs.PADT, PADTB=voicesubs.PADT + voicesubs.PADB,
               LH=voicesubs.LH, SMAX=SMAX, NITEMS=len(roll), NROW0=-mcard.ROW0,
               ROLLREC=TABLE + 40 * (0 if os.environ.get('PAT_MOVIETEST') == str(ROLL_MOVIE) else ROLL_MOVIE))
    lab = layout(0)
    code, _ = assemble(ASM, EXT, dict(ext, PREHEAD=0, **lab))
    lab = layout(len(code))
    code, sym = assemble(ASM, EXT, dict(ext, PREHEAD=(3 << 24) | (lab['PKT'] & 0xFFFFFF), **lab))
    assert lab['END'] <= EXT_END, hex(lab['END'])
    out = bytearray(code)
    out += bytes(lab['PAIRS'] - EXT - len(out)) + ptab
    out += font + bytes(lab['MOVLIST'] - lab['FONT'] - len(font))
    toff, a = [], lab['TEXTS']
    for p in packed:
        toff.append(a - EXT)
        a += len(p)
    ml, cd = bytearray(), bytearray()
    for name in sorted(lists):
        k = MOVIES[name]
        if os.environ.get('PAT_MOVIETEST') == str(k):
            k = 0
        ml += struct.pack('<II', TABLE + 40 * k, lab['CARDS'] - EXT + len(cd))
        for s, e, ti in lists[name]:
            cd += struct.pack('<HHH', s, e, toff[ti])
        cd += b'\xff\xff'
    out += ml + bytes(8) + cd
    out += bytes(lab['FONT8'] - EXT - len(out)) + font8
    out += bytes(lab['ROLLITEMS'] - EXT - len(out))
    for x, y, w, h, top, cx2, lh, t in roll:
        out += struct.pack('<hhHHhHHH', x, y, w, h, top, cx2, lh, toff[index[t]])
    out += bytes(lab['TEXTS'] - EXT - len(out))
    for p in packed:
        out += p
    out += bytes(lab['END'] - EXT - len(out))       # work space (zeros)
    return bytes(out), sym


def grp_adv(data=None):
    """GRP_ADV.BIN with the hooks and the block (or unchanged if there are no subtitles)."""
    data = bytearray(data or open(os.path.join(paths.DISCDIR, 'GRP_ADV.BIN'), 'rb').read())
    r = block()
    if r is None:
        return bytes(data)
    blk, sym = r
    off = EXT - GRP_BASE
    t = os.environ.get('PAT_MOVIETEST')
    if t:       # TEST ONLY (never in a release): the boot opening plays movie t instead
        o = TABLE - GRP_BASE
        data[o:o + 40] = data[o + 40 * int(t):o + 40 * int(t) + 40]
    assert len(data) <= off
    mcard.patch(data, sym)
    for a, (orig, lab) in HOOKS.items():
        o = a - GRP_BASE
        assert struct.unpack_from('<I', data, o)[0] == orig, hex(a)
        struct.pack_into('<I', data, o, 0x0C000000 | (sym[lab] >> 2) & 0x3FFFFFF)
    return bytes(data.ljust(off, b'\0')) + blk


if __name__ == '__main__':
    b = grp_adv()
    print(len(b), 'bytes GRP_ADV.BIN')
