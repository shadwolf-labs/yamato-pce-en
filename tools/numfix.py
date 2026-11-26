"""Numbers in messages ('？' in the Japanese) in the small English font.
Each gameplay program has a routine at $60F0 (16 copies) that writes a value into a message as full-width
Shift-JIS digits (82 4F+n), one 16-px cell per digit - drawn with the big BIOS font. We replace it (same
size, 44 of 45 bytes) with one that writes plain ASCII, right-aligned, two letters per cell, so NEWGET draws
it in the narrow font. The game also enters at routine+$0B ($60FB) to write the same number again
with X = cells-1, so that entry point is kept. 1 cell -> ' 3', 2 cells -> '  95' / '   5' (no leading zero; hundreds not shown)."""
import re
SIG = bytes.fromhex('da 20 11 4f 85 04 86 05 84 06 fa 86 07')
NEW = bytes.fromhex(
    'da 20 11 4f 85 04 86 05 84 06'   # PHX; JSR $4F11; STA $04 (units); STX $05 (tens); STY $06
    'fa'                              # PLX (cells-1)
    '8a 0a a8 c8'                     # +$0B (second entry, $60FB/$6100: X = cells-1, digits already in $04/$05):
                                      #   TXA; ASL; TAY; INY -> Y = last byte
    'a5 04 09 30 91 01 88'            # units digit
    'a2 01'                           # X = 1 (next character to the left)
    'e0 02 b0 08 a5 05 f0 04 09 30 80 02'   # L: X>=2 or tens==0 -> space, else tens digit
    'a9 20'                           # SP
    '91 01 e8 88 10 ec'               # ST: store, next char left, loop while Y >= 0
    '60')
OLD_LEN = 45

def apply(d):
    n = 0
    for m in re.finditer(re.escape(SIG), bytes(d)):
        o = m.start()
        assert d[o + 0x1A:o + 0x1C] == b'\xa9\x4f' and d[o + 0x2C] == 0x60, hex(o)
        d[o:o + OLD_LEN] = NEW + b'\xea' * (OLD_LEN - len(NEW)); n += 1
    assert len(NEW) == 45 and NEW[0x0B] == 0x8A   # the game also calls routine+$0B
    return n
