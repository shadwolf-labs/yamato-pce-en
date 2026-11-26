"""Scene 23 montage captions (デスラー機雷, バラノドン, 宇宙要塞, アルファ星, マゼラン..., オクトパス星団, バラン星, バラン基地).
They are game sprites (palette 1) drawn from two plane-RLE sprite sets in the scene program (sector 15168):
the glyph-pair set at program offset $234AC (loaded to VRAM $5000, 64 cells) and the デスラー機雷 set at $27A15
(VRAM $6000). Our boxed '^#' lines cover them, but each caption showed for 0.2-0.8 s before the box came up after
a black and again after it went (user). Both sets now decode to blank cells, so nothing Japanese can show."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprrle
PROG = 15168
SETS = [0x234AC, 0x27A15, 0x2388F]   # glyph pairs ($5000), デスラー機雷 ($6000), マゼラニック ストリーム ($6000)
def apply(d):
    blank = sprrle.encode([0] * 64 * 64, 64)
    out = []
    for off in SETS:
        o = PROG * 2048 + off
        w, n = sprrle.decode(d, o, 64, 4)
        assert any(w), hex(off)
        assert len(blank) <= n
        d[o:o + len(blank)] = blank
        assert sprrle.decode(d, o, 64, 4)[0] == [0] * 4096
        out.append((hex(off), n))
    return out
