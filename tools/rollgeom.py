"""Measure the staff roll (ROLL_S.STR): where each credit block is, for the English boxes (tools/moviesubs.py).

    python -X utf8 tools/rollgeom.py         (needs Pillow + numpy, ffmpeg; writes script/roll_geom.json)

The roll scrolls 11 pixels every 15 frames (exactly: scroll = (11 * frame - 4500) / 15, 0..3480; moviesubs ROLL).
ffmpeg decodes one picture per 15 movie frames; pictures are stacked by matching (offset per picture), blocks are
runs of rows with text (gaps under 6 pixels joined), then each block's lines and width are measured on the single
picture where it is nearest the middle of the screen (sharp). Roll y = picture offset + row.
Output: {"blocks": [{"lines": [[y0, y1, x0, x1], ...]}, ...]} (y1, x1 exclusive), block numbers as in roll.tsv.
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

OUT = os.path.join(paths.ROOT, 'script', 'roll_geom.json')
INK = 70


def main():
    import numpy as np
    from PIL import Image
    tmp = tempfile.mkdtemp()
    subprocess.run([paths.FFMPEG, '-v', 'error', '-f', 'psxstr', '-i',
                    os.path.join(paths.DISCDIR, 'STR', 'ROLL_S.STR'), '-vf', 'fps=1',
                    os.path.join(tmp, 'r%03d.png')], check=True)
    names = sorted(f for f in os.listdir(tmp) if f.endswith('.png'))
    ims = [np.asarray(Image.open(os.path.join(tmp, f)).convert('L'), float) for f in names]
    off = [0]
    for a, b in zip(ims, ims[1:]):
        if a.max() < 30 and b.max() < 30:
            off.append(off[-1])
            continue
        d = min(range(40), key=lambda d: np.abs(a[d:, :] - b[:224 - d, :]).mean())
        off.append(off[-1] + d)
    ink = np.zeros(off[-1] + 224, bool)
    for im, o in zip(ims, off):
        ink[o + np.where((im > INK).any(1))[0]] = True
    runs, s = [], None
    for y, v in enumerate(list(ink) + [False]):
        if v and s is None:
            s = y
        if not v and s is not None:
            runs.append((s, y))
            s = None
    groups = []
    for a, b in runs:
        if groups and a - groups[-1][1] < 6:
            groups[-1] = (groups[-1][0], b)
        else:
            groups.append((a, b))
    blocks = []
    for a, b in groups:
        k = min(range(len(off)), key=lambda k: abs(off[k] + 112 - (a + b) / 2))
        im = ims[k] > INK
        y0, y1 = max(0, a - off[k] - 6), min(224, b - off[k] + 6)
        lines, s = [], None
        rows = im[y0:y1].any(1)
        for y, v in enumerate(list(rows) + [False]):
            if v and s is None:
                s = y
            if not v and s is not None:
                if lines and y0 + s - lines[-1][1] < 3:
                    lines[-1][1] = y0 + y
                else:
                    lines.append([y0 + s, y0 + y])
                s = None
        out = []
        for p, q in lines:
            cols = np.where(im[p:q].any(0))[0]
            out.append([off[k] + p, off[k] + q, int(cols[0]), int(cols[-1]) + 1])
        blocks.append({'lines': out})
    json.dump({'blocks': blocks}, open(OUT, 'w'), indent=0)
    print(len(blocks), 'blocks ->', OUT)


if __name__ == '__main__':
    main()
