"""Extract every on-screen Japanese text entry from the Yamato data track.

Observed format (plain Shift-JIS, System Card font):
  entry text ... [00][xx]   terminator (xx usually 04/08; menus use a bare 00 between items)
  ▼[01] / [01]              page / line break inside one message
  lines are padded with full-width spaces to the box width (10 or 12 chars)
An entry is kept if it is valid Shift-JIS from JIS level 1 and looks like Japanese text,
or if it sits in a run of good entries (short menu words)."""
import re, sys, json, collections
def lvl1(b):
    v = b[0] << 8 | b[1]
    return 0x8140 <= v <= 0x84BE or 0x889F <= v <= 0x9872
OKP = set('、。！？ー「」…・．，：▼”“（）％／～＋－〜‥―─『』〔〕々〃○×△□◎→←↑↓★☆♪')
def kana(c): return '぀' <= c <= 'ヿ'
TOK = re.compile(rb'((?:[\x81-\x84\x88-\x98][\x40-\x7e\x80-\xfc])+)')
def entries(d):
    out = []
    for m in TOK.finditer(d):
        b = m.group(1)
        if not all(lvl1(b[i:i+2]) for i in range(0, len(b), 2)): continue
        try: t = b.decode('cp932')
        except UnicodeDecodeError: continue
        core = t.replace('　', '')
        if not core: continue
        nxt = d[m.end()]; prv = d[m.start() - 1]
        k = sum(1 for c in core if kana(c))
        if any(not (kana(c) or '\u4e00' <= c <= '\u9fff' or '\uff10' <= c <= '\uff5a' or c in OKP) for c in core): continue
        strong = len(core) >= 4 and (k / len(core) >= 0.3 or k >= 2)
        delim = nxt in (0, 1)
        out.append(dict(off=m.start(), end=m.end(), text=t, strong=strong, delim=delim, nxt=d[m.end():m.end()+2].hex()))
    # keep strong entries, plus short delimited ones within 64 bytes of a strong neighbour
    keep = []
    for i, e in enumerate(out):
        if e['strong'] and (e['delim'] or len(e['text']) >= 6): keep.append(e); continue
        if e['delim'] and len(e['text'].replace('　', '')) >= 2:
            nb = [out[j] for j in (i - 1, i + 1) if 0 <= j < len(out)]
            if any(n['strong'] and n['delim'] and abs(n['off'] - e['off']) < 96 for n in nb): keep.append(e)
    # merge pieces joined by [01] (page/line break) into one message
    msgs = []
    for e in keep:
        if msgs and msgs[-1]['end'] + 1 == e['off'] and d[msgs[-1]['end']] == 1:
            msgs[-1]['text'] += '{P}' + e['text']; msgs[-1]['end'] = e['end']; msgs[-1]['nxt'] = e['nxt']
        else: msgs.append(dict(e))
    # drop isolated fragments (graphics data that happens to decode): real text comes in clusters
    res = []
    for i, m in enumerate(msgs):
        near = [msgs[j] for j in (i - 1, i + 1) if 0 <= j < len(msgs)]
        if any(abs(n['off'] - m['off']) < 320 for n in near) or len(m['text'].replace('　', '')) >= 12: res.append(m)
    return res
if __name__ == '__main__':
    d = open(sys.argv[1], 'rb').read()
    ms = entries(d)
    uniq = collections.OrderedDict()
    for m in ms: uniq.setdefault(m['text'], []).append((m['off'], m['end'] - m['off']))
    print('messages', len(ms), 'unique', len(uniq), 'chars', sum(len(t.replace('　', '').replace('{P}', '')) for t in uniq))
    json.dump([dict(text=t, locs=l) for t, l in uniq.items()], open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
