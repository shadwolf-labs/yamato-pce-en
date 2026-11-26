"""Test A: same-length, full-width English in the chapter titles and the chapter 1 briefing/messages.
Proves the patch path (which copy the game reads, checksum, font) before any code changes."""
import sys, os, struct, json
root = sys.argv[1]
d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read()); o = bytes(d)
def fw(s): return ''.join('　' if c == ' ' else chr(ord(c) + 0xFEE0) if '!' <= c <= '~' else c for c in s).encode('cp932')
def put(jp, en, width_chars=None, center=False, all_copies=True):
    jb = jp.encode('cp932'); n = len(jb) // 2
    en = en[:n]; en = en.center(n) if center else en.ljust(n)
    nb = fw(en); assert len(nb) == len(jb)
    k = 0; i = o.find(jb)
    while i >= 0:
        d[i:i+len(jb)] = nb; k += 1
        if not all_copies: break
        i = o.find(jb, i + 1)
    return k
M = json.load(open(os.path.join(root, 'script/script_master.json'), encoding='utf-8'))
TITLES = ['Yamato Launch!', 'Warp Test: 3 Min', 'Fire Wave Motion!', 'Reflex Gun Terror', 'Asteroid Pursuit',
          "Domel's Deadly Trap", 'Rainbow Nebula War', 'Gamilas Homeland', "Dessler's Revenge"]
for t, e in zip(M['titles'], TITLES): put(t['text'], e, center=True)
for jp, en in [('現在の状況を説明します。', 'SITUATION REPORT.'), ('スクリーンパネル　オン！', 'SCREEN PANEL ON!'),
               ('状況は以上の通りです。', 'END OF REPORT.'), ('了解！', 'OK!'),
               ('よし、総員戦闘配備！！', 'ALL HANDS BATTLE!'), ('超大型ミサイルが　　高速で接近中です！！', 'MISSILE!! INCOMING!!'),
               ('索敵範囲に敵がいません。', 'NO ENEMY IN RANGE.'), ('波動エネルギー充填完了！', 'WAVE ENERGY FULL!')]:
    print(en, put(jp, en))
recs = b''.join(struct.pack('<I', s) + bytes(d[s*2048:(s+1)*2048]) for s in range(len(d) // 2048) if d[s*2048:(s+1)*2048] != o[s*2048:(s+1)*2048])
open(os.path.join(root, 'tools/testA.sectors'), 'wb').write(recs); print('sectors', len(recs) // 2052)
