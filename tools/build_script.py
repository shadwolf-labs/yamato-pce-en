"""Lay the English script into the game's text boxes and patch every copy on the data track.
English is ASCII, two letters per full-width cell (see yfont.py); each page keeps its original
byte length, so nothing moves. Prints every page that does not fit.
usage: build_script.py <project folder> [test name]  -> tools/test<name>.sectors"""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s23captions, theend, daycaptions, yfont, layout, extras, titlecards, subs, titlelogo, caption, introcredits, intrologo, introfold, bearing, titlecredit, mapcaption, endtext, warntext, cockpit, numfix, translations as TR

def wrap(text, width):
    lines, cur = [], ''
    for w in text.split():
        while len(w) > width: 
            if cur: lines.append(cur); cur = ''
            lines.append(w[:width]); w = w[width:]
        if cur and len(cur) + 1 + len(w) > width: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w) if cur else w
    lines.append(cur); return lines

def lay_page(jp, en, W, problems, tag):
    """'|' forces a line break. A Japanese page that starts with a whole blank line keeps it.
    A one-line page whose Japanese starts with spaces is centred."""
    cells = len(jp); L = 2 * W
    lines = []
    for part in en.strip().split('|'): lines += wrap(part.strip(), L)
    if jp.startswith('　' * W): lines = [''] + lines
    if len(lines) == 1 and jp.startswith('　') and len(lines[0]) < min(L, 2 * cells):
        lines = [lines[0].center(min(L, 2 * cells)).rstrip()]
    s = ''.join(l.ljust(L) for l in lines[:-1]) + lines[-1]
    if W == 12 and len(lines) >= 2 and len(lines[-1]) > L - 2: problems.append((tag, 'last line hits the arrow', lines))
    if len(s) > 2 * cells: problems.append((tag, f'too long by {len(s) - 2*cells}', lines)); s = s[:2 * cells]
    return s.ljust(2 * cells).encode('ascii')

def fixed_page(jp, en, problems, tag):
    out = b''
    for ch in en: out += ch.encode('cp932') if ord(ch) > 0x7F else ch.encode('ascii')
    jb = jp.encode('cp932')
    for i in range(0, len(jb), 2):
        if tag not in TR.MOVED and jb[i:i+2] == '？'.encode('cp932') and out[i:i+2] != jb[i:i+2]:
            problems.append((tag, f'placeholder moved at byte {i}', en))
    if len(out) > len(jb): problems.append((tag, f'too long by {len(out)-len(jb)}', en)); out = out[:len(jb)]
    return out.ljust(len(jb), b' ')

def messages(root, problems):
    M = json.load(open(os.path.join(root, 'script/script_master.json'), encoding='utf-8'))['messages']
    out = []
    for i, m in enumerate(M):
        W = TR.W_OVERRIDE.get(i) or layout.width(m['text'])[0]
        pages = m['text'].split('{P}')
        raw = b'\x01'.join(p.encode('cp932') for p in pages)
        if i in TR.FIXED: new = b'\x01'.join(fixed_page(p, e, problems, i) for p, e in zip(pages, TR.FIXED[i]))
        else:
            en = TR.T[i]
            if len(en) != len(pages): problems.append((i, 'page count', len(en), len(pages))); continue
            new = b'\x01'.join(lay_page(p, e, W, problems, (i, n, W)) for n, (p, e) in enumerate(zip(pages, en)))
        assert len(new) == len(raw), i
        out.append((raw, new))
    return out

def patch(root, d, o, problems):
    n = 0
    for raw, new in messages(root, problems):
        i = o.find(raw); k = 0
        while i >= 0: d[i:i+len(raw)] = new; k += 1; i = o.find(raw, i + 1)
        if not k: problems.append(('not found', raw[:20]))
        n += k
    return n

if __name__ == '__main__':
    root = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else None
    d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read()); o = bytes(d)
    problems = []
    hooks, size = yfont.apply(d)
    n = patch(root, d, o, problems)
    ex, used = extras.apply(d, o, root, problems, yfont.ORG + size)
    ex['title cards'] = titlecards.apply(d, o)
    ex['title logo px'] = titlelogo.apply(d); ex['caption'] = caption.apply(d)[0]
    ex['intro credits'] = introcredits.apply(d)[0]; ex['intro logo'] = intrologo.apply(d); ex['intro fold'] = introfold.apply(d); ex['bearing'] = bearing.apply(d); ex['title credit'] = titlecredit.apply(d); ex['map labels'] = mapcaption.apply(d); ex['end card'] = endtext.apply(d); ex['warning cells'] = warntext.apply(d); ex['cockpit'] = cockpit.apply(d); ex['energy'] = cockpit.energy(d); ex['damage'] = cockpit.damage(d); ex['s23 captions'] = s23captions.apply(d); ex['day captions'] = daycaptions.apply(d); ex['number routine'] = numfix.apply(d); ex['the end'] = theend.apply(d)
    sd, sf = subs.apply(d, root) if not os.environ.get("NOSUBS") else ([], []); ex["subtitled scenes"] = len(sd)
    for f in sf: problems.append(('subtitles', f))
    print('font hooks', hooks, '| message copies patched', n, '|', ex, '| resident bytes used', size + used, 'of', yfont.LIMIT - yfont.ORG, '| problems', len(problems))
    for p in problems: print(' ', p)
    if name:
        recs = b''.join(struct.pack('<I', s) + bytes(d[s*2048:(s+1)*2048]) for s in range(len(d) // 2048) if d[s*2048:(s+1)*2048] != o[s*2048:(s+1)*2048])
        open(os.path.join(root, f'tools/test{name}.sectors'), 'wb').write(recs); print('sectors', len(recs) // 2052)
