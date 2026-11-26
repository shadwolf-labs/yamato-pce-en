"""Filter the string survey to real script lines and group them by the disc region they live in."""
import sys, collections
def lvl1(c):
    try: b = c.encode('cp932')
    except: return False
    if len(b) != 2: return False
    v = b[0] << 8 | b[1]
    return 0x8140 <= v <= 0x84BE or 0x889F <= v <= 0x9872
KANA = lambda c: '぀' <= c <= 'ヿ'
rows = []
for ln in open(sys.argv[1], encoding='utf-8'):
    n, secs, t = ln.rstrip('\n').split('\t')
    core = t.replace('　', '')
    if len(core) < 2 or not all(lvl1(c) for c in t): continue
    k = sum(1 for c in core if KANA(c))
    if k / len(core) < 0.3 and not (len(core) >= 4 and k >= 2): continue
    rows.append((int(n), [int(s) for s in secs.split(',')], t))
chars = sum(len(t.replace('　', '')) for _, _, t in rows)
print('script-like unique strings', len(rows), 'chars (no padding)', chars)
reg = collections.Counter()
for n, s, t in rows: reg[s[0] // 500 * 500] += len(t.replace('　', ''))
print(sorted(reg.items()))
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join('%d\t%s\t%s' % (n, s[0], t) for n, s, t in rows))
