"""'Translation by shadwolf-labs' on the title screen, centred on background row 28 (the blank strip under
the (C) NISHIZAKI / HUMAN line). The title program is data-track sector 540, loaded at $6000 (bank $68)
with an FF tail. We give it the same frame hook the voiced scenes use ('YS' + JMP at $7FFA, called by
the resident hook every frame): 60 frames after the title starts it writes our tiles (palette 1, colour 8
like the copyright text) to unused VRAM tiles $5E0.. and points BAT row 28 at them, once.
usage: titlecredit.py <folder> -> work/title_credit.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import Asm
import subs  # noqa: F401  (adds the HuC6280 opcodes ST0/ST1/ST2 etc. to Asm)
from PIL import Image, ImageDraw, ImageFont
SECTOR = 540; ORG = 0x7C00; TILE0 = 0x5E0; ROW = 28; PAL = 1; COL = 8
TEXT = 'Translation by shadwolf-labs'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def render():
    for size in (9, 8):
        f = ImageFont.truetype(FONT, size); im = Image.new('L', (256, 16), 0); dr = ImageDraw.Draw(im)
        bb = dr.textbbox((0, 0), TEXT, font=f)
        if bb[2] - bb[0] <= 240: break
    w = bb[2] - bb[0]; nt = (w + 7) // 8 + 1
    im = Image.new('L', (nt * 8, 8), 0); dr = ImageDraw.Draw(im)
    dr.text(((nt * 8 - w) // 2 - bb[0], (8 - (bb[3] - bb[1])) // 2 - bb[1]), TEXT, font=f, fill=255)
    return im.point(lambda v: 255 if v >= 96 else 0), nt

def tiles():
    im, nt = render(); data = []
    for t in range(nt):
        w = [0] * 16
        for r in range(8):
            for x in range(8):
                if im.getpixel((t * 8 + x, r)):
                    b = 7 - x
                    for pl in range(4):
                        if COL >> pl & 1:
                            if pl < 2: w[r] |= 1 << (b + 8 * pl)
                            else: w[8 + r] |= 1 << (b + 8 * (pl - 2))
        data += w
    return data, nt, im

def apply(d):
    data, nt, _ = tiles()
    a = Asm(ORG)
    a.label('CNT'); a.db(b'\0')
    a.label('GO')
    a.lda('abs', 'CNT'); a.cmp('imm', 61); a.bcc('rel', 'G1'); a.rts()
    a.label('G1'); a.inc('abs', 'CNT'); a.cmp('imm', 60); a.beq('rel', 'G2'); a.rts()
    a.label('G2')
    a.st0('imm', 0); a.lda('imm', (TILE0 * 16) & 0xFF); a.sta('abs', 0x0002); a.lda('imm', (TILE0 * 16) >> 8); a.sta('abs', 0x0003)
    a.st0('imm', 2); a.ldx('imm', 0)
    a.label('T0'); a.label('TA'); a.lda('abx', 0); a.sta('abs', 0x0002); a.inx(); a.label('TB'); a.lda('abx', 0); a.sta('abs', 0x0003); a.inx()
    a.bne('rel', 'T0'); a.inc('abs', 'TA+2'); a.inc('abs', 'TB+2'); a.dec('abs', 'NP'); a.bne('rel', 'T0')
    c0 = (32 - nt) // 2
    a.st0('imm', 0); a.lda('imm', (ROW * 32 + c0) & 0xFF); a.sta('abs', 0x0002); a.lda('imm', (ROW * 32 + c0) >> 8); a.sta('abs', 0x0003)
    a.st0('imm', 2); a.ldx('imm', 0)
    a.label('B0'); a.txa(); a.clc(); a.adc('imm', TILE0 & 0xFF); a.sta('abs', 0x0002)
    a.lda('imm', (PAL << 4) | (TILE0 >> 8)); a.sta('abs', 0x0003); a.inx(); a.cpx('imm', nt); a.bne('rel', 'B0')
    a.rts()
    a.label('NP'); a.db(bytes([(len(data) * 2 + 255) // 256]))
    a.label('DATA')
    code = a.assemble(); data_at = a.labels['DATA']
    # patch the self-modified operands to point at DATA
    blob = bytearray(code)
    for lab in ('TA', 'TB'):
        o = a.labels[lab] - ORG; blob[o + 1] = data_at & 0xFF; blob[o + 2] = data_at >> 8
    raw = b''.join(bytes([w & 0xFF, w >> 8]) for w in data)
    raw += bytes((-len(raw)) % 256)                      # whole pages (the copy runs whole pages)
    blob += raw
    o = SECTOR * 2048 + (ORG - 0x6000)
    assert all(x == 0xFF for x in d[o:o + len(blob)]), 'no room'
    assert (TILE0 + nt) * 16 <= 0x6000
    d[o:o + len(blob)] = blob
    m = SECTOR * 2048 + 0x1FFA
    assert all(x == 0xFF for x in d[m:m + 6])
    d[m:m + 6] = b'YS' + bytes([0x4C, a.labels['GO'] & 0xFF, a.labels['GO'] >> 8, 0xFF])
    return nt, len(blob)

if __name__ == '__main__':
    root = sys.argv[1]
    data, nt, im = tiles(); im.resize((im.width * 4, 32)).save(os.path.join(root, 'work/title_credit.png'))
    d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read()); print(apply(d))
