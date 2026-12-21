"""Build a test disc: a NEW copy of the original image with some data changed. The original is only read.

  python -I tools/build_disc.py NAME [--same]      --same: rewrite DATA.DAT unchanged (must equal the original)

As a library:
  build(name, entries={(type, id): bytes}, files={"/GRP_ADV.BIN": bytes}, log=print) -> path of the .cue

DATA.DAT entries (tools/datadat.py):
- an entry that fits in its old span (up to the next entry, 2 KB padded) is written in place;
- a bigger one goes into the EXTENSION area: the free sectors of NULL.DAT (31.7 MB of padding at the end of the
  disc). Its TOC offset then points past the end of DATA.DAT (offset = sectors from DATA.DAT's start * 2048);
  the game reads entries by DATA.DAT start + offset, so the directory never needs to change for that.
- the type-1 size table ($34 + 4 * (id - 1)) gets the new size.
Other files (program, overlays) are written in place if they keep their sector count; a file that grows is
written in the NULL.DAT area too and its directory record (LBA and size, both byte orders) is updated.
Every changed sector gets a correct header, subheader and EDC/ECC (tools/cdsector.py); unchanged sectors are
copied as they are.
"""
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import datadat
from cdsector import fix_form1

SECTOR = 2352


def msf(lba):
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bytes((bcd(a // 4500), bcd(a // 75 % 60), bcd(a % 75), 2))


def make_sector(lba, data, last):
    s = bytearray(SECTOR)
    s[0:12] = b"\x00" + b"\xff" * 10 + b"\x00"
    s[12:16] = msf(lba)
    sub = bytes((1, 0, 0x89 if last else 0x08, 0))
    s[16:24] = sub + sub
    s[24:24 + len(data)] = data
    return fix_form1(s)


class Image:
    def __init__(self, path, write=True):
        if write and os.path.abspath(path) == os.path.abspath(paths.BIN):
            raise SystemExit("refusing to open the original disc for writing")
        self.f = open(path, "r+b" if write else "rb")

    def raw(self, lba):
        self.f.seek(lba * SECTOR)
        return bytearray(self.f.read(SECTOR))

    def put(self, lba, sector):
        self.f.seek(lba * SECTOR)
        self.f.write(sector)

    def user(self, lba):
        return bytes(self.raw(lba)[24:24 + 2048])

    def records(self):
        """{path: (lba, size)} for every file (ISO 9660); self.where[path] = (directory sector, record offset)."""
        out = {}
        self.where = {}
        pvd = self.user(16)
        root = pvd[156:156 + 34]

        def walk(rec, path):
            lba, size = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
            for k in range((size + 2047) // 2048):
                sec = self.user(lba + k)
                pos = 0
                while pos < 2048 and sec[pos]:
                    n = sec[pos]
                    r = sec[pos:pos + n]
                    name = r[33:33 + r[32]]
                    if name not in (b"\x00", b"\x01"):
                        full = path + "/" + name.decode("ascii").split(";")[0]
                        if r[25] & 2:
                            walk(r, full)
                        else:
                            out[full] = (struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0])
                            self.where[full] = (lba + k, pos)
                    pos += n
        walk(root, "")
        return out

    def write_changed(self, lba, new, old):
        """Write file data `new` at lba, rebuilding only the sectors whose 2048 data bytes differ from `old`
        (keeps each sector's original subheader flags)."""
        n = (len(new) + 2047) // 2048
        count = 0
        for k in range(n):
            a, b = new[k * 2048:(k + 1) * 2048], old[k * 2048:(k + 1) * 2048]
            if a == b:
                continue
            s = self.raw(lba + k)
            s[24:24 + 2048] = a.ljust(2048, b"\0")
            self.put(lba + k, fix_form1(s))
            count += 1
        return count


def build(name, entries=None, files=None, log=print, out_name=None):
    out_dir = os.path.join(paths.ROOT, "test_" + name)
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, out_name or f"Patlabor_{name}")
    out_bin = base + ".bin"
    shutil.copyfile(paths.BIN, out_bin)
    os.chmod(out_bin, 0o644)
    open(base + ".cue", "w").write(f'FILE "{os.path.basename(out_bin)}" BINARY\n  TRACK 01 MODE2/2352\n'
                                   f'    INDEX 01 00:00:00\n')
    img = Image(out_bin)
    recs = img.records()
    data_lba, data_size = recs["/DATA.DAT"]
    null_lba, null_size = recs["/NULL.DAT"]
    arc = datadat.Archive()
    old = arc.data
    new = bytearray(old)
    ext = []                                  # (lba, bytes) written in the NULL.DAT area
    cursor = null_lba
    null_end = null_lba + (null_size + 2047) // 2048
    for (t, i), data in sorted((entries or {}).items()):
        k = arc.index[(t, i)]
        o = arc.where[(t, i)]
        span = arc.size[o]
        if len(data) <= span:
            olen = arc.exact_size(t, i)       # keep the original padding bytes after the old end
            new[o:o + max(len(data), olen)] = bytes(data).ljust(olen, b"\0")
            where = "in place"
        else:
            n = (len(data) + 2047) // 2048
            if cursor + n > null_end:
                raise SystemExit(f"no room for entry {t}/{i}")
            ext.append((cursor, bytes(data)))
            struct.pack_into("<I", new, datadat.TOC + 8 * k + 4, (cursor - data_lba) * 2048)
            where = f"moved to sector {cursor}"
            cursor += n
        if t == 1:
            struct.pack_into("<I", new, datadat.SIZES1 + 4 * (i - 1), len(data))
        log(f"DATA.DAT {t}/{i}: {len(data)} bytes {where}")
    n = img.write_changed(data_lba, bytes(new), old)
    log(f"DATA.DAT: {n} sectors rewritten")
    for lba, data in ext:
        nsec = (len(data) + 2047) // 2048
        for k in range(nsec):
            img.put(lba + k, make_sector(lba + k, data[k * 2048:(k + 1) * 2048], k == nsec - 1))
    for path, data in (files or {}).items():
        lba, size = recs[path]
        if (len(data) + 2047) // 2048 > (size + 2047) // 2048:
            # grown file: written in the NULL.DAT area, its directory record (LBA, size) updated
            n = (len(data) + 2047) // 2048
            if cursor + n > null_end:
                raise SystemExit(f"no room for {path}")
            for k in range(n):
                img.put(cursor + k, make_sector(cursor + k, data[k * 2048:(k + 1) * 2048], k == n - 1))
            dl, pos = img.where[path]
            sec = img.raw(dl)
            r = 24 + pos
            struct.pack_into("<I", sec, r + 2, cursor)
            struct.pack_into(">I", sec, r + 6, cursor)
            struct.pack_into("<I", sec, r + 10, len(data))
            struct.pack_into(">I", sec, r + 14, len(data))
            img.put(dl, fix_form1(sec))
            log(f"{path}: {len(data)} bytes moved to sector {cursor}")
            cursor += n
            continue
        if (len(data) + 2047) // 2048 != (size + 2047) // 2048:
            raise SystemExit(f"{path} must keep its sector count")
        oldf = open(os.path.join(paths.DISCDIR, path.lstrip("/")), "rb").read()
        n = img.write_changed(lba, bytes(data).ljust(len(oldf), b"\0") if len(data) < len(oldf) else data, oldf)
        log(f"{path}: {n} sectors rewritten")
    img.f.close()
    return base + ".cue"


if __name__ == "__main__":
    name = sys.argv[1]
    entries = {}
    if "--same" in sys.argv:
        a = datadat.Archive()
        entries = {(t, i): a.get(t, i, exact=True) for t, i, o in a.toc if t == 1}
    print(build(name, entries))
