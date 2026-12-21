"""Contact sheet of a capture folder: python -X utf8 tools/sheet.py DIR OUT.png [STEP] [FIRST] [LAST] [COLS]

Shots (t*.png / p*.png / m*.png) sorted by number, every STEP-th from index FIRST to LAST, labelled with the name.
"""
import glob
import os
import re
import sys

from PIL import Image, ImageDraw


def main(d, out, step=4, first=0, last=None, cols=12):
    fs = sorted(glob.glob(os.path.join(d, '*.png')), key=lambda f: int(re.sub(r'\D', '', os.path.basename(f)) or 0))
    fs = [f for f in fs if re.match(r'[tpm]\d+\.png$', os.path.basename(f))][first:last:step]
    W, H = 160, 112
    rows = (len(fs) + cols - 1) // cols
    im = Image.new('RGB', (W * cols, H * max(rows, 1)))
    for k, f in enumerate(fs):
        t = Image.open(f).convert('RGB').resize((W, H))
        ImageDraw.Draw(t).text((2, 2), os.path.basename(f)[:-4], fill=(255, 255, 0))
        im.paste(t, ((k % cols) * W, (k // cols) * H))
    im.save(out)
    print(len(fs), 'shots')


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], *(int(x) if x != '-' else None for x in a[2:]))
