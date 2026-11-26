# -*- coding: utf-8 -*-
"""Non-dialogue text: crew name labels, BGM/movie menu, chapter titles, ending credits.
Credits keep the real people's names in Japanese (their readings are not certain from the
kanji alone); roles and character names are in English."""
import struct, os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yfont

def fw_cells(s): return len(s)
def put_all(d, o, raw, new, problems, tag):
    assert len(new) == len(raw), (tag, len(new), len(raw))
    i = o.find(raw); k = 0
    while i >= 0: d[i:i+len(raw)] = new; k += 1; i = o.find(raw, i + 1)
    if not k: problems.append((tag, 'not found'))
    return k

def mixed(ascii_part, jp_tail, total_cells):
    """ASCII text in the first cells, then the original Japanese tail (cells)."""
    a = ascii_part.encode('ascii'); t = jp_tail.encode('cp932')
    assert len(a) % 2 == 0
    return (a + t)

# ---------------- crew name labels ----------------
NAMES_JP = ['古代', '島', '真田', '太田', '森', '徳川', '相原', '南部', 'アナライザー']
NAMES_EN = ['Kodai ', 'Shima ', 'Sanada', 'Ota ', 'Mori', 'Tokugawa', 'Aihara', 'Nambu ', 'Analyzer']
RESIDENT = {'Tokugawa', 'Analyzer'}          # stored in the resident program after the font

def names(d, o, problems, res_addr):
    """res_addr: CPU address of free resident space (bank $87) for the names that do not fit."""
    block = b''.join(n.encode('cp932') + b'\0' for n in NAMES_JP)
    starts = []; p = 0
    for n in NAMES_JP: starts.append(p); p += len(n.encode('cp932')) + 1
    # new in-place block + resident block
    newblk = b''; newoff = {}; res = b''; resoff = {}
    for n in NAMES_EN:
        b = n.encode('ascii') + b'\0'
        if n in RESIDENT: resoff[n] = len(res); res += b
        else: newoff[n] = len(newblk); newblk += b
    assert len(newblk) <= len(block)
    newblk = newblk.ljust(len(block), b'\0')
    ro = res_addr + yfont.RES_OFF
    assert all(x == 0xFF for x in d[ro:ro + len(res)]), 'resident space'
    d[ro:ro + len(res)] = res
    copies = 0
    for m in re.finditer(re.escape(block), o):
        h = m.start()
        # pointer table: find the word sequence V, V+5, V+8, ... just before the names
        win = o[h - 40:h]; found = None
        for q in range(0, len(win) - 17):
            w = [win[q + 2*i] | win[q + 2*i + 1] << 8 for i in range(9)]
            if all(w[i] - w[0] == starts[i] for i in range(9)): found = (q, w[0]); break
        if not found: problems.append(('names: no pointer table', h // 2048)); continue
        q, V = found
        for i in range(0, 40, 2):           # remap every word in the window that points at a name
            a = h - 40 + i; w = o[a] | o[a + 1] << 8
            if V <= w < V + len(block) and (w - V) in starts:
                n = NAMES_EN[starts.index(w - V)]
                t = (res_addr + resoff[n]) if n in RESIDENT else (V + newoff[n])
                d[a] = t & 0xFF; d[a + 1] = t >> 8
        d[h:h + len(block)] = newblk; copies += 1
    return copies, len(res)

# ---------------- label sprite layouts ----------------
# The bridge name label is a metasprite chosen per crew member from three layouts that sit together:
# 1 sprite (島/森), 2 sprites (most names), 6 sprites (アナライザー) = 78 bytes, with a 9-word pointer
# table right before them. Each sprite shows one cell (two narrow letters). We rewrite the 78 bytes
# as 3-, 2- and 4-sprite layouts centred on the same point and repoint every crew member.
def _meta(n, start):
    out = bytes([n, 0])
    for i in range(n):
        x = 0x30 - 8 * n + 16 * i
        out += bytes([0x40, 0, x, 0, 0x46 + 2 * i, 0, 0x81, 0])
    return out
OLD_META = bytes.fromhex('01004000280046008100' '020040002300460081004000330048008100' '0600'
    '40000800460081004000180048008100400028004a008100400038004c008100400046004e0081004000560050008100')
def labels(d, o, problems):
    m3, m2, m4 = _meta(3, 0), _meta(2, 0), _meta(4, 0)
    new = m3 + m2 + m4; assert len(new) == len(OLD_META)
    cells = [(len(n.strip()) + 1) // 2 for n in NAMES_EN]
    k = 0
    for m in re.finditer(re.escape(OLD_META), o):
        h = m.start(); t = h - 18
        w = [o[t + 2*i] | o[t + 2*i + 1] << 8 for i in range(9)]
        A1 = w[1]; A2 = A1 + 10
        if [x - A1 for x in w] != [10, 0, 10, 10, 0, 10, 10, 10, 28]: problems.append(('label table', h // 2048)); continue
        addr = {3: A1, 2: A1 + len(m3), 4: A1 + len(m3) + len(m2)}
        for i, c in enumerate(cells):
            v = addr[c]; d[t + 2*i] = v & 0xFF; d[t + 2*i + 1] = v >> 8
        d[h:h + len(new)] = new; k += 1
    return k

# ---------------- BGM / movie menu ----------------
# each panel is two rows of 8 letters (the Japanese wraps 4 + 4 full-width characters): (top row, bottom row)
MENU = {'ＢＧＭ　セレクト': ('BGM', 'Select'), 'ＢＧＭセレクト': ('BGM', 'Select'), 'ヤマトの　テーマ': ('Yamato', 'Theme'),
        'ブラックタイガー': ('Black', 'Tiger'), '敵宇宙船　の出撃': ('Enemy', 'Sortie'), '艦隊集結　　　　': ('Fleet', 'Assembly'),
        'ＢＧＭ　　ＯＦＦ': ('BGM', 'Off'), 'ヤマト　被弾映像': ('Damage', 'Movies'), '　ヤマト被弾映像': ('Damage', 'Movies'),
        '映像を　　見る　': ('Movies', 'On'), '映像を　　見ない': ('Movies', 'Off'), '艦載機　戦闘映像': ('Fighter', 'Movies'),
        '　艦載機戦闘映像': ('Fighter', 'Movies')}
def menus(d, o, problems, master):
    n = 0
    for x in master['menus']:
        jp = x['text']; top, bot = MENU[jp]; raw = jp.encode('cp932'); en = top.center(8) + bot.center(len(raw) - 8)
        off = x['locs'][0][0]
        new = en.ljust(len(raw)).encode('ascii'); assert len(new) == len(raw), en
        # menu items are short and repeat across copies: replace only inside each menu block
        k = 0; key = o[off - 0:off + len(raw)]
        for m in re.finditer(re.escape(raw + b'\0'), o):
            # only within 200 bytes of a BGM menu header
            if any(abs(m.start() - h) < 200 for h in HEADERS): d[m.start():m.start()+len(raw)] = new; k += 1
        n += k
    return n
HEADERS = []

# ---------------- chapter titles (16 cells, centred) ----------------
TITLES = ["Ep.1 Yamato, Launch!", "Ep.2 Warp Test: 3 Minutes to Go", "Ep.3 Fire the Wave-Motion Gun!",
          "Ep.4 The Dreaded Reflex Cannon", "Ep.5 Pursuit: Asteroid Belt", "Ep.6 Domel's Terrifying Trap",
          "Ep.7 Battle at Rainbow Nebula", "Ep.8 Decisive Battle on Gamilas", "Ep.9 Dessler's Counterattack"]

# ---------------- credits (16 cells = 32 letters per row) ----------------
# Names from MobyGames' TurboGrafx CD credits for this game (cast, main staff); the rest (cooperation list,
# a few staff) romanized by their usual readings. The game's own typos (大林才史, 伊武雅刀, 仲村秀夫) follow
# the actors' real names.
# Layout (user: "the lines are all over the place"): names left-aligned in one column per section instead of
# right-aligned against the edge. Cast: role from column 0, name from column 15 (names up to 17 letters);
# staff: role from column 0, name from column 13 (up to 19). A name too long for one row wraps onto the next row
# (the original's next row is shown with no gap there: 録音 / スタジオ, 監修 / コーポレーション).
def _row(role, name, col):
    t = role.ljust(col) + name
    assert len(role) < col and len(t) <= 32, (role, name)
    return t.ljust(32)
LC = lambda role, name: _row(role, name, 15)
L = lambda role, name: _row(role, name, 13)
C = lambda t: t.center(32)
CREDITS_EN = [C('CAST'),
 LC('Juzo Okita', 'Goro Naya'), LC('Susumu Kodai', 'Kei Tomiyama'), LC('Daisuke Shima', 'Shusei Nakamura'),
 LC('Yuki Mori', 'Yoko Asagami'), LC('Shiro Sanada', 'Takeshi Aono'), LC('H. Tokugawa', 'Ichiro Nagai'),
 LC('Sakezo Sado', 'Ichiro Nagai'), LC('Analyzer', 'Kenichi Ogata'), LC('Kenjiro Ota', 'Yoshito Yasuhara'),
 LC('Yasuo Nambu', 'Keisuke Yamashita'), LC('Saburo Kato', 'Keaton Yamada'), LC('Schulz', 'Takeshi Obayashi'),
 LC('Gantz', 'Kenichi Ogata'), LC('Hiss', 'Keisuke Yamashita'), LC('Domel', 'Osamu Kobayashi'),
 LC('Dessler', 'Masato Ibu'), LC('Narrator', 'Ichiro Nagai'),
 C('STAFF'),
 L('Dev./Dir.', 'Kunihiko Shimizu'), L('', 'Junichi Kawai'),
 L('Art Director', 'Minoru Esaki'),
 L('Art', 'Muneshige Ikeshita'), L('', 'Toshihiro Uchibori'), L('', 'Takashi Araki'),
 L('Music', 'Taro Hara'), L('', 'Satoru Miyazaki'), L('', 'Hiroshi Nakamura'), L('', 'Masashi Shimizu'),
 L('Recording', 'Avaco Creative'), L('', 'Studio'),      # shown on consecutive rows in the game's scroll
 L('', 'Shohei Hayashi'), L('', 'Yukio Abe'), L('', 'Yasushi Nagura'), L('', 'Megumi Otsubo'),
 L('Sound FX', 'Mitsuru Kashiwabara'), L('', 'Eiichi Miyauchi'),
 L('Scenario', 'Tokuji Komine'), L('Storyboards', 'Minoru Esaki'),
 L('Thanks', 'Yoshinobu Nishizaki'), L('', 'Yasuhito Yamaki'), L('', 'Hiromi Chiba'), L('', 'Yasunori Honda'),
 L('', 'Kazuo Kogure'), L('', 'Mikio Ishigami'), L('', 'Kazumasa Ogata'), L('', 'Makoto Asanuma'),
 L('', 'Naoki Okubo'), L('', 'Kazuyuki Kumagai'), L('', 'Kazunori Iida'), L('', 'Hiroya Niwayama'),
 L('', 'Hideaki Sasazawa'), L('', 'Masako Okubo'), L('', 'Noritoshi Kubo'), L('', 'Junichi Aratake'),
 L('', 'Masaaki Kudo'), L('', 'Hiroyuki Hayashi'),
 L('Supervision', 'West Cape'), L('', 'Corporation'),
 L('Director', 'Tokuji Komine'), C('Produced by'), C('HUMAN Corporation')]
def credits_rows(master):
    rows = []
    assert len(CREDITS_EN) == len(master['credits']), len(CREDITS_EN)
    for x, en in zip(master['credits'], CREDITS_EN):
        raw = x['text'].encode('cp932'); new = en.encode('ascii')
        assert len(new) == len(raw) == 32, (en, len(new))
        rows.append((x['locs'][0][0], raw, new))
    return rows

def apply(d, o, root, problems, res_addr):
    master = json.load(open(os.path.join(root, 'script/script_master.json'), encoding='utf-8'))
    out = {}
    out['name copies'], used = names(d, o, problems, res_addr)
    out['label layouts'] = labels(d, o, problems)
    HEADERS[:] = [m.start() for k in ('ＢＧＭ　セレクト', 'ＢＧＭセレクト') for m in re.finditer(re.escape(k.encode('cp932')), o)]
    out['menu items'] = menus(d, o, problems, master)
    t = 0
    for x, e in zip(master['titles'], TITLES):
        raw = x['text'].encode('cp932'); new = e.center(32).encode('ascii'); assert len(new) == len(raw), e
        t += put_all(d, o, raw, new, problems, 'title')
    out['titles'] = t
    c = 0
    for off, raw, new in credits_rows(master): assert o[off:off+len(raw)] == raw; d[off:off+len(raw)] = new; c += 1
    out['credit rows'] = c
    # the scroll's line table (224 words before the blank row that precedes the first credit row: a row address or
    # $7508 = blank line). The game shows 宮内 (row 36) before 効果 柏原 (row 35); put Sound FX first, then him
    r0 = master['credits'][0]['locs'][0][0]; tb = r0 - 33 - 448
    W = list(struct.unpack('<224H', bytes(o[tb:tb + 448])))
    a35, a36 = 0x7529 + 35 * 33, 0x7529 + 36 * 33
    assert W.count(a35) == 1 and W.count(a36) == 1 and W.index(a36) < W.index(a35)
    i36, i35 = W.index(a36), W.index(a35); assert i35 == i36 + 4 and W[i35 + 1] == W[i35 + 2] == 0x7508
    W[i36] = W[i35] = 0x7508; W[i35 - 1] = a35; W[i35 + 1] = a36     # [34] . . . . [35] . [36] . . . [39]
    d[tb:tb + 448] = struct.pack('<224H', *W)
    return out, used
