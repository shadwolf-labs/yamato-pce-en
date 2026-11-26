"""Narrow 8x16 English font for Uchuu Senkan Yamato (PC Engine Super CD-ROM2).

Every game text renderer fetches glyphs through the same little routine shape:
    LDA $01/$02 -> $F8/$F9 (Shift-JIS code), buffer -> $FA/$FB, JSR $E060 (EX_GETFNT),
    TAX / BNE, then uploads 32 bytes (16 rows x 2 bytes: left half, right half) to VRAM.
We replace each such JSR $E060 with JSR NEWGET, a routine in free space of the resident
program (bank $87, CPU $5A70-$5FFF = data-track sector 2 offset $3A70; FF-filled, unused).

NEWGET: if the code's first byte >= $80 it is Shift-JIS -> JMP $E060 (unchanged).
Otherwise the two bytes are two ASCII letters: the 16x16 cell is built from two narrow
8x16 glyphs (left = first byte, right = second byte). Returns A=0 like EX_GETFNT.
English text is therefore stored as plain ASCII, two letters per original full-width cell.
Clobbers $FC-$FF (BIOS argument bytes, reloaded by every BIOS call).
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import Asm
import narrowfont as NF

ORG = 0x5A70; LIMIT = 0x6000
RES_OFF = 2 * 2048 - 0x4000          # data-track offset of CPU address in the resident program
LAST = NF.LAST; NROWS = NF.NROWS     # glyphs ' '..'z', rows 1..14 of the 16-row cell

def assemble():
    # two passes: learn where FONT lands, then load FONT-1 as the glyph base
    a1, code = build_with(None)
    font_addr = a1.labels['FONT']
    a2, code = build_with(font_addr - 1)
    assert ORG + len(code) <= LIMIT, hex(ORG + len(code))
    return code, a2.labels

def build_with(fontm1):
    f, _ = NF.font_bytes(); font = bytes(NROWS) + f
    a = Asm(ORG)
    a.label('NEWGET')
    a.lda('zp', 0xF9); a.bpl('rel', 'NAR'); a.jmp('abs', 0xE060)
    a.label('NAR')
    a.lda('zp', 0xF8); a.pha()
    a.lda('zp', 0xF9); a.jsr('abs', 'GP')
    a.lda('zp', 0xFE); a.sta('zp', 0xFC); a.lda('zp', 0xFF); a.sta('zp', 0xFD)
    a.pla(); a.jsr('abs', 'GP')
    a.cla(); a.ldy('imm', 31)
    a.label('CLR'); a.sta('izy', 0xFA); a.dey(); a.bpl('rel', 'CLR')
    a.ldx('imm', 1)
    a.label('ROW')
    a.txa(); a.tay(); a.lda('izy', 0xFC); a.pha(); a.lda('izy', 0xFE); a.pha()
    a.txa(); a.asl('acc'); a.tay(); a.iny()
    a.pla(); a.sta('izy', 0xFA); a.dey(); a.pla(); a.sta('izy', 0xFA)
    a.inx(); a.cpx('imm', NROWS + 1); a.bne('rel', 'ROW')
    a.cla(); a.rts()
    a.label('GP')
    a.sec(); a.sbc('imm', 0x20); a.cmp('imm', LAST - 0x20 + 1); a.bcc('rel', 'OK'); a.cla()
    a.label('OK'); a.tax()
    v = fontm1 or 0
    a.lda('imm', v & 0xFF); a.sta('zp', 0xFE); a.lda('imm', v >> 8); a.sta('zp', 0xFF)
    a.label('L'); a.cpx('imm', 0); a.beq('rel', 'D')
    a.lda('zp', 0xFE); a.clc(); a.adc('imm', NROWS); a.sta('zp', 0xFE); a.bcc('rel', 'N'); a.inc('zp', 0xFF)
    a.label('N'); a.dex(); a.bra('rel', 'L')
    a.label('D'); a.rts()
    a.label('FONT'); a.db(font)
    code = a.assemble()
    return a, code

CALL_SIG = re.compile(rb'\xa5\x01\x85\xf8\xa5\x02\x85\xf9\xa9.\x85\xfa\xa9.\x85\xfb(\x20\x60\xe0)\xaa', re.S)

def apply(d):
    """Patch a bytearray copy of the data track in place; returns number of call sites hooked."""
    code, labels = assemble()
    o = ORG + RES_OFF
    assert all(b == 0xFF for b in d[o:o + len(code)]), 'free space not free'
    d[o:o + len(code)] = code
    n = 0
    for m in CALL_SIG.finditer(bytes(d)):
        s = m.start(1); d[s + 1] = labels['NEWGET'] & 0xFF; d[s + 2] = labels['NEWGET'] >> 8; n += 1
    return n, len(code)

if __name__ == '__main__':
    code, labels = assemble()
    print('code+font bytes', len(code), 'end', hex(ORG + len(code)), {k: hex(v) for k, v in labels.items() if k != 'FONT'}, 'FONT', hex(labels['FONT']))
