"""Survey every plausible Shift-JIS string on the data track; write unique strings with their sectors."""
import re, sys, collections
d = open(sys.argv[1], 'rb').read()
KANA = lambda c: '぀' <= c <= 'ヿ' or c in '、。！？ー「」　…・'
pat = re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+')
seen = collections.OrderedDict()
for m in pat.finditer(d):
    try: t = m.group().decode('cp932')
    except UnicodeDecodeError: continue
    if len(t) < 2: continue
    k = sum(1 for c in t if KANA(c))
    if not (k / len(t) >= 0.5 or (len(t) >= 6 and k >= 2)): continue
    seen.setdefault(t, []).append(m.start() // 2048)
with open(sys.argv[2], 'w', encoding='utf-8') as f:
    for t, secs in seen.items(): f.write('%d\t%s\t%s\n' % (len(secs), ','.join(map(str, sorted(set(secs))[:6])), t))
print('unique strings', len(seen), 'unique chars', sum(len(t) for t in seen))
