"""Guess the text-box width (in full-width cells) of each message from its space padding.
Boxes seen in game: 12 wide (bridge/briefing/centre messages), 10 wide (side box with a face:
advice, analysis reports, analyzer, comms), 16 wide (game-over screen, lines with ”...”).
Every internal run of 2+ padding spaces either ends a line or centres the next line, so it must
touch a line boundary (some k*W in [start, end]); single spaces at a boundary are extra evidence."""
import re
def runs(page):
    for m in re.finditer('　+', page):
        if m.start() == 0 or m.end() == len(page): continue
        yield m.start(), m.end()
def touch(s, e, W): return any(s <= k * W <= e for k in range(1, e // W + 1))
def width(text, cands=(12, 10)):
    if '”' in text: return 16, True, []
    if text.startswith('　' * 10) and not text.startswith('　' * 11): return 10, True, []
    pages = [p.replace('▼', '　') for p in text.split('{P}')]
    res = []
    for W in cands:
        bad = sum(1 for p in pages for s, e in runs(p) if e - s >= 2 and not touch(s, e, W))
        good = sum(1 for p in pages for s, e in runs(p) if touch(s, e, W))
        res.append((bad, -good, cands.index(W), W))
    res.sort()
    return res[0][3], res[0][0] == 0, res
if __name__ == '__main__':
    import json, collections, sys
    m = json.load(open(sys.argv[1], encoding='utf-8'))
    c = collections.Counter()
    for i, x in enumerate(m['messages']):
        W, sure, res = width(x['text']); c[(W, sure)] += 1
        if len(sys.argv) > 2: print(i, W, '' if sure else '?', x['text'][:50])
    print(c)
