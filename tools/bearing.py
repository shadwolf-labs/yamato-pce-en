"""Analyzer direction words (Episode 8, program 30084). Message 249 「？？ノ ホウコウ ニ ハンノウ アリ。」 gets a
direction copied over its first 4 bytes at run time from an 8-entry table of Shift-JIS words (北 北東 東 東南 南
南西 西 北西; pointers at $87D5, strings at $87E5, 4 bytes + 0 each; copy routine $880D copies byte pairs until a
0). We replace the words with 4-letter English compass points and point the copy ($8798 LDA #lo / $879C LDA #hi,
was $BE8D = message start) at the placeholder in the English layout "SIGNAL DETECTED. / BEARING: ？？"."""
PROG = 30084 * 2048
TABLE = 0x87E5; DEST_LO = 0x8799; DEST_HI = 0x879D
MSG = 0xBE8D; PLACE = 33           # byte offset of the placeholder in translations.FIXED[249]
OLD = '北　 北東 東　 東南 南　 南西 西　 北西 '
NEW = ['N   ', 'NE  ', 'E   ', 'SE  ', 'S   ', 'SW  ', 'W   ', 'NW  ']

def off(a): return PROG + a - 0x6000

def apply(d):
    o = off(TABLE)
    old = b''.join(w.encode('cp932') + b'\x00' for w in OLD.split(' ')[:-1])
    assert bytes(d[o:o + 40]) == old, d[o:o + 40]
    assert d[off(DEST_LO) - 1:off(DEST_LO) + 3] == bytes([0xA9, MSG & 0xFF, 0x85, 0x01])
    assert d[off(DEST_HI) - 1:off(DEST_HI) + 3] == bytes([0xA9, MSG >> 8, 0x85, 0x02])
    d[o:o + 40] = b''.join(w.encode('ascii') + b'\x00' for w in NEW)
    dest = MSG + PLACE
    d[off(DEST_LO)] = dest & 0xFF; d[off(DEST_HI)] = dest >> 8
    return hex(dest)
