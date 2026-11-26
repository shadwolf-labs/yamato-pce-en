"""English cockpit monitor labels (pictures, not text).
Fighter monitor (Nambu): BG tile set decoded by list command 1 ("04 0F ... 01 00 70 5B A1 04 00") into VRAM
$7000, 256 tiles, from bank +$0F $A15B of each gameplay program (15 identical copies). The monitor's BAT is
fixed; the label tiles (see LEFT/RIGHT) are shared between labels in places (第/編隊 and the 命令 tops), so
the English keeps the same sharing: text sits in tile rows 1-2 only (caps, font row 3 -> y 8), the shared
'#' and 'WING' are identical in all three left labels, and label 1's column 4 stays blank (tile $700).
Text colour 1 on 0, like the Japanese."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tilerle as T, narrowfont as NF

PROGS = [2584, 5532, 8101, 8760, 12088, 12747, 14509, 16563, 17222, 21950, 22705, 23460, 24215, 24970, 29329, 30084, 33841]
OFF = 0x0F * 0x2000 + 0x15B          # bank +$0F, $A15B
YOFS = 5                             # font row r -> label y r + YOFS (caps at y 8-16 of 24)

# BAT of the fighter monitor (tile numbers, rows of 8 per label: 3 tile rows each)
LEFT = [[[0x711,0x712,0x713,0x700,0x714,0x715,0x716,0x717], [0x71d,0x71e,0x71f,0x700,0x720,0x721,0x722,0x723], [0x72b,0x72c,0x72d,0x72e,0x72f,0x730,0x731,0x732]],
        [[0x711,0x712,0x73a,0x73b,0x714,0x715,0x716,0x717], [0x71d,0x71e,0x741,0x742,0x720,0x721,0x722,0x723], [0x72b,0x72c,0x74b,0x74c,0x72f,0x730,0x731,0x732]],
        [[0x711,0x712,0x73a,0x73b,0x714,0x715,0x716,0x717], [0x71d,0x71e,0x75d,0x75e,0x720,0x721,0x722,0x723], [0x72b,0x72c,0x767,0x768,0x72f,0x730,0x731,0x732]]]
RIGHT = [[[0x783,0x784,0x785,0x786,0x787,0x788,0x787,0x788], list(range(0x78e, 0x796)), list(range(0x79b, 0x7a3))],
         [[0x7a6,0x7a7,0x7a8,0x7a9,0x7aa,0x7ab,0x7aa,0x7ab], list(range(0x7b1, 0x7b9)), list(range(0x7bf, 0x7c7))],
         [list(range(0x7cd, 0x7d5)), list(range(0x7db, 0x7e3)), list(range(0x7e9, 0x7f1))]]
LEFT_TEXT = [' #1 WING', ' #2 WING', ' #3 WING']
RIGHT_TEXT = [' LAUNCH ', ' RECALL ', 'RETARGET']

def glyphs():
    f, _ = NF.font_bytes(); g = {' ': [0] * 16}
    for c in range(NF.FIRST, NF.LAST + 1):
        rows = [0] * 16
        for r in range(NF.NROWS): rows[NF.ROW0 + r] = f[(c - NF.FIRST) * NF.NROWS + r]
        g[chr(c)] = rows
    return g

def label_bitmap(text, g):
    assert len(text) == 8, text
    px = [[0] * 64 for _ in range(24)]
    for i, ch in enumerate(text):
        for r in range(16):
            v = g[ch][r]; y = r + YOFS
            for x in range(8):
                if v >> (7 - x) & 1:
                    assert 0 <= y < 24; px[y][8 * i + x] = 1
    return px

def set_tile(words, t, pix):
    base = t * 16
    for y in range(8):
        w0 = w1 = 0
        for x in range(8):
            c = pix[y][x]; b = 7 - x
            w0 |= (c & 1) << b | (c >> 1 & 1) << (8 + b)
            w1 |= (c >> 2 & 1) << b | (c >> 3 & 1) << (8 + b)
        words[base + y] = w0; words[base + 8 + y] = w1

def apply(d):
    g = glyphs()
    o = PROGS[0] * 2048 + OFF
    words, n = T.decode(d, o, 0)
    orig = bytes(d[o:o + n])
    for P in PROGS: assert bytes(d[P * 2048 + OFF:P * 2048 + OFF + n]) == orig, P
    want = {}
    # left labels: colour 1 (each label row has its own palette); right labels: colours 1, 2, 3 (one palette,
    # the game sets each command's colour to show white / green / blue)
    for labels, texts, colours in ((LEFT, LEFT_TEXT, (1, 1, 1)), (RIGHT, RIGHT_TEXT, (1, 2, 3))):
        for bat, text, col in zip(labels, texts, colours):
            px = [[v * col for v in row] for row in label_bitmap(text, g)]
            for ty in range(3):
                for tx in range(8):
                    t = bat[ty][tx]
                    tile = [row[8 * tx:8 * tx + 8] for row in px[8 * ty:8 * ty + 8]]
                    if t in want: assert want[t] == tile, ('shared tile differs', hex(t), text)
                    else: want[t] = tile
    assert not any(any(r) for r in want[0x700])
    for t, tile in want.items():
        if t != 0x700: set_tile(words, t - 0x700, tile)
    new = T.encode(words, 256)
    assert T.decode(new, 0, 0)[0] == words
    assert len(new) <= n, ('fighter tiles grew', len(new), n)
    new = new + bytes(n - len(new))
    for P in PROGS: d[P * 2048 + OFF:P * 2048 + OFF + n] = new
    return len(PROGS), len(new.rstrip(b'\0')), n

# ---------------- energy monitor (Tokugawa): 充填中 / 充填停止 / 充填完了 ----------------
# Sprite cells: set decoded by list command 2 into VRAM $6000 (cells $180-$1BF) from bank +$0E $B601 (all 15
# programs identical); the radar set follows it directly, so the re-encoded set must not grow.
# Word lists: count, 0, then (y, x, pattern*2, attr) per sprite; the three lists sit one after another.
import struct, sprrle
EN_OFF = 0x0E * 0x2000 + 0x1601
EN_WORDS = [['CHARGING'], ['CHARGE', 'STOPPED'], ['FULLY', 'CHARGED']]
EN_Y1, EN_Y2 = 0x2A, 0x36           # two lines (one line: 0x30, the Japanese row)

def cell_pixels(text2, g, yofs=2):
    """16x16 cell with two narrow letters, plane 0 (colour 1)."""
    rows = [0] * 16
    for i, ch in enumerate(text2):
        for r in range(16):
            y = r + yofs
            if 0 <= y < 16 and g[ch][r]: rows[y] |= g[ch][r] << (8 - 8 * i)
    return rows

def energy(d):
    g = glyphs()
    base = PROGS[0] * 2048 + EN_OFF
    words, n = sprrle.decode(d, base, 64)
    for P in PROGS: assert bytes(d[P * 2048 + EN_OFF:P * 2048 + EN_OFF + n]) == bytes(d[base:base + n]), P
    # cells: pairs for 32-wide sprites start on even cells
    cells = {}
    free = set(range(23, 31)) | set(range(32, 64))   # cell 31 is the target marker; 0-22 are other graphics
    def alloc(chunks):                         # chunks of 2 letters -> consecutive free cells (even start if >1)
        key = tuple(chunks)
        if key in cells: return cells[key]
        c = min(x for x in free if all(x + i in free for i in range(len(chunks))) and (len(chunks) == 1 or x % 2 == 0))
        for i in range(len(chunks)): free.discard(c + i)
        cells[key] = c
        for i, ch in enumerate(chunks):
            for p in range(4):
                for k in range(16): words[(c + i) * 64 + p * 16 + k] = 0
            px = cell_pixels(ch, g)
            for k in range(16): words[(c + i) * 64 + k] = px[k]
        return c
    old31 = words[31 * 64:32 * 64]
    for ci in range(24, 31):                   # clear the kanji
        for k in range(64): words[ci * 64 + k] = 0
    lists = []
    for lines in EN_WORDS:
        ys = [0x30] if len(lines) == 1 else [EN_Y1, EN_Y2]
        ents = []
        for line, y in zip(lines, ys):
            s = line if len(line) % 2 == 0 else line + ' '
            ch = [s[i:i + 2] for i in range(0, len(s), 2)]
            x0 = (64 - 8 * len(line)) // 2
            i = 0
            while i < len(ch):
                take = ch[i:i + 2] if i + 1 < len(ch) else ch[i:i + 1]
                c = alloc(take)
                attr = 0x0188 if len(take) == 2 else 0x0088
                ents.append((y, x0 + 16 * i, (0x180 + c) * 2, attr)); i += len(take)
        lists.append(ents)
    assert words[31 * 64:32 * 64] == old31
    new = sprrle.encode(words, 64)
    assert sprrle.decode(new, 0, 64)[0] == words
    radar_blobs = radar(d)                     # radar names: lists patched, sets returned (written below)
    out = []
    for P in PROGS:
        q = P * 2048
        rb = radar_blobs.get(P)
        if rb is None:                         # no radar names in this program (Chapter 1): may grow into the FF fill
            if len(new) > n:
                assert all(b == 0xFF for b in d[q + EN_OFF + n:q + RD_END]) and EN_OFF + len(new) <= RD_END, ('energy too big', P)
            d[q + EN_OFF:q + EN_OFF + len(new)] = new
        else:
            rstart = EN_OFF + len(new)
            assert rstart + len(rb) <= RD_END, ('energy + radar too big', P, len(new), len(rb))
            d[q + EN_OFF:q + rstart] = new
            d[q + rstart:q + rstart + len(rb)] = rb
            d[q + rstart + len(rb):q + RD_END] = b'\xff' * (RD_END - rstart - len(rb))
            ref = bytes([2, 0, 0x68, 0x15, 0xBD, 4, 0x40])
            seg = bytes(d[q:q + 128 * 2048]); k = seg.find(ref)
            assert k >= 0 and seg.find(ref, k + 1) < 0, P
            a = 0xA000 + rstart - 0x0E * 0x2000
            d[q + k + 3] = a & 0xFF; d[q + k + 4] = a >> 8
        # the three word lists (充填中 first), in every program
        seg = bytes(d[q:q + 128 * 2048])
        o = seg.find(bytes([3, 0]) + struct.pack('<4H', 0x30, 0, 0x330, 0x88)); assert o >= 0, P
        sizes = [2 + 8 * 3, 2 + 8 * 4, 2 + 8 * 4]
        assert seg[o + sizes[0]] == 4 and seg[o + sizes[0] + sizes[1]] == 4
        pos = o
        for ents, size in zip(lists, sizes):
            assert len(ents) <= (size - 2) // 8, ents
            blob = bytes([len(ents), 0]) + b''.join(struct.pack('<4H', *e) for e in ents)
            d[q + pos:q + pos + len(blob)] = blob; pos += size
        out.append(hex(o))
    assert len(out) == len(PROGS)
    return len(PROGS), len(new), n, max(len(b) for b in radar_blobs.values())

# ---------------- radar monitor (Mori): enemy type names ----------------
# Per program a 64-cell sprite set (VRAM $6800, cells $1A0-$1DF) from bank +$0E $BD15, FF-filled after it up to
# the end of the bank (it must stay below program offset $1E000, where the fighter tiles begin). Each name is a
# sprite list (count, 0, then y, x, pattern*2, attr $89). We redraw the set: every English name gets its own
# two 32x32 sprites (64x32, up to two lines of 8 letters) and its list becomes those two sprites.
RD_OFF = 0x0E * 0x2000 + 0x1D15; RD_END = 0x1E000
RADAR = {   # program: [(list offset, line 1, line 2)]
 5532:  [(0x4901, 'FAST', 'CARRIER'), (0x4923, 'FAST', 'BOAT')],
 8101:  [(0x48f9, 'DESTROYER', ''), (0x493b, 'MISSILE', 'SHIP')],
 8760:  [(0x48f5, 'INTERCEPT', 'MISSILE'), (0x4927, 'DESTROYER', '')],
 12088: [(0x48fd, 'GIANT', 'MISSILE'), (0x492f, 'DESTROYER', ''), (0x4971, 'CRUISER', '')],
 12747: [(0x48ed, 'SUBMARINE', '')],
 14509: [(0x4aa3, 'DESTROYER', ''), (0x4ae5, 'MISSILE', 'SHIP'), (0x4b0f, 'CRUISER', ''), (0x4b41, "SCHULZ'S", 'SHIP')],
 16563: [(0x48fd, 'INTERCEPT', 'MISSILE'), (0x492f, 'DESTROYER', ''), (0x4971, 'MISSILE', 'SHIP')],
 17222: [(0x48f6, 'INTERCEPT', 'MISSILE'), (0x4928, 'NEW', 'DESTROYER')],
 21950: [(0x48fd, 'INTERCEPT', 'MISSILE'), (0x492f, 'DESTROYER', ''), (0x4971, 'MISSILE', 'SHIP')],
 22705: [(0x4901, 'DESTROYER', '')],
 23460: [(0x48fd, 'DIVE', 'BOMBER')],
 24215: [(0x48fd, 'TORP', 'BOMBER')],
 24970: [(0x4915, '3-DECK', 'CARRIER 1'), (0x4947, '3-DECK', 'CARRIER 2'), (0x4979, '3-DECK', 'CARRIER 3'),
         (0x49ab, 'BATTLE', 'CARRIER'), (0x49cd, "DOMEL'S", 'FLAGSHIP')],
 29329: [(0x49d7, 'COASTAL', 'BATTERY'), (0x49f9, 'DEPTH CHG', '')],
 30084: [(0x497b, 'INTERCEPT', 'MISSILE'), (0x49ad, 'DESTROYER', '')],
 33841: [(0x4921, 'DESTROYER', ''), (0x4963, 'BATTLE', 'CARRIER'), (0x4985, "DESSLER'S", 'SHIP'), (0x49af, 'GAMILAS', 'FIGHTER')],
}

def glyph_cols(ch, g):
    """columns of a glyph as lists of 16 bits (top..bottom), trimmed to its ink (space = 3 blank columns)."""
    if ch == ' ': return [[0] * 16] * 3
    cols = [[g[ch][r] >> (7 - x) & 1 for r in range(16)] for x in range(8)]
    ink = [x for x in range(8) if any(cols[x])]
    return cols[ink[0]:ink[-1] + 1]

def squeeze(cols):
    """drop the inner column that is closest to a neighbour (6-wide caps for long lines)."""
    if len(cols) < 6: return cols
    best = min(range(1, len(cols) - 1),
               key=lambda c: min(sum(a != b for a, b in zip(cols[c], cols[c - 1])), sum(a != b for a, b in zip(cols[c], cols[c + 1]))))
    return cols[:best] + cols[best + 1:]

def line_cols(text, g, narrow):
    out = []
    for i, ch in enumerate(text):
        c = glyph_cols(ch, g)
        if narrow and ch != ' ': c = squeeze(c)
        if i: out.append([0] * 16)
        out += c
    return out

def name_bitmap(l1, l2, g):
    px = [[0] * 64 for _ in range(32)]
    lines = [(l1, 4), (l2, 16)] if l2 else [(l1, 10)]
    for text, top in lines:
        cols = line_cols(text, g, False)
        if len(cols) > 64: cols = line_cols(text, g, True)
        assert len(cols) <= 64, (text, len(cols))
        x0 = (64 - len(cols)) // 2
        for x, col in enumerate(cols):
            for r in range(16):
                if col[r]: px[top + r][x0 + x] = 1
    return px

def line_bitmap(text, g):
    """64x16, centred, caps at rows 3-11."""
    px = [[0] * 64 for _ in range(16)]
    cols = line_cols(text, g, False)
    if len(cols) > 64: cols = line_cols(text, g, True)
    assert len(cols) <= 64, (text, len(cols))
    x0 = (64 - len(cols)) // 2
    for x, col in enumerate(cols):
        for r in range(16):
            if col[r]: px[r][x0 + x] = 1
    return px

def radar(d):
    """Each line of a name is one or two 32x16 sprites (left / right half of a 64-wide centred line); identical
    halves are shared, so a set needs few cells. Blank halves get no sprite."""
    g = glyphs(); out = {}
    for P, names in RADAR.items():
        q = P * 2048
        old, n = sprrle.decode(d, q + RD_OFF, 64)
        assert all(b == 0xFF for b in d[q + RD_OFF + n:q + RD_END]), P
        words = [0] * (64 * 64); pairs = {}; nxt = [0]
        def pair_cell(bits):                      # bits: 16 rows x 32 columns
            key = tuple(tuple(r) for r in bits)
            if key not in pairs:
                c = nxt[0]; nxt[0] += 2; assert nxt[0] <= 64; pairs[key] = c
                for half in range(2):
                    for y in range(16):
                        w = 0
                        for x in range(16):
                            if bits[y][16 * half + x]: w |= 1 << (15 - x)
                        words[(c + half) * 64 + y] = w          # plane 0 = colour 1
            return pairs[key]
        for off, l1, l2 in names:
            lines = [(l1, 0x32), (l2, 0x3E)] if l2 else [(l1, 0x39)]
            ents = []
            for text, y in lines:
                px = line_bitmap(text, g)
                ink = [x for x in range(64) if any(px[r][x] for r in range(16))]
                if ink[-1] - ink[0] < 32:            # short line: one sprite, centred
                    a = ink[0] - (32 - (ink[-1] - ink[0] + 1)) // 2
                    a = max(0, min(32, a))
                    bits = [row[a:a + 32] for row in px]
                    ents.append((y, a, (0x1A0 + pair_cell(bits)) * 2, 0x0189))
                    continue
                for half in range(2):
                    bits = [row[32 * half:32 * half + 32] for row in px]
                    if any(any(r) for r in bits):
                        ents.append((y, 0x20 * half, (0x1A0 + pair_cell(bits)) * 2, 0x0189))
            o = q + off; cnt0 = d[o]
            assert d[o + 1] == 0 and len(ents) <= cnt0, (P, hex(off), len(ents), cnt0)
            for i in range(cnt0):
                y, x, p, a = struct.unpack('<4H', d[o + 2 + 8 * i:o + 10 + 8 * i])
                assert 0x340 <= p < 0x380 and a == 0x89, (P, hex(off), i)
            d[o:o + 2 + 8 * len(ents)] = bytes([len(ents), 0]) + b''.join(struct.pack('<4H', *e) for e in ents)
        new = sprrle.encode(words, 64)
        assert sprrle.decode(new, 0, 64)[0] == words
        out[P] = new
    return out

# ---------------- damage-control monitor (Sanada): 破損 / 修理中 / 充填中 ----------------
# Sprite set at program offset $19043 (VRAM $7000, cells $1C0-$1FF), 17 identical copies, no slack after it.
# The kanji are 16x16 cells 8-14 (colour 1); the lists (count 2 / 3 / 3, attr $8A / $8B) follow the
# pattern found below. English: each word is one centred 64-wide line made of two 32x16 sprites.
DM_OFF = 0x19043
DM_WORDS = ['DAMAGED', 'REPAIRING', 'CHARGING']
DM_FREE = list(range(8, 16, 2)) + list(range(24, 64, 2))   # even cells for 32-wide pairs

DM_NARROW = {'DAMAGED', 'REPAIRING'}   # 6-wide caps so the words need fewer cells (the set must not grow)
DM_YADD = 4                             # caps are drawn at cell rows 0-8 (cheaper to compress); move the sprites down

def dm_bitmap(text, g):
    cols = line_cols(text, g, text in DM_NARROW)
    if len(cols) > 64: cols = line_cols(text, g, True)
    assert len(cols) <= 64, text
    px = [[0] * 64 for _ in range(16)]; x0 = (64 - len(cols)) // 2
    for x, col in enumerate(cols):
        assert not any(col[:3]), text
        for r in range(3, 16):
            if col[r]: px[r - 3][x0 + x] = 1
    return px

def damage(d):
    g = glyphs()
    base = PROGS[0] * 2048 + DM_OFF
    words, n = sprrle.decode(d, base, 64)
    for P in PROGS: assert bytes(d[P * 2048 + DM_OFF:P * 2048 + DM_OFF + n]) == bytes(d[base:base + n]), P
    keep = {c: words[c * 64:(c + 1) * 64] for c in list(range(0, 8)) + list(range(16, 23))}
    for c in range(8, 15):
        for k in range(64): words[c * 64 + k] = 0
    free = set(range(8, 16)) | set(range(23, 64)); made = {}
    def cell_for(bits, width):                 # width 32: even pair; 16: one cell
        key = (width, tuple(tuple(r) for r in bits))
        if key not in made:
            k = width // 16
            c = min(x for x in free if all(x + i in free for i in range(k)) and (k == 1 or x % 2 == 0))
            for i in range(k): free.discard(c + i)
            made[key] = c
            for half in range(k):
                for y in range(16):
                    w = 0
                    for x in range(16):
                        if bits[y][16 * half + x]: w |= 1 << (15 - x)
                    words[(c + half) * 64 + y] = w
        return made[key]
    lists = []
    for text, centre in zip(DM_WORDS, (30, 28, 28)):
        px = dm_bitmap(text, g)
        ink = [x for x in range(64) if any(px[r][x] for r in range(16))]
        x0 = max(0, centre - (ink[-1] - ink[0] + 1) // 2)              # screen x of the first ink column
        ents = []; a = ink[0]
        while a <= ink[-1]:
            rest = ink[-1] - a + 1
            wdt = 16 if rest <= 16 else 32
            bits = [row[a:a + wdt] + [0] * max(0, a + wdt - 64) for row in px]
            ents.append((x0 + a - ink[0], cell_for(bits, wdt), wdt)); a += wdt
        lists.append(ents)
    for c, v in keep.items(): assert words[c * 64:(c + 1) * 64] == v, c
    new = sprrle.encode(words, 64)
    assert sprrle.decode(new, 0, 64)[0] == words
    assert len(new) <= n, ('damage set grew', len(new), n)
    pat = lambda e: struct.pack('<4H', *e)
    sig = bytes([2, 0]) + pat((0x5c, 8, 0x39c, 0x8a)) + pat((0x5c, 0x24, 0x392, 0x8a)) + bytes([3, 0]) + pat((0x38, 0, 0x390, 0x8b))
    for P in PROGS:
        q = P * 2048
        d[q + DM_OFF:q + DM_OFF + len(new)] = new
        d[q + DM_OFF + len(new):q + DM_OFF + n] = b'\x00' * (n - len(new))   # padding after the stream (never read)
        seg = bytes(d[q:q + 128 * 2048]); o = seg.find(sig)
        assert o >= 0 and seg.find(sig, o + 1) < 0, P
        pos = o
        for ents, cnt, y, attr in zip(lists, (2, 3, 3), (0x5c + DM_YADD, 0x38 + DM_YADD, 0x38 + DM_YADD), (0x18a, 0x18b, 0x18b)):
            assert len(ents) <= cnt
            blob = bytes([len(ents), 0]) + b''.join(pat((y, x, (0x1C0 + c) * 2, attr if w == 32 else attr & 0xFF)) for x, c, w in ents)
            d[q + pos:q + pos + len(blob)] = blob; pos += 2 + 8 * cnt
    return len(PROGS), len(new), n
