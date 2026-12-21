"""DATA.DAT archive (read-only view of work/disc/DATA.DAT).

Header: 'IG' $0001, u32 count (1163), u32 3 (types), then per type {u32 count, u32 record size, u32 offset}:
  type 1: 656 x u32 size at $34 (SIZES1, record = id - 1); type 2: 506 x 12 bytes at $A74; type 3: 1 x 12 at $222C.
TOC at $2238: count x {u16 type, u16 id, u32 byte offset}. Entries start on 2 KB boundaries; the span of an entry
runs to the next entry's offset.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

TOC = 0x2238
SIZES1 = 0x34


class Archive:
    def __init__(self, path=None):
        self.data = open(path or os.path.join(paths.DISCDIR, 'DATA.DAT'), 'rb').read()
        n = struct.unpack_from('<I', self.data, 4)[0]
        self.toc = [struct.unpack_from('<HHI', self.data, TOC + 8 * k) for k in range(n)]
        self.index = {(t, i): k for k, (t, i, o) in enumerate(self.toc)}
        offs = sorted(set(o for t, i, o in self.toc)) + [len(self.data)]
        self.size = {o: offs[k + 1] - o for k, o in enumerate(offs[:-1])}
        self.where = {(t, i): o for t, i, o in self.toc}

    def exact_size(self, t, i):
        if t == 1:
            return struct.unpack_from('<I', self.data, SIZES1 + 4 * (i - 1))[0]
        return self.size[self.where[(t, i)]]

    def get(self, t, i, exact=False):
        o = self.where[(t, i)]
        return self.data[o:o + (self.exact_size(t, i) if exact else self.size[o])]
