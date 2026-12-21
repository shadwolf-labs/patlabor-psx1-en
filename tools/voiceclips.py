"""Voice clips (XA) as the game plays them.

DATA.DAT type-1 229-242 = "XADT" tables: u32 'XADT', u32 count, count x {u16 channel, u16 length (sectors of that
channel), u32 start LBA}. 229-240 = STG00..STG10 + ... (adventure + stage voices), 241 = STG_BTL (battle), 242 =
MUSIC. The player 0x800184B0(id): id & 0x7FFF = index; id bit 15 clear = table at 0x8005AD3C (+16), set = table at
0x8005AD30 (+4). A script message 0x26(portrait, voice, text) plays voice id `voice`.
Script -> table: 317 -> 229, 318/319 -> 230, ... (see SCRIPT_TABLE).

  python -X utf8 -I tools/voiceclips.py list   -> work/voice_clips.tsv (table, index, file, channel, start s, length s, used by)
  python -X utf8 -I tools/voiceclips.py cut    -> work/audio/clips/T_III.wav (from work/audio/stgwav channel files)
"""
import os
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import datadat

XA_FILES = {  # name: (first lba, sectors)  (tools/disc.py list)
    'STG00': (63352, 11108352 // 2048), 'STG01': (68776, 13631488 // 2048), 'STG02': (75432, 16056320 // 2048),
    'STG03': (83272, 11960320 // 2048), 'STG04': (89112, 13893632 // 2048), 'STG05': (95896, 15335424 // 2048),
    'STG06': (103384, 9863168 // 2048), 'STG07': (108200, 8683520 // 2048), 'STG08': (112440, 12058624 // 2048),
    'STG09': (118328, 12812288 // 2048), 'STG10': (124584, 5308416 // 2048), 'STG_BTL': (127176, 17694720 // 2048),
    'STG_OP': (135816, 6651904 // 2048), 'MUSIC': (21560, 85590016 // 2048),
}
SCRIPT_TABLE = {317: 229, 318: 230, 319: 230, 320: 231, 321: 231, 322: 232, 323: 232, 324: 233, 325: 233,
                326: 234, 327: 234, 328: 235, 329: 235, 330: 236, 331: 236, 332: 237, 333: 237, 334: 238,
                335: 238, 336: 239, 339: 239, 340: 240}
SECTOR_S = 4032 / 37800          # one mono 37.8 kHz XA sector
# table -> XA file (matched by length); on the disc the start LBA field is 0: the game fills it in. Within a channel
# the clips follow each other: start = file + 16 x (lengths of the earlier clips of that channel).
TABLE_FILE = {229: 'STG_OP', 230: 'STG00', 231: 'STG01', 232: 'STG02', 233: 'STG03', 234: 'STG04', 235: 'STG05',
              236: 'STG06', 237: 'STG07', 238: 'STG08', 239: 'STG09', 240: 'STG10', 241: 'STG_BTL'}


def tables(arc=None):
    arc = arc or datadat.Archive()
    out = {}
    for t in range(229, 243):
        b = arc.get(1, t, exact=True)
        n = struct.unpack_from('<I', b, 4)[0]
        out[t] = [struct.unpack_from('<HHI', b, 8 + 8 * k) for k in range(n)]
    return out


def which_file(lba):
    for name, (a, n) in XA_FILES.items():
        if a <= lba < a + n:
            return name
    return None


_chan_cache = {}


def channel_index(name, ch, lba):
    """number of sectors of channel ch in file `name` before lba (= position in the channel's wav)."""
    key = name
    if key not in _chan_cache:
        a, n = XA_FILES[name]
        subs = []
        with open(paths.BIN, 'rb') as f:
            for s in range(a, a + n):
                f.seek(s * 2352 + 16)
                subs.append(f.read(4))
        _chan_cache[key] = subs
    subs = _chan_cache[key]
    a = XA_FILES[name][0]
    return sum(1 for s in subs[:lba - a] if s[1] == ch and s[2] & 4)


def used_by():
    import script
    use = {}
    for s, sc in script.load().items():
        for k, c in enumerate(sc.calls):
            if not c or s not in SCRIPT_TABLE:
                continue
            if not any(b >= 0x80 for b in sc.msgs[k]):   # voice-only message (text {5:0}): no text box
                continue
            v = c[1]
            key = (SCRIPT_TABLE[s], v) if v < 0x8000 else ('hi', v & 0x7FFF, SCRIPT_TABLE[s])
            use.setdefault(key, []).append('%d:%d' % (s, k))
    return use


def listing():
    use = used_by()
    rows = []
    for t, ents in tables().items():
        if t == 242:
            continue
        cum = {}
        for i, (ch, ln, lba) in enumerate(ents):
            k = cum.get(ch, 0)
            cum[ch] = k + ln
            rows.append((t, i, TABLE_FILE[t], ch, round(k * SECTOR_S, 3), round(ln * SECTOR_S, 3),
                         ','.join(use.get((t, i), []))))
    path = os.path.join(paths.ROOT, 'work', 'voice_clips.tsv')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('table\tindex\tfile\tchannel\tstart_s\tlength_s\tused_by\n')
        for r in rows:
            f.write('\t'.join(map(str, r)) + '\n')
    print(len(rows), 'clips ->', path)
    return rows


def cut():
    src = os.path.join(paths.ROOT, 'work', 'audio', 'stgwav')
    dst = os.path.join(paths.ROOT, 'work', 'audio', 'clips')
    os.makedirs(dst, exist_ok=True)
    for line in open(os.path.join(paths.ROOT, 'work', 'voice_clips.tsv'), encoding='utf-8').readlines()[1:]:
        t, i, name, ch, st, ln, _ = line.rstrip('\n').split('\t')
        wav = os.path.join(src, '%s_f1c%s.wav' % (name, ch))
        out = os.path.join(dst, '%s_%03d.wav' % (t, int(i)))
        if os.path.exists(out):
            continue
        subprocess.run([paths.FFMPEG, '-v', 'error', '-y', '-ss', st, '-t', ln, '-i', wav, out], check=True)
    print('cut ->', dst)


if __name__ == '__main__':
    {'list': listing, 'cut': cut}[sys.argv[1]]()
