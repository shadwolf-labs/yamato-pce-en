"""Small (8x8) font text: half-width katakana + voiced codes $80-$98 + ASCII."""
import unicodedata, re
VOICED = 'ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ'
def dec_small(b):
    out = ''
    for x in b:
        if 0xa1 <= x <= 0xdf: out += unicodedata.normalize('NFKC', chr(0xff61 + x - 0xa1))
        elif 0x80 <= x <= 0x98: out += VOICED[x - 0x80]
        elif 0x20 <= x < 0x7f: out += chr(x)
        else: out += '{%02X}' % x
    return out
ENC = {}
for x in range(0xa1, 0xe0): ENC[unicodedata.normalize('NFKC', chr(0xff61 + x - 0xa1))] = x
for i, c in enumerate(VOICED): ENC[c] = 0x80 + i
def is_small(x): return 0xa1 <= x <= 0xdf or 0x80 <= x <= 0x98 or x in (0x20, 0x2d, 0x2e) or 0x30 <= x <= 0x39 or 0x41 <= x <= 0x5a
def tables(d, field=8, min_entries=6):
    """Find runs of fixed-width small-font name fields."""
    res = []; i = 0; n = len(d)
    while i < n - field:
        j = i; ents = []
        while j + field <= n:
            f = d[j:j+field]
            kana = sum(1 for x in f if 0xa1 <= x <= 0xdf or 0x80 <= x <= 0x98)
            if all(is_small(x) for x in f) and kana >= 2 and f[0] != 0x20: ents.append(f); j += field
            else: break
        if len(ents) >= min_entries: res.append((i, [dec_small(e).rstrip() for e in ents])); i = j
        else: i += 1
    return res
