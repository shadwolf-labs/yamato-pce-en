"""Test B: narrow English font hook + chapter 1 briefing and chapter titles in real English.
English is ASCII, two letters per original full-width cell, written in place (same byte length)."""
import sys, os, struct, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yfont
root = sys.argv[1]
d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read()); o = bytes(d)
n, size = yfont.apply(d); print('glyph call sites hooked', n, 'font+code bytes', size)

def wrap(text, width):
    lines, cur = [], ''
    for w in text.split(' '):
        if cur and len(cur) + 1 + len(w) > width: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w) if cur else w
    lines.append(cur); return lines

def page_bytes(jp_page, en, W):
    """jp_page: original page (str). English laid out in lines of 2W letters, padded to the page's cell count."""
    cells = len(jp_page); lines = wrap(en, 2 * W)
    s = ''.join(l.ljust(2 * W) for l in lines[:-1]) + lines[-1]
    assert len(s) <= 2 * cells, (en, len(s), 2 * cells)
    return s.ljust(2 * cells).encode('ascii')

def put_msg(jp, pages_en, W=12):
    jb = jp.replace('{P}', '\x01').encode('cp932') if '{P}' not in jp else None
    pages = jp.split('{P}')
    raw = b'\x01'.join(p.encode('cp932') for p in pages)
    new = b'\x01'.join(page_bytes(p, e, W) for p, e in zip(pages, pages_en))
    assert len(new) == len(raw) and len(pages) == len(pages_en)
    k = 0; i = o.find(raw)
    while i >= 0: d[i:i+len(raw)] = new; k += 1; i = o.find(raw, i + 1)
    assert k, jp
    return k

M = json.load(open(os.path.join(root, 'script/script_master.json'), encoding='utf-8'))
TITLES = ["Episode 1: Yamato, Launch!", "Episode 2: Warp Test in 3 Min.", "Episode 3: Fire the Wave Gun!",
          "Ep. 4: Dread Reflection Cannon", "Episode 5: Asteroid Belt Chase", "Ep. 6: Domel's Deadly Trap",
          "Ep. 7: Battle of Rainbow Nebula", "Ep. 8: Battle for Gamilas", "Episode 9: Dessler Strikes Back"]
for t, e in zip(M['titles'], TITLES):
    raw = t['text'].encode('cp932'); new = e.center(32).encode('ascii'); assert len(new) == len(raw), e
    i = o.find(raw); d[i:i+len(raw)] = new
MSGS = {
 '現在の状況を説明します。{P}スクリーンパネル　オン！{P}現在のヤマトの位置はこの地点になります。　　　　{P}ミサイルはここからヤマトに迫ってきています！！　{P}状況は以上の通りです。　':
   ["Here is our situation.", "Main screen on!", "This is the Yamato's current position.",
    "The missile is closing on the Yamato from here!", "That is all."],
 '兵器の照準装置の調整が　まだ終わっていません。　{P}そのため、長距離攻撃の　命中率が落ちています。　{P}ミサイルを撃破するには、充分に引きつけてから　　{P}攻撃しなくてはなりません{P}いいか、古代。　　　　　オレが合図するまで　　　{P}攻撃するんじゃないぞ！　':
   ["Weapon targeting systems are not yet calibrated.", "Long-range accuracy is reduced as a result.",
    "To destroy the missile, let it get close first,", "and only then attack.",
    "Listen, Kodai. Wait for my signal.", "Don't fire until then!"],
 '了解！　　　　　　　　　': ["Roger!"],
 'よし、総員戦闘配備！！　': ["All hands, battle ready!"],
}
for jp, en in MSGS.items(): print(put_msg(jp, en), en[0])
recs = b''.join(struct.pack('<I', s) + bytes(d[s*2048:(s+1)*2048]) for s in range(len(d) // 2048) if d[s*2048:(s+1)*2048] != o[s*2048:(s+1)*2048])
open(os.path.join(root, 'tools/testB.sectors'), 'wb').write(recs); print('sectors', len(recs) // 2052)
