"""Adventure scenario scripts (DATA.DAT type 1, entries 317-342).

File: u32 $14, u32 code start ($14), u32 data start, u32 text start, u32 text length; text is the last section.
Bytecode = 4-byte words; a string operand is the word $FFFF0004 followed by an offset into the text section
(every message has exactly one). The message call is 0x26(portrait, voice, string) ($FFC00003 $26).
Text: NUL-terminated, 2-byte units: Shift-JIS (>= $80) or a control code {code, param}:
  1 set x, 2 colour (param & 3), 3 -, 4 speed?, 5 flag $80, 6 new line, 7 flag $40, 8 speed/wait?, 9 set y,
  10 button icon. A single byte $0B-$7F is skipped by the game (not drawn).
Per script N: character list = entry N + 26 (u32 advance 12, u32 count, u16 codes), glyph sheet = entry N + 52.

  python -X utf8 -I tools/script.py dump     -> script/ja/NNN.tsv (one row per message, for translation)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import datadat

SCRIPTS = [s for s in range(317, 343)]
STR = 0xFFFF0004


class Script:
    def __init__(self, sid, data):
        self.sid = sid
        self.data = bytes(data)
        h = struct.unpack_from('<5I', data, 0)
        self.code0, self.code1, self.text0, self.textlen = h[1], h[2], h[3], h[4]
        self.text = self.data[self.text0:self.text0 + self.textlen]
        self.refs = []          # (word offset of the operand, text offset)
        for w in range(self.code0, self.code1, 4):
            if struct.unpack_from('<I', data, w)[0] == STR:
                self.refs.append((w + 4, struct.unpack_from('<I', data, w + 4)[0]))
        self.msgs = [self.raw(o) for w, o in self.refs]
        self.calls = [self.call(w) for w, o in self.refs]

    def raw(self, o):
        t = self.text
        k = o
        while t[k]:
            k += 2 if (t[k] >= 0x80 or t[k] < 0x0B) else 1
        return t[o:k]

    def call(self, w):
        """(portrait, voice) pushed before the string operand, if this is the usual 0x26 call."""
        W = lambda x: struct.unpack_from('<I', self.data, x)[0]
        if W(w - 20) == 0xFFFF0002 and W(w - 12) == 0xFFFF0002 and W(w + 4) == 0xFFC00003 and W(w + 8) == 0x26:
            return W(w - 16), W(w - 8)
        return None

    def rebuild(self, new_msgs):
        """new_msgs: list of bytes (no terminator), same order as self.refs. Returns the new file."""
        out = bytearray(self.data[:self.text0])
        text = bytearray(self.text[:min(o for w, o in self.refs)] if self.refs else b'')
        for (w, o), m in zip(self.refs, new_msgs):
            while len(text) % 4:
                text.append(0)
            struct.pack_into('<I', out, w, len(text))
            text += m + b'\0'
        while len(text) % 4:
            text.append(0)
        struct.pack_into('<I', out, 16, len(text))
        return bytes(out + text)


def decode(m):
    """bytes -> readable text: Shift-JIS, '\\n' for code 6, {c:p} for other codes, {=xx} for skipped bytes."""
    out = []
    k = 0
    while k < len(m):
        c = m[k]
        if c >= 0x80:
            out.append(m[k:k + 2].decode('cp932', 'replace'))
            k += 2
        elif c < 0x0B:
            out.append('\n' if c == 6 else '{%d:%d}' % (c, m[k + 1]))
            k += 2
        else:
            out.append('{=%02x}' % c)
            k += 1
    return ''.join(out)


def load(arc=None):
    arc = arc or datadat.Archive()
    return {s: Script(s, arc.get(1, s, exact=True)) for s in SCRIPTS}


def dump():
    out = os.path.join(paths.ROOT, 'script', 'ja')
    os.makedirs(out, exist_ok=True)
    total = 0
    for s, sc in load().items():
        if not sc.refs:
            continue
        with open(os.path.join(out, '%d.tsv' % s), 'w', encoding='utf-8') as f:
            f.write('#id\tportrait\tvoice\tjapanese ("|" = new line)\n')
            for k, (m, c) in enumerate(zip(sc.msgs, sc.calls)):
                p, v = c if c else ('', '')
                f.write('%d:%d\t%s\t%s\t%s\n' % (s, k, p, v, decode(m).replace('\n', '|')))
                total += 1
    print(total, 'messages ->', out)


if __name__ == '__main__':
    if sys.argv[1:] == ['dump']:
        dump()
