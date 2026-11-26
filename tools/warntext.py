"""English "needs the Super System Card" warning (shown only when the disc is booted with an
older System Card).

The boot program (data-track sectors 2-21, loaded at $4000) prints the warning at $8118:
the text at $83D6 (54 full-width Shift-JIS characters, null-terminated) goes one character
per 16x16 sprite pattern (VRAM $5000 + $40 per character) through the font routine at $8371,
whose JSR $E060 is already hooked by yfont.NEWGET: a pair of ASCII bytes there gives two narrow
8x16 letters in one cell.  The sprites are placed by six one-frame animations (type 1, frames
0-5: sprite lists at $63A8, list pointers at $6398) on six objects whose positions come from
the table at $8450 (per object: index, type, frame, x lo, x hi, y lo, y hi).

We write the English as ASCII pairs, rebuild the six sprite lists at a 16-pixel pitch (one
cell = two letters) and centre each line by its object's x.  At most 54 cells (the 108 text
bytes), so the girl's three sprites keep their SAT slots after the text.
"""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import Asm
import narrowfont as NF

BASE = 2 * 2048 - 0x4000                    # data-track offset of a boot-program CPU address
TEXT, TEXT_END = 0x83D6, 0x8442             # 108 bytes + the null at $8442
LISTPTR, LISTS, LISTS_END = 0x6398, 0x63A8, 0x6564
OBJ = 0x8450                                # 7 records of 7 bytes, then $FF
LINE_Y = [0x20, 0x40, 0x60, 0x80, 0xA0, 0xC0]   # the original line rows (objects 0-5)

LINES = ["Space Battleship Yamato",
         "is a SUPER CD-ROM2 game.",
         "",
         "To play it, you need",
         "the SUPER SYSTEM CARD.",
         ""]

HOOK = 0x833A                               # JSR $8371 (upload one character cell, plane 0)
ORG, LIMIT = 0x9800, 0xE000                 # FF-filled, unused tail of the boot program

def glyphs():
    f, _ = NF.font_bytes(); g = {}
    for c in range(NF.FIRST, NF.LAST + 1):
        rows = [0] * 16
        for r in range(NF.NROWS): rows[NF.ROW0 + r] = f[(c - NF.FIRST) * NF.NROWS + r]
        g[chr(c)] = rows
    g[' '] = [0] * 16
    assert g['S'][3] == 0x3E and g['p'][5] == 0x7C      # same rows as NEWGET puts in VRAM
    return g

def outline_cells(lines):
    """plane 1 (palette colour 2 = black) for every cell: a one-pixel outline round the letters,
    worked out on the whole line so letters at a cell edge are outlined too."""
    g = glyphs(); out = b''
    for s in lines:
        if not s: continue
        if len(s) % 2: s += ' '
        W = 8 * len(s)
        px = [[(g[ch][y] >> (7 - x)) & 1 for ch in s for x in range(8)] for y in range(16)]
        get = lambda x, y: 0 <= x < W and 0 <= y < 16 and px[y][x]
        ol = [[0 if px[y][x] else int(any(get(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)))
               for x in range(W)] for y in range(16)]
        for c in range(len(s) // 2):
            for y in range(16):
                w = 0
                for x in range(16): w |= ol[y][16 * c + x] << (15 - x)
                out += struct.pack('<H', w)
    return out

def outline_code(nbytes):
    a = Asm(ORG)
    a.label('OUTL')
    a.jsr('abs', 0x8371)                                  # plane 0, as before
    a.php(); a.sei()
    a.lda('imm', 0); a.sta('zp', 0x4A); a.st0('imm', 0)   # MAWR = cell + 16 (plane 1)
    a.lda('zp', 0x03); a.clc(); a.adc('imm', 16); a.sta('abs', 0x0002)
    a.lda('zp', 0x04); a.adc('imm', 0); a.sta('abs', 0x0003)
    a.lda('imm', 2); a.sta('zp', 0x4A); a.st0('imm', 2)
    a.lda('abs', 'PTR'); a.sta('zp', 0xF8); a.lda('abs', 'PTR+1'); a.sta('zp', 0xF9)
    a.ldy('imm', 0)
    a.label('CP')
    a.lda('izy', 0xF8); a.sta('abs', 0x0002); a.iny()
    a.lda('izy', 0xF8); a.sta('abs', 0x0003); a.iny()
    a.cpy('imm', 32); a.bne('rel', 'CP')
    a.lda('abs', 'PTR'); a.clc(); a.adc('imm', 32); a.sta('abs', 'PTR')
    a.lda('abs', 'PTR+1'); a.adc('imm', 0); a.sta('abs', 'PTR+1')
    a.plp(); a.rts()
    a.label('PTR'); a.db(b'\0\0')
    a.label('DATA')
    return a

def apply(d):
    o = lambda a: BASE + a
    assert d[o(TEXT_END)] == 0 and bytes(d[o(TEXT):o(TEXT) + 2]) == b'\x89\x46'
    assert struct.unpack('<6H', d[o(LISTPTR):o(LISTPTR) + 12]) == (0x63A8, 0x63EA, 0x643C, 0x647E, 0x64B8, 0x6532)
    text = b''; lists = []; ptrs = []; pat = 0x0280; addr = LISTS
    for i, s in enumerate(LINES):
        if len(s) % 2: s += ' '
        n = len(s) // 2
        assert n <= 13 or i in (0, 1, 4), (s, n)        # sprites per scanline (girl beside lines 2-3)
        text += s.encode('ascii')
        ent = b''.join(struct.pack('<4H', 64, 32 + 16 * k, pat + 2 * k, 0x0080) for k in range(n))
        pat += 2 * n
        lst = bytes([n, 0]) + ent
        ptrs.append(addr); lists.append(lst); addr += len(lst)
        x = 128 - 4 * len(LINES[i])                     # centre the letters on screen x 128
        r = o(OBJ) + 7 * i
        assert d[r] == i and d[r + 1] == 1 and d[r + 2] == i and d[r + 5] == LINE_Y[i], hex(d[r])
        d[r + 3] = x & 0xFF; d[r + 4] = x >> 8
    assert len(text) <= TEXT_END - TEXT and addr <= LISTS_END, (len(text), hex(addr))
    t = o(TEXT); d[t:o(TEXT_END) + 1] = text + bytes(TEXT_END + 1 - TEXT - len(text))
    d[o(LISTPTR):o(LISTPTR) + 12] = struct.pack('<6H', *ptrs)
    blob = b''.join(lists); d[o(LISTS):o(LISTS) + len(blob)] = blob
    # outline: plane 1 of every cell, copied after the letters by OUTL
    ol = outline_cells(LINES); assert len(ol) == 32 * (len(text) // 2)
    a = outline_code(len(ol)); code = a.assemble()
    data_at = a.labels['DATA']; pi = a.labels['PTR'] - ORG
    code = bytearray(code); code[pi:pi + 2] = struct.pack('<H', data_at)
    blob = bytes(code) + ol; assert ORG + len(blob) <= LIMIT
    assert all(x == 0xFF for x in d[o(ORG):o(ORG) + len(blob)]), 'warning outline space not free'
    d[o(ORG):o(ORG) + len(blob)] = blob
    assert bytes(d[o(HOOK):o(HOOK) + 3]) == b'\x20\x71\x83'
    d[o(HOOK) + 1:o(HOOK) + 3] = struct.pack('<H', a.labels['OUTL'])
    return len(text) // 2
