"""Check English script files against the dialogue box.

  python -X utf8 -I tools/fitcheck.py script/en/320.tsv [...]

- only printable ASCII (the 6x12 letters we draw), no tabs inside the text;
- every Japanese message has an English row (missing rows are listed), no unknown IDs;
- lines: the box shows 3 lines of 38 letters; longer messages page by themselves, but a message must not take
  more lines than max(3, the Japanese's own line count).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import insert

JP_LINE = 19      # full-width characters per line in the same box


def jp_lines(text):
    n = 0
    for part in re.sub(r'\{[^}]*\}', '', text).split('|'):
        n += max(1, -(-len(part) // JP_LINE))
    return n


def check(path):
    sid = os.path.basename(path).split('.')[0]
    ja = {}
    jpath = os.path.join(paths.ROOT, 'script', 'ja', sid + '.tsv')
    for line in open(jpath, encoding='utf-8'):
        if line.startswith('#'):
            continue
        p = line.rstrip('\n').split('\t')
        if re.sub(r'\{[^}]*\}', '', p[3]).strip():
            ja[p[0]] = p[3]
    seen = set()
    problems = []
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        mid, _, text = line.partition('\t')
        if mid not in ja:
            problems.append(f'line {n}: unknown or empty-message id {mid}')
            continue
        seen.add(mid)
        bad = sorted(set(c for c in text if not (' ' <= c <= '~')))
        if bad:
            problems.append(f'{mid}: characters not allowed: {"".join(bad)!r}')
        lines = sum(1 for it in insert.wrap(text) if it[0] == 't')
        lim = max(3, jp_lines(ja[mid]))
        if lines > lim:
            problems.append(f'{mid}: {lines} lines (max {lim}): {text}')
    for mid in ja:
        if mid not in seen:
            problems.append(f'{mid}: no English')
    return problems


if __name__ == '__main__':
    total = 0
    for p in sys.argv[1:]:
        pr = check(p)
        total += len(pr)
        for x in pr:
            print(os.path.basename(p), x)
    print(total, 'problems')
