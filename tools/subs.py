"""Voice-over subtitles for the voiced scenes of Uchuu Senkan Yamato (PC Engine Super CD-ROM2).

Resident hook (patched over CLI / JMP [$2072] at $40E9 in the vblank IRQ, just before the
current frame handler runs): if the program in bank $68 carries the magic 'YS' at $7FFA,
JSR $7FFC (= JMP FRAME inside that program). Programs without the magic are untouched.

Each voiced scene program gets, in the FF-filled tail of its first 8 KB bank:
  START  replaces the scene's JSR $E03F (AD_CPLAY of its voice clip): plays it, starts our clock.
  FRAME  once per frame: clock += 1; renders the next cue into 7 sprites of 32x32
         (2 lines x 28 narrow letters, VRAM $0800-$0EFF), shows it from its start frame to its
         end frame via SAT entries 56-62 (SATB $0F00), sprite palette 15.
  cues   [render frame, start frame, end frame (16-bit each), len1, text1, len2, text2] (centred)
         ..., $FFFF.
Pixels: 0 transparent, 1 black outline, 2 white text (plane0 = outline, plane1 = glyph).
Glyphs come from the resident narrow font (yfont.py: ' '..'z', rows 1..14).
All variables are absolute (inside the engine); nothing in zero page is touched."""
import os, json, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asm import Asm
import yfont

Asm.OPS.update({('ST0', 'imm'): 0x03, ('ST1', 'imm'): 0x13, ('ST2', 'imm'): 0x23,
                ('EOR', 'abx'): 0x5D, ('ROL', 'acc'): 0x2A, ('ROR', 'acc'): 0x6A, ('CLI', 'imp'): 0x58,
                ('NOP', 'imp'): 0xEA, ('ADC', 'abx'): 0x7D, ('STA', 'zpx'): 0x95, ('CPX', 'abs'): 0xEC,
                ('CMP', 'abx'): 0xDD, ('EOR', 'imm'): 0x49, ('ROR', 'abs'): 0x6E, ('AND', 'abs'): 0x2D,
                ('DEC', 'acc'): 0x3A})
PREP = {'scene39': 'scene38', 'scene42': 'scene41', 'scene47': 'scene46'}  # scene without room: previous scene carries its engine
WRAM_BLOB, WRAM_END = 0x3BE0, 0x4000                  # work RAM never used by the game (zero in every state; a table ends at $3ABB)
COLS = 28; NSPR = 7
VRAM0 = 0x0800; SATB = 0x0F00; SAT0 = 56
FPS = 59.94
MAGIC_AT = 0x7FFA
CALL_VEC = 0xE03F                            # BIOS call the engine's START wraps: AD_CPLAY (voice), CD_PLAY $E012 (CD-audio scenes)
CDDA_MODE = False
SHADOW = {'scene38', 'scene39'}               # scenes whose engine keeps the VDC register shadow $4A (st0_shadow): scene 38's raster IRQ turned our address bytes into VRAM writes; everywhere else it made lines blink (intro, test_KC)
POSTREG = set() if os.environ.get('NOPOSTREG') else {'track05', 'track06'}   # (test_KR) intro: while POST runs, the nested vblank IRQ's register re-select is pointed away
                                   # from the VDC (see POST)
SEIADDR = set()  # was {'track05', 'track06'} (test_KF): fixed the dots but the intro's pictures fell ~1.5 s behind the narration around 80-95 s            # address sets (ST0 #0/#1 + two bytes) run with interrupts off: the intro's raster IRQ landed between the bytes and turned them into VRAM writes (mushroom-cloud sky dotted, test_KE)
RCR_SAFE = {'track09'}                     # scenes with a raster interrupt on every line: POST with interrupts off, no full checks
RES_HOOK = 0x5FDF; HOOK_SITE = 0x40E9
# scenes with a slow shot (the frame code takes 2 vblanks; the vblank IRQ skips the frame between): the clock
# counts the game's vblank counter $78 (it counts every vblank) instead of our calls, and the sprite table is
# sent to the screen only when complete (one-shot SATB DMA asked for in POST; the scene's own start sets auto DMA)
SLOW = {'scene13', 'scene15', 'scene16', 'scene18', 'scene20', 'scene23', 'scene28', 'scene30'}
SLOW_CLK = set(os.environ.get('SLOWCLK', ','.join(SLOW)).split(',')) | {'track05', 'track06'};   # (intro: the scene's frame code overruns, so FRAME misses vblanks)
SLOW_DMA = set(os.environ.get('SLOWDMA', ','.join(SLOW)).split(','))
Y_TOP = 20                          # screen y of row 0 of cues marked '^' (SPLIT: row 0 a label at the top, row 1 at the bottom; '^#': both on boxes, row 1 raised 12 px)
Y_SCREEN = 172                     # screen y of the 32-px subtitle band (set per scene if needed)

def resident_hook():
    a = Asm(RES_HOOK)
    # every frame, every program: SAT DMA automatic (a SLOW scene's FRAME turns it off again for its own frames;
    # gameplay or a scene after a SLOW one would otherwise show no sprites)
    a.st0('imm', 15); a.st1('imm', 0x10); a.st2('imm', 0); a.lda('zp', 0x4A); a.sta('abs', 0x0000)
    a.lda('abs', MAGIC_AT); a.cmp('imm', ord('Y')); a.bne('rel', 'X')
    a.lda('abs', MAGIC_AT + 1); a.cmp('imm', ord('S')); a.bne('rel', 'X')
    a.jsr('abs', MAGIC_AT + 2)
    a.label('X'); a.cli(); a.jmp('ind', 0x2072)
    return a.assemble()

# ---------------------------------------------------------------- text and timing
def clean(t):
    t = t.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    t = t.replace('—', '-').replace('–', '-').replace('…', '...')
    return re.sub(r'[^ -z]', '', t).strip()

def wrap(text, cols=COLS):
    if '_' in text:                                  # '_': the line break is set by hand
        p = [x.strip() for x in text.split('_', 1)]; return p if all(len(x) <= cols for x in p) else None
    if len(text) <= cols: return [text]
    w = text.split(); best = None
    for i in range(1, len(w)):
        a, b = ' '.join(w[:i]), ' '.join(w[i:])
        if len(a) > cols or len(b) > cols: continue
        s = max(len(a), len(b)) - (4 if a[-1] in ',.!?;:' else 0)
        if best is None or s < best[0]: best = (s, [a, b])
    return best[1] if best else None

def split_cues(cues):
    """Cue text that needs more than 2 lines is split into parts timed by length."""
    out = []
    for c in cues:
        if c['en'] == '<blank>':                      # an invisible cue (one blank glyph): makes the next cue be prepared after it shows
            out.append((c['start'], c['end'], BOXFILL)); continue
        t = clean(c['en'])
        if not t: continue
        top = ''
        while t[:1] in ('^', '#'): top += t[0]; t = t[1:]          # '^': top of the screen, '#': black box behind the cue
        lag = c.get('lag', 0) / FPS                    # measured clock lag at this line: show it that much earlier
        if wrap(t): out.append((c['start'] - lag, c['end'] - lag, top + t)); continue
        parts = []; cur = []
        for w in t.split():
            if cur and not wrap(' '.join(cur + [w])): parts.append(' '.join(cur)); cur = [w]
            else: cur.append(w)
        parts.append(' '.join(cur)); tot = sum(len(p) for p in parts); s = c['start']
        for p in parts:
            dur = (c['end'] - c['start']) * len(p) / tot; out.append((s, s + dur, top + p)); s += dur
    return out

def timeline(cues):
    """-> list of (prepare frame, start frame, end frame, [line1, line2]). A cue is prepared while the
    previous one shows and replaces it at its start frame."""
    out = []
    for s, e, t in split_cues(cues):
        top = '^' in t[:2]; box = '#' in t[:2]; t = t.lstrip('^#')
        fs = max(int(round(s * FPS)) - EARLY, 0); fe = max(int(round(e * FPS)) + 12 - EARLY, fs + 50)
        lines = wrap(t); lines = lines if len(lines) == 2 else ['', lines[0]]   # one line: bottom
        # the same line again (usually a second speaker repeating an order): a clear blank of 24 frames
        # (0.4 s) between the two so each reads as its own line. The first keeps at least 30 frames;
        # if that is not enough room, the second starts a little later.
        gap = 24 if out and out[-1][3] == lines else 0
        if out and out[-1][2] > fs - gap:
            e1 = max(fs - gap, out[-1][1] + 30); out[-1] = out[-1][:2] + (e1,) + out[-1][3:]
            fs = max(fs, e1 + gap); fe = max(fe, fs + 40)
        if box and top:                            # SPLIT: row 0 a label at the top (box behind its letters only), row 1 at the bottom on a full box
            lines = [lines[0], (' ' * ((COLS - len(lines[1])) // 2) + lines[1]).ljust(COLS).replace(' ', BOXFILL)]
        elif box:                                  # every column of both rows drawn, opaque: a box as wide as the subtitle area
            lines = [(' ' * ((COLS - len(l)) // 2) + l).ljust(COLS).replace(' ', BOXFILL) for l in lines]
        out.append((max(fs - LEAD, 0), fs, fe, lines))
        if top: TOPS.add(fs)
        if box: BOXES.add(fs)
    return out
TOPS = set()                                # start frames of cues shown at the top of the screen
BOXES = set()                               # ... and of cues drawn on a black box
BOXFILL = '{'                                # past the font's last letter: GPTR draws it blank

def cue_bytes(cues):
    b = bytearray()
    for fr, fs, fe, lines in timeline(cues):
        b += fs.to_bytes(2, 'little') + (fe | (0x8000 if fs in TOPS else 0) | (0x4000 if fs in BOXES else 0)).to_bytes(2, 'little')
        for l in lines: b += bytes([len(l)]) + l.encode('ascii')
    return bytes(b + b'\xff\xff')

# ---------------------------------------------------------------- engine (v2)
EARLY = 6                                   # show every cue 0.1 s early: the clock can lag the voice a little (frames lost
                                            # while the game reads the CD with interrupts off), never run ahead
LEAD = 90                                   # frames before a cue's start at which it starts being prepared
BSS = 0x3ABC; BSS_LEN = 0x1CC                # shared variables in work RAM ($3ABC-$3C87; zero in every save state; a game table ends at $3ABB)
TRACK2_LBA = 3590                           # data track start on the disc (cue: 00:47:65)
AD_REQ = 0x22A4                             # System Card: 1 while a refill is pending (set the instant playback crosses a 32 KB half)
AD_LBA = 0x22A3                             # System Card: low byte of the next ADPCM-stream sector (+16 per refill)
WBASE = 0x3C55                              # work RAM $3C40-$3FFF: engine code copied there (scene 39)
REFILL = 4.096                              # seconds of voice (16 kHz, as the clips were exported) per refill
POST_SITE = 0x40ED                          # end of every frame handler: STZ <$6F / BRA $40F8
POST_ORIG = bytes([0x64, 0x6F, 0x80, 0x07])

def engine(org, cues_addr, font_m1, y_screen=Y_SCREEN, bss=BSS, cues_bank=0, post_stub=0, split=None, save=(), wcopy=((0x68, 0xA000, 0, WBASE),) * 3, wcode=False, borrow=True, clip=(0, 0)):
    """Subtitle engine (v3). Sprites are 32x16 (4 letters of one line, 2 video cells, 128 words).
    Each cue is prepared while the previous one shows: mark the cells the visible BAT rows and the
    sprite table refer to, pick 128-word pairs of cells that are all zero and not referred to, draw the
    cue's non-empty sprites there, then show it at its start frame. Our sprites take SAT entries
    0..n-1 after the scene's own frame code has run (via the patch of the handler exit at $40ED that
    FRAME arms each frame); what the scene had there moves to entry 63-i and moves back afterwards.
    Released pairs are cleared back to zero, one per frame."""
    U = 2 * NSPR                                       # up to 14 sprites (7 per line)
    if GAMEBSS: bss = GAMEBSS                          # gameplay clips: the game uses $3ABC-$3BDF there
    a = Asm(org); nxt = [bss]
    def st0_shadow(mode, n, _a=a):
        # the game's raster IRQ ends by selecting the VDC register held in $4A (LDA $4A / STA $0000): keep $4A
        # in step with ours, or an IRQ between our ST0 #1 (MARR) and its two data bytes turns the second byte into
        # a VRAM write at the game's write address (scene 38: the lava sky tile $100 filled with dots; user)
        _a.items.append(('D', bytes([0x64, 0x4A]) + b''.join(bytes([0x87 + 16 * b, 0x4A]) for b in range(5) if n >> b & 1)))
        _a.items.append(('I', 'ST0', mode, n))
    if SCENE_KEY[:7] in SHADOW: a.st0 = st0_shadow
    if os.environ.get('STRESS') and SCENE_KEY[:7] in ('track05', 'track06'):   # test only: widen every address set
        _st = [0]
        def st0_stress(mode, n, _a=a):
            _a.items.append(('I', 'ST0', mode, n))
            if n in (0, 1):
                _st[0] += 1; L = f'XSTR{_st[0]}'
                _a.phx(); _a.ldx('imm', 0xC0); _a.label(L); _a.dex(); _a.bne('rel', L); _a.plx()
        a.st0 = st0_stress
    if split:
        sm = dict(split) if isinstance(split, list) else {split[0]: split[1]}
        real_label = a.label
        def label(n, _r=real_label):
            if n in sm: a.seg(sm[n])
            _r(n)
        a.label = label
    def var(n, size=1):
        a.equ(n, nxt[0]); nxt[0] += size
    for n, sz in (('CLK', 2), ('PTR', 2), ('ON', 1), ('CBANK', 1), ('PS', 1), ('LEN', 1), ('K', 1), ('CELL', 1),
                  ('T1', 1), ('AH', 1), ('IDX', 1), ('SCN', 2), ('AQ', 1), ('NQ', 1), ('CQ', 1), ('TAKEN', 0),
                  ('CLRN', 1), ('CAP', 1), ('NST', 2), ('NEND', 2), ('CEND', 2), ('SB', 2), ('W0', 8),
                  ('NCOL', U), ('NADR', U), ('CCOL', U), ('CADR', U), ('CLR', U),
                  ('REF', 64), ('BUF', 2 * COLS), ('GL', 18), ('GR', 18), ('HL', 18), ('HR', 18),
                  ('LPRV', 1), ('TGT', 2), ('HALF', 1), ('LON', 1), ('BQ', 1), ('PASS', 1), ('SLT', 1),
                  ('SFREE', 2), ('NSL', U), ('CSL', U), ('CLS', U), ('REDO', 1), ('CPTR', 2), ('CPB', 1), ('BMAP', 32), ('MROW', 1), ('MCNT', 1), ('HMASK', 8), ('WCNT', 1), ('TRG', 1), ('ROT', 1), ('CKS', 1), ('RCLR', 1), ('HID', 1), ('V78', 1), ('WCOL', 1), ('SIG', 1), ('HOLD', 1), ('K2', 1), ('TRY', 1), ('YF', 1)):
        var(n, sz)
    assert nxt[0] - bss <= BSS_LEN, nxt[0] - bss
    assert nxt[0] <= WBASE, hex(nxt[0])
    W = lambda k: f'W0+{k}' if k else 'W0'
    # ---- START: replaces the scene's JSR $E03F ----
    a.label('START')
    if not GAMEBSS: a.jsr('abs', CALL_VEC)            # (gameplay clips: the stub calls the sound routine before mapping our banks)
    a.pha()
    # this scene's work-RAM code first: ZAPOLD (and the PCHK it calls) may run from work RAM, which still
    # holds the previous scene's code until this copy (scene 14 jumped into scene 13's code and lost the
    # System Card's result: the game retried the voice forever)
    for q, (wb, wsrc, wlen, wdst) in enumerate(wcopy if wcode else ()):   # code for work RAM (exact byte counts)
        a.lda('imm', wlen & 0xFF); a.sta('abs', 'T1'); a.lda('imm', wlen >> 8); a.sta('abs', 'AH'); a.ora('abs', 'T1')
        a.bne('rel', f'WC{q}'); a.jmp('abs', f'WCX{q}')
        a.label(f'WC{q}'); a.tma('imm', 0x20); a.pha(); a.lda('imm', wb); a.tam('imm', 0x20)
        a.lda('imm', wsrc & 0xFF); a.sta('abs', f'WCA{q}+1'); a.lda('imm', wsrc >> 8); a.sta('abs', f'WCA{q}+2')
        a.lda('imm', wdst & 0xFF); a.sta('abs', f'WCB{q}+1'); a.lda('imm', wdst >> 8); a.sta('abs', f'WCB{q}+2')
        a.label(f'WCA{q}'); a.lda('abs', 0xA000); a.label(f'WCB{q}'); a.sta('abs', 0x3D00)
        a.inc('abs', f'WCA{q}+1'); a.bne('rel', f'WD{q}'); a.inc('abs', f'WCA{q}+2')
        a.label(f'WD{q}'); a.inc('abs', f'WCB{q}+1'); a.bne('rel', f'WE{q}'); a.inc('abs', f'WCB{q}+2')
        a.label(f'WE{q}'); a.lda('abs', 'T1'); a.bne('rel', f'WF{q}'); a.dec('abs', 'AH')
        a.label(f'WF{q}'); a.dec('abs', 'T1'); a.lda('abs', 'T1'); a.ora('abs', 'AH'); a.bne('rel', f'WCA{q}')
        a.pla(); a.tam('imm', 0x20)
        a.label(f'WCX{q}')
    if not LITE: a.jsr('abs', 'ZAPOLD')
    a.ldx('imm', 0)
    a.label('Y0'); a.stz('abx', bss); a.stz('abx', WBASE - 0x100); a.inx(); a.bne('rel', 'Y0')   # variables only: work-RAM code (just copied) starts at WBASE
    a.lda('imm', cues_addr & 0xFF); a.sta('abs', 'PTR'); a.lda('imm', cues_addr >> 8); a.sta('abs', 'PTR+1')
    msk = (1 << len(save)) - 1; a.lda('imm', msk & 0xFF); a.sta('abs', 'SFREE'); a.lda('imm', msk >> 8); a.sta('abs', 'SFREE+1')
    a.lda('imm', 32); a.sta('abs', 'BQ')
    a.ldx('imm', U - 1); a.lda('imm', 0xFF)
    a.label('Y1'); a.sta('abx', 'NSL'); a.sta('abx', 'CSL'); a.dex(); a.bpl('rel', 'Y1')
    a.lda('imm', cues_bank); a.sta('abs', 'CBANK'); a.tam('imm', 0x20)
    a.lda('imm', 1); a.sta('abs', 'ON')
    if MSK_ADDR: a.jsr('abs', 'MSKAPP')
    a.pla(); a.rts()
    # MSKAPP: mark in REF the cells this scene shows as blank tiles (work/blankmask, logged per scene):
    # (index, bits) pairs in bank $68, $FF ends; such cells must stay blank, so cues never go there
    a.label('MSKAPP')
    if MSK_ADDR:                                     # (the list sits in a cue space: map its bank at $A000)
        a.tma('imm', 0x20); a.pha(); a.lda('imm', MSK_BANK); a.tam('imm', 0x20); a.ldx('imm', 0)
        a.label('MA0'); a.lda('abx', MSK_ADDR); a.cmp('imm', 0xFF); a.beq('rel', 'MA8'); a.tay()
        a.lda('abx', MSK_ADDR + 1); a.ora('aby', 'REF'); a.sta('aby', 'REF'); a.inx(); a.inx(); a.bra('rel', 'MA0')
        a.label('MA8'); a.pla(); a.tam('imm', 0x20)
    a.label('MA9'); a.rts()
    if not LITE:
        # ZAPOLD: the scene before (its variables are still here) may have left a line, a half-drawn cue or
        # released pairs in video memory: clear them, or the next shot can show them while its tiles load
        a.label('ZAPOLD'); a.lda('abs', 'ON'); a.beq('rel', 'ZO9')
        a.ldx('abs', 'CQ')
        a.label('ZO0'); a.dex(); a.bmi('rel', 'ZO1'); a.lda('abx', 'CADR'); a.ldy('abx', 'CSL'); a.jsr('abs', 'ZAP1'); a.bra('rel', 'ZO0')
        a.label('ZO1'); a.lda('abs', 'PS'); a.cmp('imm', 4); a.bcc('rel', 'ZO3'); a.ldx('abs', 'K')
        a.label('ZO2'); a.dex(); a.bmi('rel', 'ZO3'); a.lda('abx', 'NADR'); a.ldy('abx', 'NSL'); a.jsr('abs', 'ZAP1'); a.bra('rel', 'ZO2')
        a.label('ZO3'); a.ldx('abs', 'CLRN')
        a.label('ZO4'); a.dex(); a.bmi('rel', 'ZO9'); a.lda('abx', 'CLR'); a.ldy('abx', 'CLS'); a.jsr('abs', 'ZAP1'); a.bra('rel', 'ZO4')
        a.label('ZO9'); a.rts()
        a.label('ZAP1'); a.cmp('imm', 0xFF); a.beq('rel', 'ZZ9'); a.cpy('imm', 0xFF); a.bne('rel', 'ZZ9')   # borrowed: leave
        a.phx(); a.sta('abs', 'IDX'); a.jsr('abs', 'PCHK'); a.bne('rel', 'ZZ8')
        a.lda('imm', 0); a.jsr('abs', 'PADR'); a.jsr('abs', 'MWA'); a.ldy('imm', 128)
        a.label('ZZ1'); a.st1('imm', 0); a.st2('imm', 0); a.dey(); a.bne('rel', 'ZZ1')
        a.label('ZZ8'); a.plx()
        a.label('ZZ9'); a.rts()
    # ---- FRAME (before the scene's frame code) ----
    a.label('FRAME')
    # keep the game's VDC register shadow $4A: our ST0s set it (see st0_shadow), the interrupted code needs its own back
    if SCENE_KEY[:7] in SHADOW:
        a.lda('zp', 0x4A); a.pha(); a.jsr('abs', 'FRAMEB'); a.pla(); a.sta('zp', 0x4A); a.rts()
        a.label('FRAMEB')
    if SURVEY:          # logging build: no subtitles. REF gets every cell whose tile the visible screen shows
        # from planes 0/1 (tile & 2 == 0) while all zero, in two whole passes running (~1 s): a blank tile
        # the scene expects to stay blank. One visible BAT row (33 entries from the scroll) per frame.
        a.jsr('abs', 'LOG'); a.rts()
        a.label('LOG')
        a.lda('zp', 0x4E); a.and_('imm', 3); a.cmp('imm', 3); a.bne('rel', 'LG2'); a.lda('imm', 2)
        a.label('LG2'); a.sta('abs', 'K'); a.tax(); a.lda('abx', 'LGW'); a.dec('acc'); a.sta('abs', 'CAP')
        a.lda('abs', 0x2FD9); a.sta('abs', 'T1'); a.lda('abs', 0x2FDA)
        a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1')
        a.lda('abs', 'T1'); a.clc(); a.adc('abs', 'SCN'); a.sta('abs', 'T1')
        a.lda('zp', 0x4E); a.and_('imm', 4); a.beq('rel', 'LG3'); a.lda('imm', 63); a.bra('rel', 'LG4')
        a.label('LG3'); a.lda('imm', 31)
        a.label('LG4'); a.and_('abs', 'T1'); a.stz('abs', 'AH')
        a.ldx('abs', 'K'); a.ldy('imm', 5)
        a.label('LG5'); a.cpx('imm', 0); a.beq('rel', 'LG6'); a.iny(); a.dex(); a.bra('rel', 'LG5')
        a.label('LG6'); a.asl('acc'); a.rol('abs', 'AH'); a.dey(); a.bne('rel', 'LG6')
        a.sta('abs', 'TGT'); a.lda('abs', 'AH'); a.sta('abs', 'TGT+1')
        a.lda('abs', 0x2FD6); a.sta('abs', 'T1'); a.lda('abs', 0x2FD7)
        a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1')
        a.lda('abs', 'T1'); a.sta('abs', 'IDX'); a.lda('imm', 33); a.sta('abs', 'LEN')
        a.label('LG7')
        a.lda('abs', 'IDX'); a.and_('abs', 'CAP'); a.clc(); a.adc('abs', 'TGT'); a.sta('abs', 'T1')
        a.lda('abs', 'TGT+1'); a.adc('imm', 0); a.sta('abs', 'AH')
        (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 1); a.lda('abs', 'T1'); a.sta('abs', 0x0002); a.lda('abs', 'AH'); a.sta('abs', 0x0003); a.plp() if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 2)
        a.lda('abs', 0x0002); a.sta('abs', 'W0'); a.lda('abs', 0x0003); a.and_('imm', 7); a.sta('abs', 'W0+1')
        a.lda('abs', 'W0'); a.and_('imm', 2); a.bne('rel', 'LG8')
        a.lda('abs', 'W0+1'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.sta('abs', 'AH')
        a.lda('abs', 'W0'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.ora('abs', 'AH'); a.tax()
        a.lda('abs', 'W0'); a.lsr('acc'); a.lsr('acc'); a.and_('imm', 7); a.tay(); a.lda('aby', 'LGB'); a.sta('abs', 'T1')
        a.and_('abx', 'REF'); a.bne('rel', 'LG8')
        a.lda('abs', 'W0'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.sta('abs', 'W0+2')
        a.lda('abs', 'W0+1'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.sta('abs', 'W0+3')
        a.lda('abs', 'W0'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.ora('abs', 'W0+3'); a.sta('abs', 'W0+3')
        (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 1); a.lda('abs', 'W0+2'); a.sta('abs', 0x0002); a.lda('abs', 'W0+3'); a.sta('abs', 0x0003); a.plp() if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 2)
        a.ldy('imm', 16); a.lda('imm', 0)
        a.label('LZ'); a.ora('abs', 0x0002); a.ora('abs', 0x0003); a.dey(); a.bne('rel', 'LZ')
        a.cmp('imm', 0); a.bne('rel', 'LG8')
        a.lda('abs', 'T1'); a.ora('abx', 'BUF'); a.sta('abx', 'BUF')       # BUF: this pass; BUF+64: last pass
        a.label('LG8'); a.inc('abs', 'IDX'); a.dec('abs', 'LEN'); a.beq('rel', 'LG9'); a.jmp('abs', 'LG7')
        a.label('LG9')
        a.inc('abs', 'SCN'); a.lda('abs', 'SCN'); a.cmp('imm', 29); a.bcc('rel', 'LGS'); a.stz('abs', 'SCN')
        a.ldx('imm', 63)
        a.label('LGU'); a.lda('abx', 'BUF'); a.ora('abx', 'NCOL'); a.sta('abx', 'NCOL')      # NCOL..: any single pass
        a.lda('abx', 'BUF'); a.and_('abx', 'BUF+64'); a.ora('abx', 'REF'); a.sta('abx', 'REF')
        a.lda('abx', 'BUF'); a.sta('abx', 'BUF+64'); a.stz('abx', 'BUF'); a.dex(); a.bpl('rel', 'LGU')
        a.label('LGS'); a.lda('zp', 0x4A); a.sta('abs', 0x0000); a.rts()
        a.label('LGW'); a.db(bytes([32, 64, 128]))
        a.label('LGB'); a.db(bytes([1, 2, 4, 8, 16, 32, 64, 128]))
        if os.environ.get('SUBSURVEYMIN'):        # logger only (scene 39 has no room for the whole engine)
            for n in ('F1', 'F5', 'RELEASE', 'CLEAR1', 'WATCH', 'SFREEB', 'CHECK', 'PCHK', 'P0', 'P1', 'P2', 'P3', 'P4', 'GEQ', 'POST', 'RD0'):
                a.label(n); a.rts()
            return a
    if not SURVEY: a.lda('abs', 'ON'); a.bne('rel', 'F1'); a.rts()
    a.label('F1')
    if SCENE_KEY[:7] in SLOW_DMA:                  # auto SAT DMA off (the resident hook turned it on): SPOST sends the table
        a.st0('imm', 15); a.st1('imm', 0); a.st2('imm', 0); a.lda('zp', 0x4A); a.sta('abs', 0x0000)
    if SCENE_KEY[:7] in SLOW_CLK:                  # X = vblanks since the last call (1-3 counts; else 1: a load)
        a.lda('zp', 0x78); a.sec(); a.sbc('abs', 'V78'); a.pha()     # (on the stack: X is left alone)
    a.lda('zp', 0x78); a.sta('abs', 'V78')
    # a shot change can reload sprite palette 15 (black text): while a cue shows, set its 2 colours again (in vblank)
    a.lda('abs', 'CQ'); a.beq('rel', 'FPL')
    a.lda('imm', 0xF1); a.sta('abs', 0x0402); a.lda('imm', 0x01); a.sta('abs', 0x0403)
    a.stz('abs', 0x0404); a.stz('abs', 0x0405); a.lda('imm', 0xFF); a.sta('abs', 0x0404); a.lda('imm', 0x01); a.sta('abs', 0x0405)
    # some shots leave the sprite layer off (System Card CR shadow $F3 without bit 6): while a cue shows, turn it on
    a.lda('zp', 0xF3); a.and_('imm', 0x40); a.bne('rel', 'FPL')
    a.st0('imm', 5); a.lda('zp', 0xF3); a.ora('imm', 0x40); a.sta('abs', 0x0002); a.lda('zp', 0xF4); a.sta('abs', 0x0003)
    a.lda('zp', 0x4A); a.sta('abs', 0x0000)
    a.label('FPL')
    a.lda('imm', 0x4C); a.sta('abs', POST_SITE)
    a.lda('imm', post_stub & 0xFF); a.sta('abs', POST_SITE + 1); a.lda('imm', post_stub >> 8); a.sta('abs', POST_SITE + 2)
    a.inc('abs', 'CLK'); a.bne('rel', 'F2'); a.inc('abs', 'CLK+1')
    a.label('F2')
    if SCENE_KEY[:7] in SLOW_CLK:                  # the vblanks this call stands for, beyond the one counted
        a.pla(); a.dec('acc'); a.beq('rel', 'FM9'); a.cmp('imm', 3); a.bcs('rel', 'FM9')
        a.clc(); a.adc('abs', 'CLK'); a.sta('abs', 'CLK'); a.bcc('rel', 'FM9'); a.inc('abs', 'CLK+1')
        a.label('FM9')
    # keep CLK in step with the voice. The System Card streams the clip into the 64 KB ADPCM buffer, so the
    # voice that has played is about (sectors read - 31) sectors when a refill lands (measured 30.4 buffered; never more than 32); $22A2/$22A3 is the next sector to read.
    # One sector = 4096 samples = 15.344 frames (16 kHz, as the clips were exported). The game misses frames
    # while it reads the CD, so on every read CLK moves forward to (read - 31) * 15.344 if it is behind.
    # The System Card starts playback only after the first 32 sectors are in, when START returns, so CLK 0 = voice 0.
    if not CDDA_MODE:                              # CD-audio scenes: CLK counts vblanks from CD_PLAY (no ADPCM stream to sync to)
        lba0 = clip[0] + 32; lend = clip[0] + clip[1]                 # 31: measured fill when a refill lands (30.4)
        # exact: the moment a refill is requested the buffer holds exactly 16 sectors, so the voice has played
        # (read - 16) sectors; $22A4 goes 0 -> 1 at that moment (set from the ADPCM half/end interrupt)
        a.lda('abs', AD_REQ); a.beq('rel', 'SZ0'); a.ldx('abs', 'TRG'); a.bne('rel', 'SZ0')
        a.sta('abs', 'TRG'); a.sec(); a.lda('abs', AD_LBA); a.sbc('imm', (clip[0] + 16) & 0xFF); a.sta('abs', 'HALF')
        a.lda('abs', AD_LBA - 1); a.sbc('imm', (clip[0] + 16) >> 8); a.sta('abs', 'LON'); a.bcc('rel', 'SYd')
        a.cmp('imm', 4); a.bcs('rel', 'SYd'); a.ldy('imm', 1); a.bne('rel', 'SYT')      # Y=1: exact
        a.label('SZ0'); a.sta('abs', 'TRG')
        a.lda('abs', AD_LBA); a.cmp('abs', 'LPRV'); a.beq('rel', 'SYd')
        a.label('SY0'); a.sta('abs', 'LPRV')
        a.lda('abs', AD_LBA - 1); a.cmp('imm', lend >> 8); a.bcc('rel', 'SYc'); a.bne('rel', 'SYd')   # final (short) read: skip
        a.lda('abs', AD_LBA); a.cmp('imm', lend & 0xFF); a.bcc('rel', 'SYc')
        a.label('SYd'); a.jmp('abs', 'SY9')
        a.label('SYc'); a.lda('abs', AD_LBA)
        a.sec(); a.sbc('imm', lba0 & 0xFF); a.sta('abs', 'HALF')
        a.lda('abs', AD_LBA - 1); a.sbc('imm', lba0 >> 8); a.sta('abs', 'LON'); a.bcc('rel', 'SYd')
        a.cmp('imm', 4); a.bcs('rel', 'SYd')
        a.label('SYb')                                 # X = read - 32 (0..1023) in HALF/LON
        a.ldy('imm', 0)                                # landing: assume it landed at once (never ahead); the exact sync is the trigger above
        a.label('SYT')
        a.lda('abs', 'HALF'); a.sta('abs', 'TGT'); a.lda('abs', 'LON'); a.sta('abs', 'TGT+1')
        for _ in range(4): a.asl('abs', 'TGT'); a.rol('abs', 'TGT+1')          # 16X
        a.sec(); a.lda('abs', 'TGT'); a.sbc('abs', 'HALF'); a.sta('abs', 'TGT')
        a.lda('abs', 'TGT+1'); a.sbc('abs', 'LON'); a.sta('abs', 'TGT+1')      # 15X
        for n in (2, 2, 1):                                                   # + X/4 + X/16 + X/32
            for _ in range(n): a.lsr('abs', 'LON'); a.ror('abs', 'HALF')
            a.clc(); a.lda('abs', 'TGT'); a.adc('abs', 'HALF'); a.sta('abs', 'TGT')
            a.lda('abs', 'TGT+1'); a.adc('abs', 'LON'); a.sta('abs', 'TGT+1')
        a.label('SYe'); a.cpy('imm', 1); a.beq('rel', 'SYS')      # exact sync: set (may pull back); landing: only forward
        a.lda('abs', 'TGT'); a.ldx('abs', 'TGT+1'); a.jsr('abs', 'GEQ'); a.bcs('rel', 'SYJ')
        a.label('SYS'); a.lda('abs', 'TGT'); a.sta('abs', 'CLK'); a.lda('abs', 'TGT+1'); a.sta('abs', 'CLK+1')
        a.label('SYJ')
        a.label('SYX')
    a.label('SY9')
    a.lda('abs', 'PTR'); a.sta('abs', 'LD+1'); a.lda('abs', 'PTR+1'); a.sta('abs', 'LD+2')
    a.lda('abs', 'CQ'); a.beq('rel', 'F3')
    a.lda('abs', 'CEND'); a.ldx('abs', 'CEND+1'); a.jsr('abs', 'GEQ'); a.bcc('rel', 'F4')
    a.jsr('abs', 'RELEASE'); a.bra('rel', 'F3')
    a.label('F4')                                     # (CHECK runs in POST, after the scene's frame code)
    a.label('F3')
    a.jsr('abs', 'WATCH')
    for _ in range(4): a.jsr('abs', 'CLEAR1')          # up to 4 released pairs a frame: a cut right after a line
                                                        # can reuse them as blank tiles, so wipe them at once
    a.lda('abs', 'REDO'); a.beq('rel', 'RD9'); a.lda('abs', 'CQ'); a.beq('rel', 'RD8')
    a.lda('abs', 'PS'); a.cmp('imm', 4)
    if LITE: a.bcs('rel', 'RD9')
    else:
        # the next line is (partly) drawn already: the showing one comes first; give the next one's pairs
        # back (it is prepared again after)
        a.bcc('rel', 'RDA'); a.jsr('abs', 'NDROP')
        a.label('RDA')
    a.jsr('abs', 'FREESL'); a.jsr('abs', 'RELEASE')
    # a line taken down with under 40 frames left stays down; otherwise it is drawn again elsewhere
    a.ldy('imm', 40)
    a.label('RDT'); a.sty('abs', 'T1')
    a.sec(); a.lda('abs', 'CEND'); a.sbc('abs', 'T1'); a.pha(); a.lda('abs', 'CEND+1'); a.sbc('imm', 0); a.tax(); a.pla()
    a.jsr('abs', 'GEQ'); a.bcs('rel', 'RD8')
    a.lda('abs', 'CPTR'); a.sta('abs', 'PTR'); a.sta('abs', 'LD+1'); a.lda('abs', 'CPTR+1'); a.sta('abs', 'PTR+1'); a.sta('abs', 'LD+2')
    a.lda('abs', 'CPB'); a.sta('abs', 'CBANK'); a.tam('imm', 0x20); a.stz('abs', 'PS')
    a.label('RD8'); a.stz('abs', 'REDO')
    a.label('RD9')
    a.lda('abs', 'PS'); a.cmp('imm', 5); a.beq('rel', 'F50'); a.jmp('abs', 'F5')
    a.label('F50'); a.lda('abs', 'NST'); a.ldx('abs', 'NST+1'); a.jsr('abs', 'GEQ'); a.bcs('rel', 'F51')
    a.label('F5J'); a.jmp('abs', 'F5')
    a.label('F51')
    a.jsr('abs', 'RELEASE')
    a.ldx('imm', U - 1)
    a.label('F6'); a.lda('abx', 'NCOL'); a.sta('abx', 'CCOL'); a.lda('abx', 'NADR'); a.sta('abx', 'CADR'); a.lda('abx', 'NSL'); a.sta('abx', 'CSL'); a.lda('imm', 0xFF); a.sta('abx', 'NSL'); a.dex(); a.bpl('rel', 'F6')
    a.lda('abs', 'NEND'); a.sta('abs', 'CEND'); a.lda('abs', 'NEND+1'); a.sta('abs', 'CEND+1')
    a.lda('abs', 'NQ'); a.sta('abs', 'CQ')
    if HASTOP:
        a.lda('abs', 'YF'); a.bpl('rel', 'YF0'); a.and_('imm', 0x40); a.beq('rel', 'YFT')
        a.lda('imm', 0x83); a.bra('rel', 'YF1')                  # top + box: SPLIT (row 0 at the top, row 1 at the bottom)
        a.label('YFT'); a.lda('imm', 0x81); a.bra('rel', 'YF1')
        a.label('YF0'); a.lda('imm', 0); a.label('YF1'); a.sta('abs', 'YF')
    a.lda('abs', 'PTR'); a.sta('abs', 'CPTR'); a.lda('abs', 'PTR+1'); a.sta('abs', 'CPTR+1'); a.lda('abs', 'CBANK'); a.sta('abs', 'CPB')
    a.clc(); a.lda('abs', 'PTR'); a.adc('abs', 'LEN'); a.sta('abs', 'PTR')
    a.lda('abs', 'PTR+1'); a.adc('imm', 0); a.sta('abs', 'PTR+1')
    a.stz('abs', 'PS')
    a.stz('abs', 'REDO'); a.jmp('abs', 'CHECK')          # (sprite colours: set every frame in FRAME)
    a.label('F5')
    a.lda('abs', 'PS')
    for n in (0, 1, 2, 3, 4, 6):
        a.cmp('imm', n); a.bne('rel', f'J{n}'); a.jmp('abs', f'P{n}'); a.label(f'J{n}')
    a.label('P5'); a.rts()
    # P6: not enough room while a cue shows: at the next cue's start take the old one down and retry
    a.label('P6')
    a.lda('abs', 'NST'); a.ldx('abs', 'NST+1'); a.jsr('abs', 'GEQ'); a.bcs('rel', 'P61'); a.rts()
    a.label('P61'); a.jsr('abs', 'RELEASE'); a.lda('imm', 0xFE); a.sta('abs', 'AQ'); a.stz('abs', 'K'); a.stz('abs', 'PASS')
    a.lda('imm', 3); a.sta('abs', 'PS'); a.rts()
    # RELEASE: take the showing cue down; its pairs are queued to be cleared
    a.label('RELEASE')
    a.ldx('abs', 'CQ'); a.stz('abs', 'CQ')
    a.label('RL0'); a.dex(); a.bmi('rel', 'RL9')
    a.lda('abx', 'CADR'); a.cmp('imm', 0xFF); a.beq('rel', 'RL0')
    a.ldy('abs', 'CLRN'); a.cpy('imm', U); a.bcs('rel', 'RL0'); a.sta('aby', 'CLR'); a.lda('abx', 'CSL'); a.sta('aby', 'CLS')
    a.inc('abs', 'CLRN'); a.bra('rel', 'RL0')
    a.label('RL9'); a.rts()
    # PADR: MARR/MAWR helper: T1/AH = pair * 128 (+ A offset in words < 128)
    a.label('PADR')
    a.sta('abs', 'T1'); a.lda('abs', 'IDX'); a.lsr('acc'); a.sta('abs', 'AH'); a.lda('imm', 0); a.ror('acc')
    a.ora('abs', 'T1'); a.sta('abs', 'T1'); a.rts()
    # BLANK: Z set if plane 2 of the pair's first cell (8 words) is all zero (pair in IDX)
    a.label('BLANK')
    a.lda('imm', 32); a.ldy('imm', 8)
    a.label('RDOR')                                    # A = OR of Y words from word A of pair IDX
    a.jsr('abs', 'PADR')
    a.jsr('abs', 'MRA')
    a.lda('imm', 0)
    a.label('BL1'); a.ora('abs', 0x0002); a.ora('abs', 0x0003); a.dey(); a.bne('rel', 'BL1')
    a.cmp('imm', 0); a.rts()
    # CLEAR1: clear one released pair per frame, unless the scene has taken it over meanwhile
    a.label('CLEAR1')
    a.ldy('abs', 'CLRN'); a.bne('rel', 'CL0'); a.rts()
    a.label('CL0')
    a.dey(); a.sty('abs', 'CLRN'); a.lda('aby', 'CLR'); a.sta('abs', 'IDX'); a.lda('aby', 'CLS'); a.sta('abs', 'SLT')
    a.jsr('abs', 'BLANK'); a.bne('rel', 'CLT')
    a.lda('abs', 'SLT'); a.cmp('imm', 0xFF); a.bne('rel', 'CLR2')
    a.lda('imm', 0); a.jsr('abs', 'PADR')
    a.jsr('abs', 'MWA')
    a.ldy('imm', 128)
    a.label('CL2'); a.st1('imm', 0); a.st2('imm', 0); a.dey(); a.bne('rel', 'CL2')
    a.rts()
    a.label('CLR2'); a.lda('abs', 'SLT'); a.jsr('abs', 'RESTP')
    a.label('CLT'); a.lda('abs', 'SLT'); a.cmp('imm', 0xFF); a.beq('rel', 'CL9'); a.jsr('abs', 'SFREEB')
    a.label('CL9'); a.rts()
    if not borrow:
        a.label('WATCH'); a.rts()                    # nothing borrowed: nothing to watch
        if not LITE:                                 # (used by NDROP only)
            a.label('GIVE')                          # pair A back to the scene: clear it, unless the scene wrote there
            a.sta('abs', 'IDX'); a.jsr('abs', 'PCHK'); a.bne('rel', 'GV9')
            a.lda('imm', 0); a.jsr('abs', 'PADR'); a.jsr('abs', 'MWA'); a.ldy('imm', 128)
            a.label('GV1'); a.st1('imm', 0); a.st2('imm', 0); a.dey(); a.bne('rel', 'GV1')
            a.label('GV9'); a.rts()
    else:
        # WATCH: 4 rows of the visible background map per frame (a full pass every 8 frames). If the map
        # refers to a pair our sprites are drawn in (the scene cut to a shot whose tiles we borrowed or
        # whose blank tiles we drew in), give the pair back at once and redraw the cue elsewhere.
        a.label('WATCH')
        a.lda('abs', 'CQ'); a.bne('rel', 'WA0'); a.lda('abs', 'PS'); a.cmp('imm', 4); a.bcs('rel', 'WA0'); a.rts()
        a.label('WA0')
        a.lda('abs', 'MROW'); a.bne('rel', 'WA2')                 # new pass: rebuild the map of our pairs
        a.ldx('imm', 31)
        a.label('WA1'); a.stz('abx', 'BMAP'); a.dex(); a.bpl('rel', 'WA1')
        a.ldx('abs', 'CQ')
        a.label('WB0'); a.dex(); a.bmi('rel', 'WB1'); a.lda('abx', 'CADR'); a.jsr('abs', 'BSET'); a.bra('rel', 'WB0')
        a.label('WB1'); a.lda('abs', 'PS'); a.cmp('imm', 4); a.bcc('rel', 'WHM')
        a.ldx('abs', 'NQ'); a.cmp('imm', 5); a.beq('rel', 'WB2'); a.ldx('abs', 'K')
        a.label('WB2'); a.dex(); a.bmi('rel', 'WHM'); a.lda('abx', 'NADR'); a.jsr('abs', 'BSET'); a.bra('rel', 'WB2')
        a.label('WHM'); a.ldx('imm', 7)
        a.label('WH5'); a.txa(); a.asl('acc'); a.asl('acc'); a.tay()
        a.lda('aby', 'BMAP'); a.ora('aby', 'BMAP+1'); a.ora('aby', 'BMAP+2'); a.ora('aby', 'BMAP+3'); a.sta('abx', 'HMASK')
        a.dex(); a.bpl('rel', 'WH5')
        a.label('WA2')
        a.label('WA4'); a.ldx('abs', 'PS'); a.lda('abx', 'WROWS'); a.bne('rel', 'WA3'); a.rts()   # rows per frame by state (CPU budget)
        a.label('WA3'); a.sta('abs', 'MCNT')
        a.label('WQ0')
        a.lda('abs', 0x2FD9); a.sta('abs', 'T1'); a.lda('abs', 0x2FDA); a.lsr('acc'); a.ror('abs', 'T1')
        a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1')
        a.lda('abs', 'T1'); a.clc(); a.adc('abs', 'MROW'); a.pha()
        a.lda('zp', 0x4E); a.and_('imm', 4); a.beq('rel', 'WQ1'); a.lda('imm', 63); a.bra('rel', 'WQ2')
        a.label('WQ1'); a.lda('imm', 31)
        a.label('WQ2'); a.sta('abs', 'T1'); a.pla(); a.and_('abs', 'T1'); a.stz('abs', 'AH')
        a.ldx('zp', 0x4E); a.ldy('imm', 5)
        a.pha(); a.txa(); a.and_('imm', 3); a.cmp('imm', 3); a.bne('rel', 'WQ3'); a.dec('acc')
        a.label('WQ3'); a.tax(); a.pla()
        a.label('WQ4'); a.cpx('imm', 0); a.beq('rel', 'WQ5'); a.iny(); a.dex(); a.bra('rel', 'WQ4')
        a.label('WQ5'); a.asl('acc'); a.rol('abs', 'AH'); a.dey(); a.bne('rel', 'WQ5')
        # only the 32 columns on screen (from the scroll): the hidden half can hold a stale shot's map
        a.sta('abs', 'TGT'); a.lda('abs', 'AH'); a.sta('abs', 'TGT+1')
        a.lda('abs', 0x2FD6); a.sta('abs', 'T1'); a.lda('abs', 0x2FD7)
        a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1')
        a.lda('zp', 0x4E); a.and_('imm', 3); a.tax(); a.lda('abx', 'WTAB'); a.dec('acc'); a.sta('abs', 'SLT')
        a.and_('abs', 'T1'); a.sta('abs', 'WCOL'); a.lda('imm', vis_cols()); a.sta('abs', 'WCNT')
        a.label('WS0')
        a.lda('abs', 'WCOL'); a.clc(); a.adc('abs', 'TGT'); a.sta('abs', 'T1'); a.lda('abs', 'TGT+1'); a.adc('imm', 0); a.sta('abs', 'AH')
        # low byte first: the VDC starts the read when the high byte is written
        (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 1); a.lda('abs', 'T1'); a.sta('abs', 0x0002); a.lda('abs', 'AH'); a.sta('abs', 0x0003); a.plp() if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 2)
        a.ldx('abs', 0x0002); a.lda('abs', 0x0003); a.and_('imm', 7); a.tay(); a.lda('aby', 'HMASK'); a.bne('rel', 'WS1')
        a.label('WSN'); a.inc('abs', 'WCOL'); a.lda('abs', 'WCOL'); a.and_('abs', 'SLT'); a.sta('abs', 'WCOL')
        a.dec('abs', 'WCNT'); a.bne('rel', 'WS0'); a.bra('rel', 'WS9')
        a.label('WS1')                                   # tile hi bits match one of our regions: exact test
        a.txa(); a.and_('imm', 2); a.bne('rel', 'WSN')   # tiles from planes 2/3 of our cells stay zero: harmless
        a.tya(); a.asl('acc'); a.asl('acc'); a.sta('abs', 'T1')
        a.txa(); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.pha(); a.and_('imm', 7); a.tay(); a.lda('aby', 'BIT'); a.sta('abs', 'AH')
        a.pla(); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.ora('abs', 'T1'); a.tax(); a.lda('abx', 'BMAP'); a.and_('abs', 'AH')
        a.beq('rel', 'WSN'); a.jmp('abs', 'WHIT')
        a.label('WS9')
        a.lda('abs', 'MROW'); a.inc('acc'); a.and_('imm', 31); a.sta('abs', 'MROW'); a.beq('rel', 'WQ8')
        a.dec('abs', 'MCNT'); a.beq('rel', 'WQ9'); a.jmp('abs', 'WQ0')
        a.label('WQ8'); a.stz('abs', 'HOLD')            # a whole pass without a hit: forget an earlier one
        a.label('WQ9')
        a.lda('abs', 0x2FD6); a.sta('abs', 'K2'); a.lda('abs', 0x2FD9); a.sta('abs', 'TRY'); a.rts()   # scroll seen
        # a hit right after the scroll changed counts only when the next pass sees one too: at a cut the two
        # scrolls can change a frame apart, showing for that frame a mix of positions the scene never shows.
        # With the scroll steady it counts at once (a flashing picture can show our cells for a frame or two)
        a.label('WHIT'); a.stz('abs', 'MROW')
        a.lda('abs', 0x2FD6); a.cmp('abs', 'K2'); a.bne('rel', 'WHI1'); a.lda('abs', 0x2FD9); a.cmp('abs', 'TRY'); a.beq('rel', 'WHI2')
        a.label('WHI1')
        a.lda('abs', 'HOLD'); a.bne('rel', 'WHI2'); a.inc('abs', 'HOLD'); a.jmp('abs', 'WQ9')
        a.label('WHI2'); a.stz('abs', 'HOLD')
        # the pair the map refers to (BMAP index X, bit AH): never draw there again
        a.txa(); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.sta('abs', 'T1'); a.lda('abs', 'AH')
        a.label('WHB'); a.lsr('acc'); a.beq('rel', 'WHC'); a.inc('abs', 'T1'); a.bra('rel', 'WHB')
        a.label('WHC'); a.lda('abs', 'T1'); a.jsr('abs', 'MREF')
        # showing cue: put every pair back now, drop the sprites, redraw the cue
        a.ldx('abs', 'CQ')
        a.label('WH0'); a.dex(); a.bmi('rel', 'WH2')
        a.lda('abx', 'CADR'); a.cmp('imm', 0xFF); a.beq('rel', 'WH0')
        a.ldy('abx', 'CSL'); a.phx(); a.jsr('abs', 'GIVE'); a.plx()
        a.lda('imm', 0xFF); a.sta('abx', 'CADR'); a.sta('abx', 'CSL'); a.lda('imm', 1); a.sta('abs', 'REDO'); a.bra('rel', 'WH0')
        a.label('WH2')
        # cue being prepared and already (partly) drawn: put its pairs back too and start it over
        a.lda('abs', 'PS'); a.cmp('imm', 4); a.bcc('rel', 'WH9')
        a.ldx('abs', 'NQ'); a.cmp('imm', 5); a.beq('rel', 'WH3'); a.ldx('abs', 'K')
        a.label('WH3'); a.dex(); a.bmi('rel', 'WH4')
        a.lda('abx', 'NADR'); a.ldy('abx', 'NSL'); a.phx(); a.jsr('abs', 'GIVE'); a.plx()
        a.lda('imm', 0xFF); a.sta('abx', 'NSL'); a.bra('rel', 'WH3')
        a.label('WH4'); a.jsr('abs', 'FREESL'); a.stz('abs', 'PS')
        a.label('WH9'); a.rts()
        # GIVE: pair A back to the scene now (slot Y: restore it and free the slot; $FF: clear it), unless
        # the scene has already written its own data there
        a.label('GIVE')
        a.sta('abs', 'IDX'); a.sty('abs', 'SLT'); a.jsr('abs', 'BLANK'); a.bne('rel', 'GV8')
        a.lda('abs', 'SLT'); a.cmp('imm', 0xFF); a.bne('rel', 'GV2')
        a.lda('imm', 0); a.jsr('abs', 'PADR')
        a.jsr('abs', 'MWA')
        a.ldy('imm', 128)
        a.label('GV1'); a.st1('imm', 0); a.st2('imm', 0); a.dey(); a.bne('rel', 'GV1')
        a.rts()
        a.label('GV2'); a.jsr('abs', 'RESTP')
        a.label('GV8'); a.lda('abs', 'SLT'); a.cmp('imm', 0xFF); a.beq('rel', 'GV9'); a.jsr('abs', 'SFREEB')
        a.label('GV9'); a.rts()
        # BSET: mark pair A (not $FF) in BMAP
        a.label('BSET'); a.cmp('imm', 0xFF); a.beq('rel', 'BS9')
        a.pha(); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.tay(); a.pla(); a.and_('imm', 7); a.phx(); a.tax()
        a.lda('abx', 'BIT'); a.plx(); a.ora('aby', 'BMAP'); a.sta('aby', 'BMAP')
        a.label('BS9'); a.rts()
        a.label('WROWS'); a.db(bytes([4, 0, 4, 1, 2, 4, 4]))           # PS 0..6
    if not borrow:                                   # no save slots: stubs only (never borrows)
        a.label('ALLOC'); a.clc()
        for nm in ('SFREEB', 'FREESL', 'SAVEP', 'RESTP'): a.label(nm)
        a.rts()
    else:
        # save slots: SFREEB frees slot A; ALLOC -> A = slot, carry set (carry clear: none); FREESL frees NSL[0..K-1]
        a.label('SFREEB')
        a.pha(); a.and_('imm', 7); a.tay(); a.lda('aby', 'BIT'); a.sta('abs', 'T1'); a.pla(); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.tay()
        a.lda('aby', 'SFREE'); a.ora('abs', 'T1'); a.sta('aby', 'SFREE'); a.rts()
        a.label('ALLOC'); a.ldx('imm', 0)
        a.label('AL0'); a.cpx('imm', max(len(save), 1)); a.beq('rel', 'AL9')
        a.txa(); a.and_('imm', 7); a.tay(); a.lda('aby', 'BIT'); a.sta('abs', 'T1')
        a.txa(); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.tay(); a.lda('aby', 'SFREE'); a.and_('abs', 'T1'); a.bne('rel', 'AL1')
        a.inx(); a.bra('rel', 'AL0')
        a.label('AL1'); a.lda('aby', 'SFREE'); a.eor('abs', 'T1'); a.sta('aby', 'SFREE'); a.txa(); a.sec(); a.rts()
        a.label('AL9'); a.clc(); a.rts()
        a.label('FREESL'); a.ldx('imm', U)
        a.label('FS0'); a.dex(); a.bmi('rel', 'FS9'); a.lda('abx', 'NSL'); a.cmp('imm', 0xFF); a.beq('rel', 'FS0')
        a.phx(); a.jsr('abs', 'SFREEB'); a.plx(); a.lda('imm', 0xFF); a.sta('abx', 'NSL'); a.bra('rel', 'FS0')
        a.label('FS9'); a.rts()
        # SAVEP / RESTP: copy pair IDX (128 words) to / from save slot A (256 bytes each, bank save[0] at save[1])
        for nm, rd in (('SAVEP', True), ('RESTP', False)):
            a.label(nm); a.tax(); a.lda('abx', 'SLH'); a.sta('abs', nm + 'A+2'); a.sta('abs', nm + 'B+2')
            a.lda('imm', 0); a.jsr('abs', 'PADR')
            a.st0('imm', 1 if rd else 0); a.lda('abs', 'T1'); a.sta('abs', 0x0002); a.lda('abs', 'AH'); a.sta('abs', 0x0003); a.st0('imm', 2)
            a.tma('imm', 0x20); a.pha(); a.lda('abx', 'SLB'); a.tam('imm', 0x20)
            a.ldy('imm', 0)
            a.label(nm + '0')
            if rd:
                a.lda('abs', 0x0002); a.label(nm + 'A'); a.sta('aby', 0xA000); a.iny()
                a.lda('abs', 0x0003); a.label(nm + 'B'); a.sta('aby', 0xA000); a.iny()
            else:
                a.label(nm + 'A'); a.lda('aby', 0xA000); a.sta('abs', 0x0002); a.iny()
                a.label(nm + 'B'); a.lda('aby', 0xA000); a.sta('abs', 0x0003); a.iny()
            a.bne('rel', nm + '0')
            a.pla(); a.tam('imm', 0x20); a.rts()
    if borrow:
        a.label('SLH'); a.db(bytes(([h for b, h in save] + [0xA0] * 16)[:16]))
        a.label('SLB'); a.db(bytes(([b for b, h in save] + [0x68] * 16)[:16]))
    # CHECK: drop a showing sprite whose pair the scene has taken back
    a.label('CHECK')
    # if a vblank came while the scene's frame code ran (the game's vblank counter $78 moved since FRAME,
    # or IRQ1 is pending now), the scene has just worked through several frames, perhaps loading a shot
    # into our cells: check every cell in full before POST shows them again
    if SCENE_KEY[:7] not in SLOW and SCENE_KEY[:7] not in RCR_SAFE:   # (SLOW: never - the full check overran the frame, which set it again;
                                                   #  RCR_SAFE: IRQ1 is pending on nearly every frame, and POST must stay short)
        a.lda('zp', 0x78); a.cmp('abs', 'V78'); a.bne('rel', 'KH1'); a.lda('abs', 0x1403); a.and_('imm', 2); a.beq('rel', 'KH0')
        a.label('KH1'); a.inc('abs', 'HID')
    a.label('KH0')
    if SCENE_KEY[:7] in SLOW:                      # (SLOW: the quick look every other frame)
        a.lda('abs', 'CLK'); a.and_('imm', 1); a.beq('rel', 'KS0'); a.jmp('abs', 'K9')
        a.label('KS0')
    a.ldx('abs', 'CQ')
    a.label('K0'); a.dex(); a.bmi('rel', 'K9')
    a.lda('abx', 'CADR'); a.cmp('imm', 0xFF); a.beq('rel', 'K0')
    a.sta('abs', 'IDX'); a.phx(); a.lda('abs', 'HID'); a.beq('rel', 'K0Q'); a.jsr('abs', 'PCHK'); a.bra('rel', 'K0B')
    a.label('K0Q'); a.jsr('abs', 'BLANK'); a.bne('rel', 'K0B'); a.jsr('abs', 'QCHK')
    a.label('K0B'); a.plx(); a.cmp('imm', 0); a.beq('rel', 'K0')
    a.jsr('abs', 'DROPALL')      # a damaged piece takes the whole line down (no half lines), drawn again if time is left
    # and, one showing sprite per frame in turn: if the scene has wiped its cells (glyph plane all zero in
    # both halves) it is gone too, so draw the cue again
    # after a heavy frame also check a prepared next cue; if hit, prepare it again now (not at its start)
    a.label('K9')                                    # (a prepared next cue is checked in POST, one piece a frame)
    a.label('K9A'); a.stz('abs', 'HID'); a.lda('abs', 'CQ'); a.beq('rel', 'KZ')
    if SCENE_KEY[:7] in SLOW:                      # (SLOW: one piece in full every 4th frame)
        a.lda('abs', 'CLK'); a.and_('imm', 3); a.cmp('imm', 1); a.bne('rel', 'KZ')
    a.inc('abs', 'ROT'); a.lda('abs', 'ROT'); a.cmp('abs', 'CQ'); a.bcc('rel', 'KR'); a.stz('abs', 'ROT')
    a.label('KR'); a.ldx('abs', 'ROT'); a.lda('abx', 'CADR'); a.cmp('imm', 0xFF); a.beq('rel', 'KZ'); a.sta('abs', 'IDX')
    a.phx(); a.jsr('abs', 'PCHK'); a.bne('rel', 'KBAD'); a.plx(); a.bra('rel', 'KZ')
    a.label('KBAD'); a.plx(); a.jsr('abs', 'DROPALL')
    a.label('KZ'); a.rts()
    a.label('DROPALL'); a.ldx('abs', 'CQ')
    a.label('DA0'); a.dex(); a.bmi('rel', 'DA9'); a.lda('abx', 'CADR'); a.cmp('imm', 0xFF); a.beq('rel', 'DA0')
    a.jsr('abs', 'MREF')   # the scene uses it: never pick it again
    a.lda('imm', 0xFF); a.sta('abx', 'CADR'); a.lda('abx', 'CSL'); a.cmp('imm', 0xFF); a.beq('rel', 'DA0')
    a.phx(); a.jsr('abs', 'SFREEB'); a.plx(); a.lda('imm', 0xFF); a.sta('abx', 'CSL'); a.bra('rel', 'DA0')
    a.label('MREF'); a.lsr('acc'); a.lsr('acc'); a.tay(); a.lda('imm', 0xFF); a.sta('aby', 'REF'); a.rts()
    if not LITE:
        # ZCHK: Z set if pair IDX is all zero
        a.label('ZCHK'); a.lda('imm', 0); a.jsr('abs', 'PADR'); a.jsr('abs', 'MRA'); a.ldy('imm', 128)
        a.label('ZC0'); a.lda('abs', 0x0002); a.ora('abs', 0x0003); a.bne('rel', 'ZC9'); a.dey(); a.bne('rel', 'ZC0')
        a.label('ZC9'); a.rts()
        # NDROP: the cue being drawn lost a pair: give back the pairs drawn so far and start the cue over
        a.label('NDROP'); a.ldx('abs', 'K')
        a.label('ND0'); a.dex(); a.bmi('rel', 'ND9')
        a.lda('abx', 'NADR'); a.ldy('abx', 'NSL'); a.phx(); a.jsr('abs', 'GIVE'); a.plx()
        a.lda('imm', 0xFF); a.sta('abx', 'NSL'); a.bra('rel', 'ND0')
        a.label('ND9'); a.jsr('abs', 'FREESL'); a.stz('abs', 'PS'); a.rts()          # REF byte of pair A: the scene draws there
    a.label('DA9'); a.lda('imm', 1); a.ldx('abs', 'HID'); a.beq('rel', 'DA8'); a.lda('imm', 2)   # 2: hit by a shot change
    a.label('DA8'); a.sta('abs', 'REDO'); a.rts()
    # PCHK: A <> 0 if pair IDX is no longer ours: glyph plane all zero in both halves (wiped), or the
    # scene's graphics (a colour-3 pixel or anything in plane 2; ours are only colours 1 and 2)
    a.label('PCHK')
    # wiped = the outline plane (plane 0) of both cells all zero. Plane 0 is set wherever a letter is, and
    # in a box cue everywhere but the letters (a box cell can have no letter pixels at all). Only 16 words
    # a cell: more time here in the frame handler can make a scene's CD loads stall (scene 17 froze)
    a.lda('imm', 0); a.ldy('imm', 16); a.jsr('abs', 'RDOR'); a.sta('abs', 'CKS')
    a.lda('imm', 64); a.ldy('imm', 16); a.jsr('abs', 'RDOR'); a.ora('abs', 'CKS'); a.beq('rel', 'PBAD')
    a.stz('abs', 'CKS'); a.jsr('abs', 'DMG'); a.bne('rel', 'PRT')
    a.lda('imm', 64); a.sta('abs', 'CKS'); a.jmp('abs', 'DMG')
    a.label('PBAD'); a.lda('imm', 1)
    a.label('PRT'); a.rts()
    # QCHK: quick look at every showing sprite each frame (rows 4 and 11 of both cells): a colour-3 pixel
    # means the scene has loaded its graphics there, so take the sprite down at once
    a.label('QCHK'); a.ldy('imm', 3)
    a.label('QL'); a.lda('aby', 'QT'); a.sta('abs', 'CKS'); a.phy(); a.jsr('abs', 'ROW'); a.ply(); a.cmp('imm', 0); a.bne('rel', 'QB')
    a.dey(); a.bpl('rel', 'QL')
    a.label('QB'); a.rts()
    a.label('QT'); a.db([4, 11, 68, 75])
    # ROW: A <> 0 if word CKS (plane 0) and word CKS+16 (plane 1) of pair IDX share a set bit
    a.label('ROW'); a.lda('abs', 'CKS'); a.jsr('abs', 'PADR')
    a.jsr('abs', 'MRA')
    a.lda('abs', 0x0002); a.pha(); a.lda('abs', 0x0003); a.pha()
    a.lda('abs', 'CKS'); a.clc(); a.adc('imm', 16); a.jsr('abs', 'PADR')
    a.jsr('abs', 'MRA')
    a.lda('abs', 0x0002); a.sta('abs', 'T1'); a.lda('abs', 0x0003); a.sta('abs', 'AH')
    a.pla(); a.and_('abs', 'AH'); a.sta('abs', 'AH'); a.pla(); a.and_('abs', 'T1'); a.ora('abs', 'AH'); a.rts()
    # DMG: A <> 0 if cell CKS (0 or 64 words into pair IDX) has a colour-3 pixel or anything in plane 2
    a.label('DMG'); a.lda('abs', 'CKS'); a.sta('abs', 'SLT'); a.ldy('imm', 0)
    a.label('DM0'); a.tya(); a.clc(); a.adc('abs', 'SLT'); a.sta('abs', 'CKS'); a.phy(); a.jsr('abs', 'ROW'); a.ply(); a.cmp('imm', 0); a.bne('rel', 'DM9')
    a.iny(); a.cpy('imm', 16); a.bne('rel', 'DM0')
    a.lda('abs', 'SLT'); a.clc(); a.adc('imm', 32); a.ldy('imm', 16); a.jmp('abs', 'RDOR')
    a.label('DM9'); a.rts()
    # P0: next cue: wait for its prepare frame; BUF, list of non-empty sprites, scan set-up
    a.label('P0')
    a.ldy('imm', 1); a.jsr('abs', 'GET'); a.cmp('imm', 0xFE); a.bcc('rel', 'I1'); a.beq('rel', 'P0C'); a.rts()
    a.label('P0C')
    a.ldy('imm', 4); a.jsr('abs', 'GET'); a.pha()
    a.ldy('imm', 2); a.jsr('abs', 'GET'); a.tax(); a.iny(); a.jsr('abs', 'GET')
    a.sta('abs', 'PTR+1'); a.stx('abs', 'PTR'); a.pla(); a.sta('abs', 'CBANK'); a.tam('imm', 0x20); a.rts()
    a.label('I1')
    a.ldy('imm', 0)
    for v in ('NST', 'NST+1', 'NEND', 'NEND+1'):
        a.jsr('abs', 'GET'); a.sta('abs', v); a.iny()
    if HASTOP or HASBOX:                          # YF bit 7: next cue at the top, bit 6: next cue on a box, bit 0: shown cue at the top
        a.lda('abs', 'YF'); a.and_('imm', 0x3F); a.sta('abs', 'YF'); a.lda('abs', 'NEND+1'); a.and_('imm', 0xC0); a.ora('abs', 'YF'); a.sta('abs', 'YF')
        a.lda('abs', 'NEND+1'); a.and_('imm', 0x3F); a.sta('abs', 'NEND+1')
    a.lda('abs', 'NST'); a.sec(); a.sbc('imm', LEAD); a.pha(); a.lda('abs', 'NST+1'); a.sbc('imm', 0); a.tax(); a.pla()
    a.bcc('rel', 'I2')
    a.jsr('abs', 'GEQ'); a.bcs('rel', 'I2'); a.rts()
    a.label('I2')
    a.ldx('imm', 2 * COLS - 1); a.lda('imm', 0x20)
    a.label('B0'); a.sta('abx', 'BUF'); a.dex(); a.bpl('rel', 'B0')
    a.ldx('imm', 0); a.jsr('abs', 'CPL'); a.ldx('imm', COLS); a.jsr('abs', 'CPL')
    a.tya(); a.sta('abs', 'LEN')
    if SAFEP is not None:                                 # safe-pair list: count, pairs; CAP = count until I3
        a.jsr('abs', 'GET'); a.sta('abs', 'CAP'); a.sec(); a.adc('abs', 'LEN'); a.sta('abs', 'LEN')
    a.lda('abs', 'NEND'); a.ldx('abs', 'NEND+1'); a.jsr('abs', 'GEQ'); a.bcc('rel', 'I3')      # already over: skip it
    a.clc(); a.lda('abs', 'PTR'); a.adc('abs', 'LEN'); a.sta('abs', 'PTR'); a.lda('abs', 'PTR+1'); a.adc('imm', 0); a.sta('abs', 'PTR+1'); a.rts()
    a.label('I3')
    a.stz('abs', 'NQ'); a.stz('abs', 'K')                 # K = unit: bit 3 = line, bits 0-2 = column
    a.label('B1')
    a.lda('abs', 'K'); a.and_('imm', 7); a.asl('acc'); a.asl('acc'); a.sta('abs', 'T1')
    a.lda('abs', 'K'); a.and_('imm', 8); a.beq('rel', 'B5'); a.lda('imm', COLS)
    a.label('B5'); a.clc(); a.adc('abs', 'T1'); a.tax()
    a.ldy('imm', 4); a.lda('imm', 0x20)
    a.label('B2'); a.ora('abx', 'BUF'); a.inx(); a.dey(); a.bne('rel', 'B2')
    a.cmp('imm', 0x20); a.beq('rel', 'B3')
    a.ldx('abs', 'NQ'); a.lda('abs', 'K'); a.sta('abx', 'NCOL'); a.inc('abs', 'NQ')
    a.label('B3'); a.inc('abs', 'K'); a.lda('abs', 'K'); a.and_('imm', 7); a.cmp('imm', NSPR); a.bne('rel', 'B1')
    a.lda('abs', 'K'); a.clc(); a.adc('imm', 8 - NSPR); a.sta('abs', 'K'); a.cmp('imm', 16); a.bne('rel', 'B1')
    # REF keeps every cell the scene has used since START (its shots load into the same places again),
    # so cues go to cells the scene never uses; it is cleared only when that left too little room
    if SAFEP is not None:
        # the cue's safe pairs (from the original disc): everything else counts as the scene's
        a.lda('abs', 'CAP'); a.beq('rel', 'SFX')
        a.ldx('imm', 63); a.lda('imm', 0xFF)
        a.label('SF0'); a.sta('abx', 'REF'); a.dex(); a.bpl('rel', 'SF0')
        a.stz('abs', 'RCLR')
        a.lda('abs', 'LEN'); a.sec(); a.sbc('abs', 'CAP'); a.tay()
        a.label('SF1'); a.jsr('abs', 'GET'); a.pha(); a.and_('imm', 3); a.tax(); a.lda('abx', 'NMSK'); a.sta('abs', 'T1')
        a.pla(); a.lsr('acc'); a.lsr('acc'); a.tax(); a.lda('abx', 'REF'); a.and_('abs', 'T1'); a.sta('abx', 'REF')
        a.iny(); a.dec('abs', 'CAP'); a.bne('rel', 'SF1')
        a.jmp('abs', 'B4X')
        a.label('SFX')
    a.lda('abs', 'RCLR'); a.beq('rel', 'B4X'); a.stz('abs', 'RCLR')
    a.ldx('imm', 63)
    a.label('B4'); a.stz('abx', 'REF'); a.dex(); a.bpl('rel', 'B4')
    if MSK_ADDR: a.jsr('abs', 'MSKAPP')
    a.label('B4X')
    a.lda('abs', 0x2FD9); a.sta('abs', 'T1'); a.lda('abs', 0x2FDA); a.lsr('acc'); a.ror('abs', 'T1')
    a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1')
    a.lda('abs', 'T1'); a.sta('abs', 'SCN'); a.lda('imm', 31); a.sta('abs', 'SCN+1')
    if SAFEP is not None:                                 # first column on screen (SIG), from the scroll
        a.lda('abs', 0x2FD6); a.sta('abs', 'T1'); a.lda('abs', 0x2FD7)
        a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1'); a.lsr('acc'); a.ror('abs', 'T1')
        a.lda('zp', 0x4E); a.and_('imm', 3); a.tax(); a.lda('abx', 'WTAB'); a.dec('acc'); a.and_('abs', 'T1'); a.sta('abs', 'SIG')
    a.lda('imm', 1); a.sta('abs', 'PS'); a.rts()
    # P1: mark the cells the visible BAT rows refer to, 4 rows per frame
    a.label('P1')
    a.lda('imm', 4); a.sta('abs', 'CELL')
    a.label('S1')
    a.lda('zp', 0x4E); a.and_('imm', 4); a.beq('rel', 'S2'); a.lda('imm', 63); a.bra('rel', 'S3')
    a.label('S2'); a.lda('imm', 31)
    a.label('S3'); a.and_('abs', 'SCN'); a.stz('abs', 'AH')
    a.ldx('zp', 0x4E); a.ldy('imm', 5)
    a.pha(); a.txa(); a.and_('imm', 3); a.cmp('imm', 3); a.bne('rel', 'S4'); a.dec('acc')
    a.label('S4'); a.tax(); a.pla()
    a.label('S5'); a.cpx('imm', 0); a.beq('rel', 'S6'); a.iny(); a.dex(); a.bra('rel', 'S5')
    a.label('S6'); a.asl('acc'); a.rol('abs', 'AH'); a.dey(); a.bne('rel', 'S6')
    if SAFEP is not None:
        # only the columns on screen: the cue's safe pairs come from the original disc, and the map's hidden
        # columns can refer to pairs it never shows (a row's end runs on into the next: harmless)
        a.clc(); a.adc('abs', 'SIG'); a.bcc('rel', 'P1A'); a.inc('abs', 'AH')
        a.label('P1A')
    (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 1); a.sta('abs', 0x0002); a.lda('abs', 'AH'); a.sta('abs', 0x0003); a.plp() if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 2)
    if SAFEP is not None: a.ldy('imm', vis_cols())
    else: a.lda('zp', 0x4E); a.and_('imm', 3); a.tax(); a.lda('abx', 'WTAB'); a.tay()
    a.label('S0')
    a.lda('abs', 0x0002); a.sta('abs', 'T1'); a.lda('abs', 0x0003)
    a.and_('imm', 7); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.sta('abs', 'AH')
    a.lda('abs', 'T1'); a.lsr('acc'); a.lsr('acc'); a.pha(); a.lsr('acc'); a.lsr('acc'); a.lsr('acc')
    a.ora('abs', 'AH'); a.tax()
    a.pla(); a.and_('imm', 7); a.phy(); a.tay(); a.lda('aby', 'BIT'); a.ply()
    a.ora('abx', 'REF'); a.sta('abx', 'REF')
    a.dey(); a.bne('rel', 'S0')
    a.inc('abs', 'SCN'); a.dec('abs', 'SCN+1'); a.beq('rel', 'S8')
    a.dec('abs', 'CELL'); a.beq('rel', 'S7'); a.jmp('abs', 'S1')
    a.label('S7'); a.rts()
    a.label('S8'); a.lda('imm', 2); a.sta('abs', 'PS'); a.rts()
    a.label('WTAB'); a.db(bytes([32, 64, 128, 128]))
    a.label('BIT'); a.db(bytes([1, 2, 4, 8, 16, 32, 64, 128]))
    a.label('NMSK'); a.db(bytes([0xFC, 0xF3, 0xCF, 0x3F]))
    # P2: mark the sprite table and the scene's sprites (8 cells from each pattern)
    a.label('P2')
    a.lda('zp', 0x4F); a.sta('abs', 'SB'); a.lda('zp', 0x50); a.sta('abs', 'SB+1')
    a.asl('acc'); a.asl('acc'); a.bcs('rel', 'Q5'); a.jsr('abs', 'M8'); a.bra('rel', 'Q6')   # SAT: cells (SB >> 6)
    a.label('Q5'); a.jsr('abs', 'M8H')
    a.label('Q6')
    (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 1); a.lda('abs', 'SB'); a.sta('abs', 0x0002); a.lda('abs', 'SB+1'); a.sta('abs', 0x0003); a.plp() if SCENE_KEY[:7] in SEIADDR else None
    a.st0('imm', 2)
    a.ldy('imm', 64)
    a.label('Q0')
    a.lda('abs', 0x0002); a.lda('abs', 0x0003); a.lda('abs', 0x0002); a.lda('abs', 0x0003)
    a.lda('abs', 0x0002); a.sta('abs', 'T1'); a.lda('abs', 0x0003); a.sta('abs', 'AH')
    a.lda('abs', 0x0002); a.lda('abs', 0x0003)
    a.lda('abs', 'AH'); a.lsr('acc'); a.lda('abs', 'T1'); a.ror('acc')    # cell = pattern >> 1 (low 8 bits of 9)
    a.and_('imm', 0xF8); a.ldx('abs', 'AH'); a.phy()
    a.pha(); a.txa(); a.and_('imm', 2); a.beq('rel', 'Q3'); a.pla(); a.jsr('abs', 'M8H'); a.bra('rel', 'Q4')
    a.label('Q3'); a.pla(); a.jsr('abs', 'M8')
    a.label('Q4'); a.ply(); a.dey(); a.bne('rel', 'Q0')
    a.lda('zp', 0x4E); a.and_('imm', 3); a.cmp('imm', 3); a.bne('rel', 'BQ1'); a.lda('imm', 2)
    a.label('BQ1'); a.tax(); a.lda('zp', 0x4E); a.and_('imm', 4); a.beq('rel', 'BQ2'); a.inx()
    a.label('BQ2'); a.lda('imm', 8)
    a.label('BQ3'); a.cpx('imm', 0); a.beq('rel', 'BQ4'); a.asl('acc'); a.dex(); a.bra('rel', 'BQ3')
    a.label('BQ4'); a.sta('abs', 'BQ'); a.lda('imm', 0xFE); a.sta('abs', 'AQ'); a.stz('abs', 'K'); a.stz('abs', 'PASS')
    a.lda('imm', 3); a.sta('abs', 'PS'); a.rts()
    # M8: mark the 8 cells A & $F8 .. +7 (cells 0..255); M8H: cells 256..511
    a.label('M8H'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.ora('imm', 0x20); a.bra('rel', 'M80')
    a.label('M8'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.and_('imm', 0x1F)
    a.label('M80'); a.tax(); a.lda('imm', 0xFF); a.sta('abx', 'REF'); a.rts()
    # P3: find free pairs: not referred to and all zero; four checks per frame
    a.label('P3')
    a.lda('abs', 'CLRN'); a.beq('rel', 'P30'); a.rts()
    a.label('P30')
    a.lda('imm', 8); a.sta('abs', 'CELL'); a.lda('imm', 64); a.sta('abs', 'CAP')
    a.label('A0')
    a.dec('abs', 'CAP'); a.bne('rel', 'A00'); a.rts()
    a.label('A00')
    a.lda('abs', 'K'); a.cmp('abs', 'NQ'); a.bne('rel', 'A01'); a.jmp('abs', 'A9')
    a.label('A01')
    a.lda('abs', 'AQ'); a.cmp('abs', 'BQ'); a.bcs('rel', 'A02'); a.jmp('abs', 'A8')   # from the top of video memory down to BQ
    a.label('A02')
    a.lsr('acc'); a.lsr('acc'); a.tax(); a.lda('abx', 'REF'); a.sta('abs', 'T1')      # REF byte = pair >> 2
    a.lda('abs', 'AQ'); a.and_('imm', 3); a.tax(); a.lda('abs', 'T1')
    a.label('A1'); a.cpx('imm', 0); a.beq('rel', 'A10'); a.lsr('acc'); a.lsr('acc'); a.dex(); a.bra('rel', 'A1')
    a.label('A10'); a.and_('imm', 3); a.bne('rel', 'A7')
    a.ldx('abs', 'CQ')
    a.label('A3'); a.dex(); a.bmi('rel', 'A4'); a.lda('abx', 'CADR'); a.cmp('abs', 'AQ'); a.beq('rel', 'A7'); a.bra('rel', 'A3')
    a.label('A4')
    a.lda('abs', 'PASS'); a.bne('rel', 'A40')
    a.lda('abs', 'AQ'); a.sta('abs', 'IDX'); a.lda('imm', 0); a.jsr('abs', 'PADR')
    a.jsr('abs', 'MRA')
    a.ldy('imm', 128)
    a.label('A2'); a.lda('abs', 0x0002); a.ora('abs', 0x0003); a.bne('rel', 'A2N'); a.dey(); a.bne('rel', 'A2')
    a.ldx('abs', 'K'); a.lda('abs', 'AQ'); a.sta('abx', 'NADR'); a.lda('imm', 0xFF); a.sta('abx', 'NSL'); a.inc('abs', 'K')
    a.label('A2N'); a.dec('abs', 'CELL'); a.bra('rel', 'A7')
    a.label('A40'); a.ldx('abs', 'K')
    a.label('A41'); a.dex(); a.bmi('rel', 'A42'); a.lda('abx', 'NADR'); a.cmp('abs', 'AQ'); a.beq('rel', 'A7'); a.bra('rel', 'A41')
    a.label('A42'); a.jsr('abs', 'ALLOC'); a.bcs('rel', 'A43'); a.jmp('abs', 'A8X')
    a.label('A43'); a.ldx('abs', 'K'); a.sta('abx', 'NSL'); a.lda('abs', 'AQ'); a.sta('abx', 'NADR'); a.inc('abs', 'K'); a.dec('abs', 'CELL')
    a.label('A7'); a.dec('abs', 'AQ'); a.lda('abs', 'CELL'); a.beq('rel', 'A70'); a.jmp('abs', 'A0')
    a.label('A70'); a.rts()
    # all pairs looked at: try again borrowing used-but-unreferenced pairs (saved, put back later)
    a.label('A8'); a.lda('abs', 'PASS'); a.bne('rel', 'A8X')
    a.lda('abs', 'SFREE'); a.ora('abs', 'SFREE+1'); a.beq('rel', 'A8X')
    a.lda('imm', 1); a.sta('abs', 'PASS'); a.lda('imm', 0xFE); a.sta('abs', 'AQ'); a.rts()
    a.label('A8X'); a.lda('imm', 1); a.sta('abs', 'RCLR'); a.jsr('abs', 'FREESL'); a.lda('abs', 'CQ'); a.beq('rel', 'A6')
    a.lda('imm', 6); a.sta('abs', 'PS'); a.rts()
    a.label('A6'); a.stz('abs', 'PS'); a.rts()                 # no room at all: start over (never show part of a cue)
    a.label('A9'); a.stz('abs', 'K'); a.stz('abs', 'CELL'); a.lda('imm', 4); a.sta('abs', 'PS'); a.rts()
    # P4: draw one sprite (2 cells) per frame: unit NCOL[K] into pair NADR[K]
    a.label('P4')
    a.ldx('abs', 'K'); a.cpx('abs', 'NQ'); a.bne('rel', 'R00')
    a.lda('imm', 5); a.sta('abs', 'PS'); a.rts()
    a.label('R00')
    a.lda('abx', 'NADR'); a.sta('abs', 'IDX')
    a.lda('abx', 'NSL'); a.cmp('imm', 0xFF); a.bne('rel', 'RSV')
    # a free pair is checked again just before its first cell is drawn: a cut since it was picked can
    # load the new shot's graphics there (drawing over them shows letters in the picture)
    if not LITE:
        a.lda('abs', 'CELL'); a.bne('rel', 'R0'); a.jsr('abs', 'ZCHK'); a.beq('rel', 'R0')
        a.lda('abs', 'IDX'); a.jsr('abs', 'MREF'); a.jmp('abs', 'NDROP')
    else: a.bra('rel', 'R0')
    a.label('RSV'); a.jsr('abs', 'SAVEP')
    a.label('R0')
    a.lda('abs', 'CELL'); a.lsr('acc'); a.lda('imm', 0); a.ror('acc'); a.lsr('acc')   # cell * 64
    a.jsr('abs', 'PADR')
    a.jsr('abs', 'MWA')
    a.ldx('abs', 'K'); a.lda('abx', 'NCOL'); a.and_('imm', 8); a.beq('rel', 'R1'); a.lda('imm', COLS)
    a.label('R1'); a.sta('abs', 'T1')
    a.lda('abx', 'NCOL'); a.and_('imm', 7); a.asl('acc'); a.asl('acc'); a.clc(); a.adc('abs', 'T1'); a.sta('abs', 'T1')
    a.lda('abs', 'CELL'); a.asl('acc'); a.clc(); a.adc('abs', 'T1'); a.tax()
    # a blank half (2 spaces) is noted in NCOL bit 4 (left) / 5 (right): POST then shows a 16-wide sprite,
    # which uses less of the 16-per-line sprite limit (busy shots lose their own sprites less)
    if not LITE:
        a.lda('imm', 0x20); a.ora('abx', 'BUF'); a.ora('abx', 'BUF+1'); a.cmp('imm', 0x20); a.bne('rel', 'RE0')
        a.phx(); a.ldx('abs', 'K'); a.lda('imm', 0x10); a.ldy('abs', 'CELL'); a.beq('rel', 'RE2'); a.asl('acc')
        a.label('RE2'); a.ora('abx', 'NCOL'); a.sta('abx', 'NCOL'); a.plx()
        a.label('RE0')
    a.phx(); a.lda('abx', 'BUF'); a.jsr('abs', 'GPTR'); a.sta('abs', 'GA+1'); a.sty('abs', 'GA+2')
    a.plx(); a.lda('abx', 'BUF+1'); a.jsr('abs', 'GPTR'); a.sta('abs', 'GB+1'); a.sty('abs', 'GB+2')
    a.ldy('imm', 1)
    a.label('G0')
    a.label('GA'); a.lda('aby', 0); a.sta('aby', 'GL+1')
    a.label('GB'); a.lda('aby', 0); a.sta('aby', 'GR+1')
    a.iny(); a.cpy('imm', 15); a.bne('rel', 'G0')
    a.ldx('imm', 1)
    a.label('D0')
    a.lda('abx', 'GR'); a.asl('acc'); a.lda('abx', 'GL'); a.rol('acc'); a.ora('abx', 'GL'); a.sta('abs', 'T1')
    a.lda('abx', 'GL'); a.lsr('acc'); a.ora('abs', 'T1'); a.sta('abx', 'HL')
    a.lda('abx', 'GL'); a.lsr('acc'); a.lda('abx', 'GR'); a.ror('acc'); a.ora('abx', 'GR'); a.sta('abs', 'T1')
    a.lda('abx', 'GR'); a.asl('acc'); a.ora('abs', 'T1'); a.sta('abx', 'HR')
    a.inx(); a.cpx('imm', 17); a.bne('rel', 'D0')
    a.ldx('imm', 1)
    if HASBOX:
        a.bit('abs', 'YF'); a.bvc('rel', 'O0')
        a.label('OB'); a.lda('abx', 'GR'); a.eor('imm', 0xFF); a.sta('abs', 0x0002); a.lda('abx', 'GL'); a.eor('imm', 0xFF); a.sta('abs', 0x0003)
        a.inx(); a.cpx('imm', 17); a.bne('rel', 'OB'); a.bra('rel', 'OBX')
    a.label('O0')
    a.lda('abx', 'HR-1'); a.ora('abx', 'HR'); a.ora('abx', 'HR+1'); a.eor('abx', 'GR'); a.sta('abs', 0x0002)
    a.lda('abx', 'HL-1'); a.ora('abx', 'HL'); a.ora('abx', 'HL+1'); a.eor('abx', 'GL'); a.sta('abs', 0x0003)
    a.inx(); a.cpx('imm', 17); a.bne('rel', 'O0')
    a.label('OBX')
    a.ldx('imm', 1)
    a.label('O1')
    a.lda('abx', 'GR'); a.sta('abs', 0x0002); a.lda('abx', 'GL'); a.sta('abs', 0x0003)
    a.inx(); a.cpx('imm', 17); a.bne('rel', 'O1')
    a.ldx('imm', 32)
    a.label('O2'); a.st1('imm', 0); a.st2('imm', 0); a.dex(); a.bne('rel', 'O2')
    a.inc('abs', 'CELL'); a.lda('abs', 'CELL'); a.cmp('imm', 2); a.beq('rel', 'R7'); a.jmp('abs', 'R0')
    a.label('R7'); a.stz('abs', 'CELL'); a.inc('abs', 'K'); a.rts()
    # GEQ: carry set if CLK >= X:A
    a.label('GEQ')
    a.sta('abs', 'T1'); a.cpx('abs', 'CLK+1'); a.bcc('rel', 'C1'); a.bne('rel', 'C2')
    a.lda('abs', 'CLK'); a.cmp('abs', 'T1'); a.rts()
    a.label('C1'); a.sec(); a.rts()
    a.label('C2'); a.clc(); a.rts()
    a.label('GET'); a.label('LD'); a.lda('aby', 0x0000); a.rts()
    a.label('CPL')
    a.jsr('abs', 'GET'); a.sta('abs', 'T1'); a.iny()
    a.lda('imm', COLS); a.sec(); a.sbc('abs', 'T1'); a.lsr('acc'); a.sta('abs', 'AH')
    a.txa(); a.clc(); a.adc('abs', 'AH'); a.tax()
    a.label('L0'); a.lda('abs', 'T1'); a.beq('rel', 'L1')
    a.jsr('abs', 'GET'); a.sta('abx', 'BUF'); a.inx(); a.iny(); a.dec('abs', 'T1'); a.bra('rel', 'L0')
    a.label('L1'); a.rts()
    a.label('GPTR')                                     # A = letter -> A/Y = FONT-1 + (A-32)*14
    a.sec(); a.sbc('imm', 0x20); a.cmp('imm', yfont.LAST - 0x20 + 1); a.bcc('rel', 'H1'); a.cla()
    a.label('H1')
    a.asl('acc'); a.sta('abs', 'T1'); a.stz('abs', 'AH')                    # idx*2 (< 256)
    a.asl('acc'); a.rol('abs', 'AH'); a.asl('acc'); a.rol('abs', 'AH'); a.asl('acc'); a.rol('abs', 'AH')   # idx*16
    a.sec(); a.sbc('abs', 'T1'); a.bcs('rel', 'H2'); a.dec('abs', 'AH')     # idx*14
    a.label('H2'); a.clc(); a.adc('imm', font_m1 & 0xFF); a.pha(); a.lda('abs', 'AH'); a.adc('imm', font_m1 >> 8); a.tay(); a.pla(); a.rts()
    # ---- POST (after the scene's frame code) ----
    a.label('POST')
    if SCENE_KEY[:7] in POSTREG:
        # the intro's frame code overruns: the next vblank IRQ can come in while POST runs (interrupts on), and its
        # skip path leaves through $40F8 LDA $4A / STA $0000, re-selecting the game's VDC register. Landing inside one
        # of our address sets (ST0 #0/#1 + two bytes) it turned our address bytes into VRAM writes at the game's
        # write address (the mushroom-cloud sky tile $100, user on v1.0). That path changes no VDC register itself
        # (palette fades, sound), so for POST its STA $0000 becomes STA $2100 (stack page bottom, unused): our register
        # stays selected. One byte each way; nothing added to the address sets (the intro has no spare cycles:
        # interrupts off / any per-set cost made its pictures lag, test_KF/KL/KN/KO; a hook 0.8 s, test_KP)
        # BUT shots with the raster interrupt on (the mushroom cloud's shimmer: one IRQ a line, VDC CR shadow $4B bit 2)
        # leave through the same exit after selecting BXR ($07) and writing only its low byte: with the re-select
        # skipped our next high byte became BXR's (the picture slid 768 px, test_KR/KW from boot); with it, the
        # re-select hit our address sets (v1.0's dotted sky). On those shots POST runs with interrupts off (as track 9).
        a.lda('zp', 0x4B); a.and_('imm', 0x04); a.beq('rel', 'POSTV')
        a.php(); a.sei(); a.jsr('abs', 'POSTR'); a.plp(); a.rts()
        a.label('POSTV')
        a.lda('imm', 0x21); a.sta('abs', 0x40FC); a.jsr('abs', 'POSTR'); a.stz('abs', 0x40FC); a.rts()
        a.label('POSTR')
    if SCENE_KEY[:7] in SHADOW:
        a.lda('zp', 0x4A); a.pha(); a.jsr('abs', 'POSTW'); a.pla(); a.sta('zp', 0x4A); a.rts()
        a.label('POSTW')
    if SCENE_KEY[:7] in RCR_SAFE:
        # the scene runs a raster interrupt on every line of the picture that writes VDC registers 6-8 through
        # the shared data latch $0002/$0003: one landing between our low and high byte corrupts our VRAM address
        # or data (the read-back check then threw prepared lines away, test_HJ/HK). FRAME runs in the vblank
        # interrupt already; POST runs with interrupts off. POST must stay short (no full checks, see CHECK),
        # or the raster split comes late and the picture rolls (test_HM).
        a.php(); a.sei(); a.jsr('abs', 'POSTB'); a.plp(); a.rts()
        a.label('POSTB')
    for i, bt in enumerate(POST_ORIG):
        a.lda('imm', bt); a.sta('abs', POST_SITE + i)
    # the scene's frame code has just run (it may have loaded a shot into our cells): check before showing
    # check one piece of the prepared next line a frame (the shot can draw over it while it waits)
    a.lda('abs', 'PS'); a.cmp('imm', 5); a.bne('rel', 'PZ1')
    if SCENE_KEY[:7] in RCR_SAFE: a.bra('rel', 'PZ1')   # (RCR_SAFE: no shot loads while lines show; the check made POST too long)
    if SCENE_KEY[:7] in SLOW:                      # (SLOW: every 4th frame)
        a.lda('abs', 'CLK'); a.and_('imm', 3); a.cmp('imm', 3); a.bne('rel', 'PZ1')
    a.inc('abs', 'ROT'); a.lda('abs', 'ROT'); a.cmp('abs', 'NQ'); a.bcc('rel', 'PN1'); a.stz('abs', 'ROT')
    a.label('PN1'); a.ldx('abs', 'ROT'); a.lda('abx', 'NADR'); a.sta('abs', 'IDX'); a.jsr('abs', 'PCHK'); a.beq('rel', 'PZ1')
    a.lda('abs', 'IDX'); a.jsr('abs', 'MREF'); a.stz('abs', 'PS')
    a.label('PZ1'); a.lda('abs', 'CQ'); a.beq('rel', 'PZ0'); a.jsr('abs', 'CHECK')
    a.label('PZ0')
    a.lda('zp', 0x4F); a.sta('abs', 'SB'); a.lda('zp', 0x50); a.sta('abs', 'SB+1')
    a.lda('abs', 'CQ'); a.bne('rel', 'ZS0')
    if not LITE and SCENE_KEY[:7] not in RCR_SAFE:   # (RCR_SAFE: the 64-entry look is too long for a POST with interrupts off)
        # no line showing but the next one drawn: the scene's sprites stay where they are, but one whose
        # cells hold a pair of the prepared line (a radar blip flashing on) is hidden or the line drawn again
        a.lda('abs', 'PS'); a.cmp('imm', 4); a.bcs('rel', 'ZN0'); a.rts()
        a.label('ZN0'); a.ldx('imm', 63)
        a.label('ZN1'); a.phx(); a.txa(); a.jsr('abs', 'RD0')
        a.lda('abs', 'W0'); a.ora('abs', 'W0+1'); a.ora('abs', 'W0+4'); a.ora('abs', 'W0+5'); a.clc(); a.beq('rel', 'ZN4')
        a.jsr('abs', 'SCHK')
        a.label('ZN4'); a.plx(); a.bcc('rel', 'ZN2')
        a.ldy('imm', 7); a.lda('imm', 0)
        a.label('ZN3'); a.sta('aby', 'W0'); a.dey(); a.bpl('rel', 'ZN3'); a.jsr('abs', 'WRX')
        a.label('ZN2'); a.dex(); a.bpl('rel', 'ZN1')
    a.rts()
    # the game clears the sprite table every frame ($52CF) and the scene writes its sprites from entry 0:
    # move them all up by CQ, keeping their order (their overlaps), so ours can take entries 0..CQ-1
    a.label('ZS0'); a.ldx('imm', 63)
    a.label('ZS1'); a.txa(); a.jsr('abs', 'SETA'); a.jsr('abs', 'MRA'); a.lda('abs', 0x0002); a.ora('abs', 0x0003); a.bne('rel', 'ZS3'); a.dex(); a.bpl('rel', 'ZS1'); a.bra('rel', 'ZS5')
    # a shot that keeps the sprite layer off (FRAME turns it on for us) must not show its own sprites: blank them
    a.lda('zp', 0xF3); a.and_('imm', 0x40); a.bne('rel', 'ZS3')
    (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 0); a.lda('abs', 'SB'); a.sta('abs', 0x0002); a.lda('abs', 'SB+1'); a.sta('abs', 0x0003); a.plp() if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 2)
    a.inx(); a.txa(); a.asl('acc'); a.asl('acc'); a.tax()          # (last + 1) * 4 words; 0 = 256
    a.label('ZS7'); a.st1('imm', 0); a.st2('imm', 0); a.dex(); a.bne('rel', 'ZS7'); a.bra('rel', 'ZS5')
    a.label('ZS3'); a.phx(); a.txa(); a.jsr('abs', 'RD0')
    if not LITE and SCENE_KEY[:7] not in SLOW:     # (SLOW: no SCHK, too slow for 30-odd sprites a frame; no borrowing there)
        a.jsr('abs', 'SCHK'); a.bcc('rel', 'ZSK')
        a.ldy('imm', 7); a.lda('imm', 0)
        a.label('ZSZ'); a.sta('aby', 'W0'); a.dey(); a.bpl('rel', 'ZSZ')
        a.label('ZSK')
    a.plx()
    a.txa(); a.clc(); a.adc('abs', 'CQ'); a.cmp('imm', 64); a.bcs('rel', 'ZS4'); a.phx(); a.jsr('abs', 'WR0'); a.plx()
    a.label('ZS4'); a.dex(); a.bpl('rel', 'ZS3')
    a.label('ZS5'); a.ldx('imm', 0)
    a.label('Z2')
    a.label('Z3')
    a.lda('abx', 'CADR'); a.cmp('imm', 0xFF); a.bne('rel', 'Z3A'); a.jmp('abs', 'Z4')
    a.label('Z3A')
    a.sta('abs', 'T1'); a.asl('acc'); a.asl('acc'); a.sta('abs', W(4))   # pattern = pair*4
    a.lda('abs', 'T1'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.sta('abs', W(5))
    a.lda('abx', 'CCOL'); a.and_('imm', 8); a.asl('acc'); a.clc(); a.adc('imm', (64 + y_screen) & 0xFF)   # y = base + 16*line
    a.sta('abs', W(0)); a.lda('imm', (64 + y_screen) >> 8); a.adc('imm', 0); a.sta('abs', W(1))
    if HASTOP:                                    # top-of-screen cue
        a.lda('abs', 'YF'); a.and_('imm', 1); a.beq('rel', 'ZY9')
        a.lda('abx', 'CCOL'); a.and_('imm', 8); a.beq('rel', 'ZYS')             # row 0 of a top cue: at the top
        a.lda('abs', 'YF'); a.and_('imm', 2); a.beq('rel', 'ZY9')               # '^' without a box: row 1 stays at the bottom (plain SPLIT)
        a.lda('abs', W(0)); a.sec(); a.sbc('imm', 12); a.sta('abs', W(0)); a.lda('abs', W(1)); a.sbc('imm', 0); a.sta('abs', W(1)); a.bra('rel', 'ZY9')   # SPLIT row 1: 12 px up (box on y 195-210, the picture's caption) (over the picture's caption)
        a.label('ZYS')
        a.lda('abs', W(0)); a.sec(); a.sbc('imm', (y_screen - Y_TOP) & 0xFF); a.sta('abs', W(0)); a.lda('abs', W(1)); a.sbc('imm', (y_screen - Y_TOP) >> 8); a.sta('abs', W(1))
        a.label('ZY9')
    a.lda('abx', 'CCOL'); a.and_('imm', 7); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.asl('acc')
    a.clc(); a.adc('imm', 32 + (16 if GAMEBSS else 0)); a.sta('abs', W(2)); a.lda('imm', 0); a.adc('imm', 0); a.sta('abs', W(3))   # (gameplay: 256-px wide screen, cutscenes 224: 16 px more to centre)
    a.lda('imm', 0x8F); a.sta('abs', W(6)); a.lda('imm', 0x01); a.sta('abs', W(7))
    if not LITE:
        a.lda('abx', 'CCOL'); a.and_('imm', 0x30); a.beq('rel', 'ZH9'); a.stz('abs', W(7)); a.and_('imm', 0x10); a.beq('rel', 'ZH9')
        a.lda('abs', W(2)); a.ora('imm', 16); a.sta('abs', W(2)); a.inc('abs', W(4)); a.inc('abs', W(4))   # x = 32+32k: never carries
        a.label('ZH9')
    a.jsr('abs', 'WRX'); a.jmp('abs', 'Z7')
    a.label('Z4')
    a.ldy('imm', 7); a.lda('imm', 0)
    a.label('Z40'); a.sta('aby', 'W0'); a.dey(); a.bpl('rel', 'Z40'); a.jsr('abs', 'WRX')
    a.label('Z7'); a.inx(); a.cpx('abs', 'CQ'); a.beq('rel', 'Z9'); a.jmp('abs', 'Z2')
    a.label('Z9'); a.rts()
    if not LITE:
        # SCHK: a scene sprite (entry just read into W0..) whose 8-cell pattern block holds one of our pairs:
        # a sprite that comes and goes (a talking mouth) can show blank cells we drew in. Never use the block
        # again and take our line (or the one being drawn) down; it is drawn again elsewhere.
        a.label('SCHK')
        a.lda('abs', W(4)); a.lsr('acc'); a.lsr('acc'); a.sta('abs', 'T1')
        a.lda('abs', W(5)); a.and_('imm', 3); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.asl('acc'); a.asl('acc')
        a.ora('abs', 'T1'); a.sta('abs', 'T1')
        # the sprite's own pairs: first pattern (low bits ignored for tall sprites) .. +height-1
        a.lda('abs', W(7)); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.lsr('acc'); a.and_('imm', 3); a.tay()
        a.lda('aby', 'SZM'); a.and_('abs', 'T1'); a.sta('abs', 'T1'); a.lda('aby', 'SZC'); a.sta('abs', 'AH')
        a.ldx('abs', 'CQ')
        a.label('SC0'); a.dex(); a.bmi('rel', 'SC2'); a.lda('abx', 'CADR'); a.cmp('imm', 0xFF); a.beq('rel', 'SC0')
        a.sec(); a.sbc('abs', 'T1'); a.cmp('abs', 'AH'); a.bcs('rel', 'SC0')
        # showing: the sprite's cells there were blank in the game (we only draw in all-zero pairs): hide it
        a.label('SCH'); a.lda('abs', 'T1'); a.jsr('abs', 'MREF'); a.sec(); a.rts()
        a.label('SC2'); a.lda('abs', 'PS'); a.cmp('imm', 4); a.bcc('rel', 'SC9'); a.ldx('abs', 'K')
        a.label('SC3'); a.dex(); a.bmi('rel', 'SC9'); a.lda('abx', 'NADR'); a.sec(); a.sbc('abs', 'T1'); a.cmp('abs', 'AH'); a.bcs('rel', 'SC3')
        # prepared line drawn in a pair that was blank: the sprite showed nothing there in the game, hide it
        # (a radar blip flashing on would show our letters); a borrowed pair: start the line over elsewhere
        a.lda('abx', 'NSL'); a.cmp('imm', 0xFF); a.bne('rel', 'SC4')
        a.lda('abs', 'T1'); a.jsr('abs', 'MREF'); a.sec(); a.rts()
        a.label('SC4')
        a.lda('abs', 'T1'); a.jsr('abs', 'MREF'); a.jsr('abs', 'NDROP')   # being drawn: start it over elsewhere
        a.label('SC9'); a.clc(); a.rts()
        a.label('SZM'); a.db(bytes([0xFF, 0xFE, 0xFC, 0xFC]))
        a.label('SZC'); a.db(bytes([1, 2, 4, 4]))
    a.label('RD0'); a.jsr('abs', 'SETA'); a.jsr('abs', 'MRA'); a.ldy('imm', 0)
    a.label('RD1'); a.lda('abs', 0x0002); a.sta('aby', 'W0'); a.iny(); a.lda('abs', 0x0003); a.sta('aby', 'W0'); a.iny(); a.cpy('imm', 8); a.bne('rel', 'RD1')
    a.rts()
    a.label('WRX'); a.txa(); a.bra('rel', 'WR0')
    a.label('WR0'); a.jsr('abs', 'SETA'); a.jsr('abs', 'MWA'); a.ldy('imm', 0)
    a.label('WR1'); a.lda('aby', 'W0'); a.sta('abs', 0x0002); a.iny(); a.lda('aby', 'W0'); a.sta('abs', 0x0003); a.iny(); a.cpy('imm', 8); a.bne('rel', 'WR1')
    a.rts()
    a.label('MWA'); (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 0); a.bra('rel', 'MX')
    a.label('MRA'); (a.php(), a.sei()) if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 1)
    a.label('MX'); a.lda('abs', 'T1'); a.sta('abs', 0x0002); a.lda('abs', 'AH'); a.sta('abs', 0x0003); a.plp() if SCENE_KEY[:7] in SEIADDR else None; a.st0('imm', 2); a.rts()
    a.label('SETA')
    a.stz('abs', 'AH'); a.asl('acc'); a.rol('abs', 'AH'); a.asl('acc'); a.rol('abs', 'AH')
    a.clc(); a.adc('abs', 'SB'); a.sta('abs', 'T1'); a.lda('abs', 'AH'); a.adc('abs', 'SB+1'); a.sta('abs', 'AH'); a.rts()
    return a

def cue_entries(cues):
    out = []; prev = (0, 0)
    for fr, fs, fe, lines in timeline(cues):
        b = fs.to_bytes(2, 'little') + (fe | (0x8000 if fs in TOPS else 0) | (0x4000 if fs in BOXES else 0)).to_bytes(2, 'little')
        for l in lines: b += bytes([len(l)]) + l.encode('ascii')
        if SAFEP is not None:
            # room needed: this cue, the one still showing while it is prepared, a few pairs to spare
            units = sum(1 for l in lines for k in range(0, COLS, 4) if (' ' * ((COLS - len(l)) // 2) + l).ljust(COLS)[k:k + 4].strip())
            sp = safe_pairs(fr, fe, units + (prev[1] if prev[0] > fr else 0) + 4); b += bytes([len(sp)]) + bytes(sp)
            if os.environ.get('SAFEDBG'): print('SAFE', SCENE_KEY, fr, fe, units, len(sp))
            prev = (fe, units)
        out.append(b)
    return out

SAFEP = None                                # this scene's survey of the original disc (work/safepairs), or None
SAFE_MAX = 32
def safe_pairs(fr, fe, need=0):
    """Pairs the original game neither shows nor refers to from a little before the cue's prepare frame
    to a little after its end, so the cue can be drawn there without anything of the scene's in the way.
    Best are pairs the game also loads nothing into then; if those are too few for the cue (need), pairs
    a load writes over are added too (a load comes with a blank screen or a cut, and a line it wipes is
    drawn again at once). Blank pairs come first (no borrowing)."""
    t = SAFEP['t']; a = (fr - 30) / FPS; b = (fe + 12) / FPS
    lo = max([k for k in range(len(t)) if t[k] <= a] or [0])
    hi = min([k for k in range(len(t)) if t[k] >= b] or [len(t) - 1])
    ref = set()
    for k in range(lo, hi + 1): ref |= set(SAFEP['ref'][k])
    ld = set()
    for k in range(lo + 1, hi + 1): ld |= load_span(k)
    z = set(SAFEP['zero'][lo])
    key = lambda p: (p not in z, -p)
    rs = set(p for lo, hi in RESERVE.get(SCENE_KEY[:7], ()) for p in range(lo >> 7, (hi >> 7) + 1))
    ok = sorted([p for p in range(32, 255) if p not in ref and p not in rs], key=key)
    strict = [p for p in ok if p not in ld]
    pick = strict if len(strict) >= need else strict + [p for p in ok if p in ld]
    return sorted(pick[:SAFE_MAX], reverse=True)
def load_span(k):
    """Pairs changed between states k-1 and k, with the blank gaps (up to 32 pairs) between changed
    ones: a load writing a block writes zeros over its blank pairs too, which no comparison shows."""
    c = sorted(SAFEP['chg'][k]); out = set(c)
    z = set(SAFEP['zero'][k]) & set(SAFEP['zero'][k - 1])
    for a, b in zip(c, c[1:]):
        if 1 < b - a <= 33 and all(p in z for p in range(a + 1, b)): out |= set(range(a + 1, b))
    return out
def vis_cols():
    """BAT entries per row the screen shows (one more for the fine scroll): from the survey, else 33."""
    return (SAFEP['w'] + 7) // 8 + 1 if SAFEP is not None and 'w' in SAFEP else 33
def load_safep(key):
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'safepairs', key[:7] + '.json')
    return json.load(open(f)) if os.path.exists(f) and not SURVEY and not os.environ.get('SUBNOSAFE') else None

STUB_LEN = 84
SURVEY = bool(os.environ.get('SUBSURVEY'))
MSK_ADDR = 0; MSK_BANK = 0x68                # cue-space address of this scene's blank-cell list (0: none)
LITE = False                                # set for a scene with too little room: no half-width sprites
JT = 9                                      # engine jump table: FRAME, POST, START

SCENE_KEY = ''
GAMEBSS = 0                                 # gameplay clips (GAME_CLIPS): variables at $3C00-$3DFF instead of BSS
# scenes whose game sprites flash on in pairs that look unused (scene 06: Yuki's radar blips), so
# borrowing them shows our letters for a frame before we can give them back
NOBORROW = {'scene06', 'scene13', 'scene15', 'scene16', 'scene18', 'scene30'}
NOMASK = False
# video memory a scene's sprites use only later (a character walking in): never draw a line there, or the
# check that hides a sprite holding our letters hides the character. (first word, last word) ranges
RESERVE = {'scene06': [(0x7000, 0x7BFF)],   # Yuki's radar ring sprites (bigger rings drawn from here): a 2-row line borrowed it and cut the ring (user)
           'scene10': [(0x7000, 0x7DFF)],
           'scene38': [(0x1000, 0x107F)],   # lava shot (~75-84 s): BG tile $100 (the plain dark sky) sits in pair $1000; borrowed, the sky filled with orange dots (user)
           'scene22': [(0x1B00, 0x1C7F), (0x2480, 0x25FF)],   # the picture's caption tiles ($1B4-$1C3, $24B-$255) load at ~24.5 s: the box borrowed them and dropped for a frame (user)
           'scene14': [(0x6000, 0x6FFF)],   # the shot after the black at ~88 s loads there (JP states compared)
           'scene15': [(0x5200, 0x5FFF)],   # the black at ~42.4 s loads (zeros) there: Yuki's prepared line lost a word
           'scene17': [(0x2400, 0x2BFF), (0x5000, 0x7FFF)]}   # $2400-$2BFF: the sinking ship's hull sprites (splash ~10 s); $5000-: the beam's two frame banks   # the Reflex Gun beam flips between two frame banks here   # the shot after the black at ~88 s loads there (JP states compared)
def blank_list(key):
    """work/blankmask/sceneNN.txt (64 REF bytes logged by the survey build) -> (index, bits) pairs + $FF."""
    if SURVEY or not key: return b''
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'blankmask', key[:7] + '.txt')
    if not os.path.exists(f): return b''
    m = bytearray(bytes.fromhex(open(f).read().strip())); out = bytearray()
    for lo, hi in RESERVE.get(key[:7], ()):           # hand-reserved video memory (the scene's own sprites)
        for i in range(lo >> 9, (hi >> 9) + 1): m[i] = 0xFF
    for i, v in enumerate(m):
        if v: out += bytes([i, v])
    return bytes(out + b'\xff') if out else b''

def bank_spaces(o, prog, count):
    """FF tails of every fully loaded 8 KB bank of a scene: [bank, start offset, end offset]."""
    out = []
    for k in range(count // 4):
        b = o[(prog + 4 * k) * 2048:(prog + 4 * k + 4) * 2048]
        top = 0x2000 - 6 if k == 0 else 0x2000
        t = top
        while t > 0 and b[t - 1] == 0xFF: t -= 1
        if top - t - 16 > 32: out.append([0x68 + k, t + 16, top])
    return out

def pack_cues(ents, spaces):
    """Spread cue entries over [bank, start, end) spaces (addresses in the $A000 window), chaining
    with 5-byte $FE entries (address, bank). -> [(bank, addr, bytes)] or None."""
    if not spaces: return None
    segs = []; k = 0; cur = bytearray(); bank, start, end = spaces[0]
    for e in ents:
        while start + len(cur) + len(e) + 6 > end:
            segs.append([bank, start, cur]); k += 1
            if k >= len(spaces): return None
            bank, start, end = spaces[k]; cur = bytearray()
        cur += e
    segs.append([bank, start, cur])
    for n in range(len(segs)):
        if n + 1 < len(segs):
            nb, na, _ = segs[n + 1]; segs[n][2] += bytes([0xFE, 0xFE]) + na.to_bytes(2, 'little') + bytes([nb])
        else: segs[n][2] += b'\xff\xff'
    return [(b, a, bytes(c)) for b, a, c in segs]

HASTOP = False                              # this scene has cues shown at the top ('^'): engine carries that code
HASBOX = False                              # ... cues on a black box ('#')
def build_scene(d, o, prog, count, call_addr, cues, font_m1, y_screen=Y_SCREEN, clip=(0, 0), wfirst=False):
    global HASTOP, HASBOX; HASTOP = any('^' in clean(c['en'])[:2] for c in cues); HASBOX = any('#' in clean(c['en'])[:2] for c in cues)
    """Stubs in the program's own bank ($68, always mapped at $6000); the engine in the largest free
    tail of any loaded bank, mapped at $C000 while it runs; cues in the other tails, mapped at $A000."""
    sp = bank_spaces(o, prog, count)
    if GAMEBSS: sp = [x for x in sp if x[0] < 0x7F]   # gameplay: CD-RAM banks ($80-) are reused during the mission
    SL = STUB_LEN + (18 if SCENE_KEY[:7] in SLOW_DMA else 0) + (6 if GAMEBSS else 0)          # (the one-shot SAT DMA in SPOST)
    if not sp or sp[0][0] != 0x68 or sp[0][2] - sp[0][1] < SL: return None, 'no stub room'
    stub_at = 0x6000 + sp[0][1]; sp[0][1] += SL
    global MSK_ADDR; MSK_ADDR = 0; mlist = blank_list(SCENE_KEY) if not (NOMASK or os.environ.get('SUBNOMASK')) else b''
    global MSK_BANK
    if mlist: MSK_ADDR = 0xA000; MSK_BANK = 0x68          # placeholder while sizing; placed with the cues below
    elen = len(engine(0xC000, 0xA000, font_m1, y_screen).assemble())
    sp = [x for x in sp if x[2] - x[1] >= 64]
    ei = max(range(len(sp)), key=lambda k: sp[k][2] - sp[k][1])
    split = None
    if sp[ei][2] - sp[ei][1] < elen + JT:
        # split the engine into consecutive pieces at these labels (code order) and place them in: bank $69
        # (always at $8000; the first piece and the jump table), bank $68 (always at $6000), one more bank
        # (mapped at $C000 while the engine runs) and work RAM WBASE-$3FFF (copied there at START from up
        # to three free spaces). A space may hold several pieces, one after another.
        for labs in (('RELEASE', 'CLEAR1', 'WATCH', 'SFREEB', 'CHECK', 'PCHK', 'P0', 'P1', 'P2', 'P3', 'P4', 'GEQ', 'POST'),
                     ('START',) + ('RELEASE', 'CLEAR1', 'WATCH', 'SFREEB', 'CHECK', 'PCHK', 'P0', 'P1', 'P2', 'P3', 'P4', 'GEQ', 'POST'),
                     ('START', 'F5') + ('RELEASE', 'CLEAR1', 'WATCH', 'SFREEB', 'CHECK', 'PCHK', 'P0', 'P1', 'P2', 'P3', 'P4', 'GEQ', 'POST'),
                     ('START', 'F5') + ('RELEASE', 'CLEAR1', 'WATCH', 'SFREEB', 'CHECK', 'PCHK', 'P0', 'P1', 'P2', 'P3', 'P4', 'GEQ', 'POST', 'RD0')):   # 2nd try: bank $69 holds only the jump table
            s69 = next((x for x in sp if x[0] == 0x69), None)
            if not s69: return None, 'no engine room'
            near = next((x for x in sp if x[0] == 0x68), None)
            fars = sorted([x for x in sp if x[0] not in (0x68, 0x69)], key=lambda x: -(x[2] - x[1]))
            chosen = None
            for fi in range(min(3, len(fars))):
                far = fars[fi]
                stores = sorted([x for x in sp if x is not s69 and x is not near and x is not far], key=lambda x: x[1] - x[2])[:3]
                cap = {'69': s69[2] - s69[1] - JT, '68': (near[2] - near[1]) if near else 0, 'far': far[2] - far[1],
                       'W': min(0x4000 - WBASE, sum(x[2] - x[1] for x in stores))}
                win = {'69': 0x8000 + s69[1] + JT, '68': 0x6000 + (near[1] if near else 0), 'far': 0xC000 + far[1], 'W': WBASE}
                t0 = engine(0x8000, 0xA000, font_m1, y_screen, split=[(l, 0xC000 + k * 0x200) for k, l in enumerate(labs)],
                            wcode=True, borrow=False); t0.assemble()
                blk = [len(c) for _, c in t0.segs]                         # block 0 = code before RELEASE
                if os.environ.get('SUBDBG'): print('DBG', labs[:2], cap, blk, sum(blk), file=sys.stderr)
                sols = []
                def dfs(k, used, groups):
                    if len(sols) > 400: return
                    if k == len(blk): sols.append(list(groups)); return
                    sp_, start = groups[-1]
                    if used[sp_] + blk[k] <= cap[sp_]:                        # continue the current piece
                        used[sp_] += blk[k]; dfs(k + 1, used, groups); used[sp_] -= blk[k]
                    if len(groups) < 8:
                        for nsp in ('69', '68', 'far', 'W'):
                            if nsp != sp_ and used[nsp] + blk[k] <= cap[nsp]:
                                used[nsp] += blk[k]; groups.append((nsp, k)); dfs(k + 1, used, groups); groups.pop(); used[nsp] -= blk[k]
                dfs(1, {'69': blk[0], '68': 0, 'far': 0, 'W': 0}, [('69', 0)])
                sols.sort(key=len)
                for g in sols:
                    for wc in ((True, False) if wfirst else (False, True)):
                        hasw = any(sp_ == 'W' for sp_, _ in g)
                        if wc != hasw: continue
                        off = {'69': 0, '68': 0, 'far': 0, 'W': 0}; sl = []
                        ends = [st for _, st in g[1:]] + [len(blk)]
                        for (sp_, st), en in zip(g, ends):
                            if st > 0: sl.append((labs[st - 1], win[sp_] + off[sp_]))
                            off[sp_] += sum(blk[st:en])
                        try:
                            t1 = engine(win['69'], 0xA000, font_m1, y_screen, split=sl, wcode=hasw, borrow=not hasw); t1.assemble()
                        except AssertionError:
                            continue
                        sizes = [len(c) for _, c in t1.segs]; used = {'69': 0, '68': 0, 'far': 0, 'W': 0}
                        for (sp_, _), n in zip(g, sizes): used[sp_] += n
                        if all(used[k] <= cap[k] for k in used):
                            chosen = (g, sl, sizes, far, stores, used, hasw); break
                    if chosen: break
                if chosen: break
            if chosen: break
        if not chosen: return None, 'no engine room'
        g, split, sizes, far, stores, used, hasw = chosen
        eb, eoff = 0x69, s69[1]
        s69[1] += JT + used['69']
        if near: near[1] += used['68']
        far[1] += used['far']; far_bank = far[0]
        wseg = None
        if hasw:
            wseg = []; c0 = 0; n = used['W']
            for y in stores:
                k = min(y[2] - y[1], n - c0)
                if k <= 0: break
                wseg.append((y[0], y[1], c0, k)); y[1] += k; c0 += k
            assert c0 == n
        ewin = 0x8000
    else:
        wseg = None
        eb, eoff = sp[ei][0], sp[ei][1]; sp[ei][1] += elen + JT
        ewin = 0xC000
    spaces = sorted([[b, 0xA000 + s0, 0xA000 + s1] for b, s0, s1 in sp if s1 - s0 >= 48], key=lambda x: -(x[2] - x[1]))
    if mlist:                                          # the blank-cell list: at the end of the roomiest cue space
        if not spaces or spaces[0][2] - spaces[0][1] < len(mlist) + 48: return None, 'no mask room'
        spaces[0][2] -= len(mlist); MSK_BANK = spaces[0][0]; MSK_ADDR = spaces[0][2]
    segs = pack_cues(cue_entries(cues), spaces)
    if segs is None:                                   # try other orders of the spaces (fixed seed)
        import random; rnd = random.Random(1); order = list(spaces)
        for _ in range(400):
            rnd.shuffle(order); segs = pack_cues(cue_entries(cues), order)
            if segs is not None: break
    if segs is None:
        if os.environ.get('SUBDBG'): print('CUEDBG', sum(len(e) for e in cue_entries(cues)), [(b, e - a) for b, a, e in spaces], file=sys.stderr)
        return None, 'no cue room'
    if os.environ.get('SUBSEG'): print('SEGS', SCENE_KEY, [(hex(b), hex(a), len(c)) for b, a, c in segs], 'spaces', [(hex(b), hex(x), hex(y)) for b, x, y in spaces], 'mask', hex(MSK_BANK), hex(MSK_ADDR), file=sys.stderr)
    # save slots (256-byte pages) for borrowed video memory: every page left free after the cues, then
    # spare work RAM ($3D00-$3FFF, zero in every save state; any bank, it is always at $2000-$3FFF)
    save = []
    for b, a0, a1 in spaces:
        used = sum(len(c) for bb, aa, c in segs if bb == b and aa == a0)
        pg = (a0 + used + 16 + 255) >> 8
        while (pg + 1) << 8 <= a1 and len(save) < 16: save.append((b, pg)); pg += 1
    for pg in (0x3D, 0x3E, 0x3F):
        if len(save) < 16 and not wseg: save.append((0xF8, pg - 0x20 + 0xA0 - 0x80))
    t = Asm(stub_at)
    t.label('LIVE'); t.db(b'\0')
    t.label('SFRAME'); t.lda('abs', 'LIVE'); t.bne('rel', 'SF1'); t.rts()
    t.label('SF1'); t.jsr('abs', 'MAP'); t.jsr('abs', ewin + eoff + 0); t.jmp('abs', 'UNMAP')
    t.label('SPOST'); t.jsr('abs', 'MAP'); t.jsr('abs', ewin + eoff + 3); t.jsr('abs', 'UNMAP')
    if SCENE_KEY[:7] in SLOW_DMA:                  # the table is complete (ours in): auto SAT DMA off, send it once
        t.st0('imm', 15); t.st1('imm', 0); t.st2('imm', 0)
        t.st0('imm', 19); t.lda('zp', 0x4F); t.sta('abs', 0x0002); t.lda('zp', 0x50); t.sta('abs', 0x0003)
    t.jmp('abs', POST_SITE)
    t.label('SSTART')
    if GAMEBSS:                                    # gameplay: the sound routine reads its table through the $A000/$C000 banks
        t.jsr('abs', CALL_VEC); t.sta('abs', 'SA'); t.lda('imm', 1); t.sta('abs', 'LIVE')
        t.jsr('abs', 'MAP'); t.jsr('abs', ewin + eoff + 6); t.jsr('abs', 'UNMAP'); t.lda('abs', 'SA'); t.rts()
    else:
        t.lda('imm', 1); t.sta('abs', 'LIVE')
        t.jsr('abs', 'MAP'); t.jsr('abs', ewin + eoff + 6); t.sta('abs', 'SA'); t.jsr('abs', 'UNMAP'); t.lda('abs', 'SA'); t.rts()
    t.label('MAP'); t.tma('imm', 0x20); t.sta('abs', 'S5'); t.tma('imm', 0x40); t.sta('abs', 'S6')
    t.lda('imm', eb); t.tam('imm', 0x40); t.lda('abs', BSS + 4); t.tam('imm', 0x20); t.rts()
    t.label('UNMAP'); t.lda('abs', 'S6'); t.tam('imm', 0x40); t.lda('abs', 'S5'); t.tam('imm', 0x20); t.rts()
    t.label('S5'); t.db(b'\0'); t.label('S6'); t.db(b'\0'); t.label('SA'); t.db(b'\0')
    t.assemble()
    # the engine starts with a jump table: FRAME, POST, START (patched in below)
    a = engine(ewin + eoff + JT, segs[0][1], font_m1, y_screen, cues_bank=segs[0][0], post_stub=t.labels['SPOST'], split=split, save=save if not (wseg or SCENE_KEY[:7] in NOBORROW) else [], wcode=bool(wseg), borrow=not (wseg or SCENE_KEY[:7] in NOBORROW), clip=clip,
               wcopy=(tuple((b, 0xA000 + o, ln, WBASE + c0) for b, o, c0, ln in wseg) + ((0x68, 0xA000, 0, WBASE),) * 3)[:3]
               if wseg else ((0x68, 0xA000, 0, WBASE),) * 3)
    code = a.assemble()
    if os.environ.get('DUMPLAB') == SCENE_KEY[:7]: json.dump({k: v for k, v in a.labels.items() if isinstance(v, int)}, open('work/labels_%s.json' % SCENE_KEY[:7], 'w'))
    if split: code = a.segs[0][1]
    if os.environ.get('SUBLAB'):
        import json as _j; _j.dump({k: v for k, v in a.labels.items() if isinstance(v, int)}, open('work/labels_%s.json' % SCENE_KEY, 'w'))
    jt = bytes([0x4C]) + a.labels['FRAME'].to_bytes(2, 'little') + bytes([0x4C]) + a.labels['POST'].to_bytes(2, 'little') + \
         bytes([0x4C]) + a.labels['START'].to_bytes(2, 'little')
    # stub calls go to jt entries at +0, +3, +6
    t2 = Asm(stub_at)
    t2.label('LIVE'); t2.db(b'\0')
    t2.label('SFRAME'); t2.lda('abs', 'LIVE'); t2.bne('rel', 'SF1'); t2.rts()
    t2.label('SF1'); t2.jsr('abs', 'MAP'); t2.jsr('abs', ewin + eoff + 0); t2.jmp('abs', 'UNMAP')
    t2.label('SPOST'); t2.jsr('abs', 'MAP'); t2.jsr('abs', ewin + eoff + 3); t2.jsr('abs', 'UNMAP')
    if SCENE_KEY[:7] in SLOW_DMA:                  # the table is complete (ours in): auto SAT DMA off, send it once
        t2.st0('imm', 15); t2.st1('imm', 0); t2.st2('imm', 0)
        t2.st0('imm', 19); t2.lda('zp', 0x4F); t2.sta('abs', 0x0002); t2.lda('zp', 0x50); t2.sta('abs', 0x0003)
    t2.jmp('abs', POST_SITE)
    t2.label('SSTART')
    if GAMEBSS:                                    # gameplay: the sound routine reads its table through the $A000/$C000 banks
        t2.jsr('abs', CALL_VEC); t2.sta('abs', 'SA'); t2.lda('imm', 1); t2.sta('abs', 'LIVE')
        t2.jsr('abs', 'MAP'); t2.jsr('abs', ewin + eoff + 6); t2.jsr('abs', 'UNMAP'); t2.lda('abs', 'SA'); t2.rts()
    else:
        t2.lda('imm', 1); t2.sta('abs', 'LIVE')
        t2.jsr('abs', 'MAP'); t2.jsr('abs', ewin + eoff + 6); t2.sta('abs', 'SA'); t2.jsr('abs', 'UNMAP'); t2.lda('abs', 'SA'); t2.rts()
    t2.label('MAP'); t2.tma('imm', 0x20); t2.sta('abs', 'S5'); t2.tma('imm', 0x40); t2.sta('abs', 'S6')
    t2.lda('imm', eb if not split else far_bank); t2.tam('imm', 0x40); t2.lda('abs', a.labels['CBANK']); t2.tam('imm', 0x20); t2.rts()
    t2.label('UNMAP'); t2.lda('abs', 'S6'); t2.tam('imm', 0x40); t2.lda('abs', 'S5'); t2.tam('imm', 0x20); t2.rts()
    t2.label('S5'); t2.db(b'\0'); t2.label('S6'); t2.db(b'\0'); t2.label('SA'); t2.db(b'\0')
    stub = t2.assemble(); assert len(stub) <= SL, len(stub)
    if os.environ.get("SUBDBG"): print("STUBLEN", len(stub), file=sys.stderr)
    assert t2.labels['SPOST'] == t.labels['SPOST']
    def put(bank, off, data):
        q = (prog + 4 * (bank - 0x68)) * 2048 + off
        assert all(x == 0xFF for x in d[q:q + len(data)]), (hex(bank), hex(off)); d[q:q + len(data)] = data
    put(0x68, stub_at - 0x6000, stub)
    if MSK_ADDR: put(MSK_BANK, MSK_ADDR - 0xA000, mlist)
    put(eb, eoff, jt + code)
    if split:
        wimg = bytearray(0x4000 - WBASE)
        for addr, c2 in a.segs[1:]:
            if 0x2000 <= addr < 0x4000: wimg[addr - WBASE:addr - WBASE + len(c2)] = c2
            elif addr >= 0xC000: put(far_bank, addr - 0xC000, c2)
            elif addr >= 0x8000: put(0x69, addr - 0x8000, c2)
            else: put(0x68, addr - 0x6000, c2)
        if wseg:
            for wb, wo, c0, ln in wseg: put(wb, wo, bytes(wimg[c0:c0 + ln]))
    for b, ad, data in segs: put(b, ad - 0xA000, data)
    m = prog * 2048 + (MAGIC_AT - 0x6000)
    d[m:m + 6] = b'YS' + bytes([0x4C, t2.labels['SFRAME'] & 0xFF, t2.labels['SFRAME'] >> 8, 0xFF])
    c = prog * 2048 + (call_addr - 0x6000)
    assert d[c:c + 3] == bytes([0x20, CALL_VEC & 0xFF, CALL_VEC >> 8]), hex(call_addr)
    d[c + 1] = t2.labels['SSTART'] & 0xFF; d[c + 2] = t2.labels['SSTART'] >> 8
    return hex(eb), elen, len(segs), len(save)

def load_counts(o):
    """Sectors loaded for each program, from the game's own load calls (LDA #.. / STA $2654.. $264E)."""
    pat = re.compile(rb'\xa9(.)\x8d\x54\x26\xa9(.)\x8d\x55\x26\xa9(.)\x8d\x57\x26\xa9(.)\x8d\x58\x26(?:\xa5.\x8d\x51\x26|\xa9.\x8d\x51\x26)\xa9(.)\x8d\x4e\x26', re.S)
    L = {}
    for m in pat.finditer(o):
        sec = m.group(1)[0] << 16 | m.group(2)[0] << 8 | m.group(3)[0]
        L[sec] = min(L.get(sec, 999), m.group(5)[0])
    L[668] = min(L.get(668, 999), 0x5A)
    return L

def apply(d, root, only=None):
    """Hook the resident program and give every voiced scene its subtitles. -> report."""
    S = json.load(open(os.path.join(root, 'voice_clips/scenes.json')))
    subs = json.load(open(os.path.join(root, 'script/voice_subs.json'), encoding='utf-8'))
    _, labels = yfont.assemble(); font_m1 = labels['FONT'] - 1
    o0 = bytes(d)
    h = resident_hook(); o = RES_HOOK + yfont.RES_OFF
    assert all(x == 0xFF for x in d[o:o + len(h)]), 'resident hook space not free'
    assert RES_HOOK + len(h) <= 0x6000
    d[o:o + len(h)] = h
    s = HOOK_SITE + yfont.RES_OFF
    assert bytes(d[s:s + 4]) == b'\x58\x6c\x72\x20'
    d[s:s + 4] = bytes([0x4C, RES_HOOK & 0xFF, RES_HOOK >> 8, 0xEA])
    done, failed = [], []
    counts = load_counts(o0)
    if os.environ.get('SUBONLY'): only = os.environ['SUBONLY'].split(',')
    for sc in S:
        key = sc['file'][:-4]
        if only and key[:7] not in only: continue
        p = sc['program_sector']; b = d[p * 2048:p * 2048 + 8192]
        global SCENE_KEY; SCENE_KEY = key
        global SAFEP; SAFEP = load_safep(key)
        if SURVEY: subs[key] = subs[key][:1]          # logging build: cues don't matter, room does
        calls = [i for i in range(len(b) - 2) if b[i:i + 3] == b'\x20\x3f\xe0']
        if len(calls) != 1 or key not in subs: failed.append((key, 'calls', len(calls))); continue
        r = build_scene(d, o0, p, counts[p], 0x6000 + calls[0], subs[key], font_m1, clip=(TRACK2_LBA + sc['sector'], sc['sectors']))
        if r[0] is None and r[1] == 'no cue room':          # engine split: put more of it in work RAM
            r = build_scene(d, o0, p, counts[p], 0x6000 + calls[0], subs[key], font_m1, clip=(TRACK2_LBA + sc['sector'], sc['sectors']), wfirst=True)
        if r[0] is None:                                # last resort: the engine without half-width sprites
            global LITE; LITE = True
            r = build_scene(d, o0, p, counts[p], 0x6000 + calls[0], subs[key], font_m1, clip=(TRACK2_LBA + sc['sector'], sc['sectors']))
            if r[0] is None:
                r = build_scene(d, o0, p, counts[p], 0x6000 + calls[0], subs[key], font_m1, clip=(TRACK2_LBA + sc['sector'], sc['sectors']), wfirst=True)
            LITE = False
            if r[0] is not None: print('  (half-width sprites off in', key + ')')
        if r[0] is None:                                # still none: without the blank-cell list
            global NOMASK; NOMASK = True
            r = build_scene(d, o0, p, counts[p], 0x6000 + calls[0], subs[key], font_m1, clip=(TRACK2_LBA + sc['sector'], sc['sectors']))
            if r[0] is None:
                LITE = True
                r = build_scene(d, o0, p, counts[p], 0x6000 + calls[0], subs[key], font_m1, clip=(TRACK2_LBA + sc['sector'], sc['sectors']), wfirst=True)
                LITE = False
            NOMASK = False
            if r[0] is not None: print('  (no blank-cell list in', key + ')')
        if r[0] is None: failed.append((key, r[1]))
        else: done.append((key, r))
    # CD-audio scenes (tools/cdda_en.py): the engine wraps the program's CD_PLAY; CLK 0 = track start
    global CALL_VEC, CDDA_MODE
    import cdda_en
    for trk, prog in CDDA_PROGS.items():
        key = 'track%02d' % trk
        if only and key not in only: continue
        if trk not in cdda_en.CDDA: continue
        b = d[prog * 2048:prog * 2048 + 8192]
        calls = [i for i in range(len(b) - 2) if b[i:i + 3] == b'\x20\x12\xe0']
        if len(calls) != 1: failed.append((key, 'calls', len(calls))); continue
        def clk(tt, t0):                               # track seconds -> CLK seconds: start offset, minus vblanks lost so far
            return tt + CDDA_OFS.get(trk, 0) - sum(l for at, l in CDDA_LOSS.get(trk, ()) if t0 >= at)
        cues = [dict(start=clk(t0, t0), end=clk(t1, t0), en=t) for t0, t1, t in cdda_en.CDDA[trk] if t]
        global LEAD; lead0 = LEAD; LEAD = CDDA_LEAD.get(trk, LEAD)
        for c in cues:                                 # nothing prepared, shown or cleared during a black-screen load (it can freeze the scene)
            t0 = c['start'] - EARLY / FPS - LEAD / FPS; t1 = max(c['end'] + 12 / FPS, c['start'] + 50 / FPS) - EARLY / FPS + 0.05
            for b0, b1 in CDDA_BLACKS.get(trk, ()):
                lo = CDDA_OFS.get(trk, 0) - sum(l for at, l in CDDA_LOSS.get(trk, ()) if b0 > at + 0.01)
                b1 = max(b0 + lo, b1 + lo - sum(l for at, l in CDDA_LOSS.get(trk, ()) if abs(b0 - at) <= 0.01)); b0 += lo   # (the clock stands still during the load)
                if t0 < b1 + 0.05 and t1 > b0 - 0.05: failed.append((key, 'cue over a black', c['en'], round(b0, 2)))
        SCENE_KEY = key; SAFEP = load_safep(key); CALL_VEC = 0xE012; CDDA_MODE = True
        try:
            r = build_scene(d, o0, prog, counts[prog], 0x6000 + calls[0], cues, font_m1)
        finally:
            CALL_VEC = 0xE03F; CDDA_MODE = False; LEAD = lead0
        if r[0] is None: failed.append((key, r[1]))
        else: done.append((key, r))
    # gameplay voice clips (tools/game_clips_en.py): the engine wraps the program's JSR $4417 (sound 6)
    import game_clips_en
    global GAMEBSS, WBASE
    for prog, (call, sec, n) in GAME_CLIPS.items():
        key = 'game%05d' % prog
        if only and key[:7] not in only: continue
        cues = [dict(start=a0, end=a1, en=tx) for a0, a1, tx in game_clips_en.GAME[prog]]
        SCENE_KEY = key; SAFEP = None; CALL_VEC = 0x4417; NOBORROW.add(key[:7])
        gb, wb, lt = GAMEBSS, WBASE, LITE
        GAMEBSS, WBASE, LITE = 0x3C00, 0x3E00, True
        try:
            r = build_scene(d, o0, prog, counts[prog], call, cues, font_m1, y_screen=Y_GAME, clip=(TRACK2_LBA + sec, n))
        finally:
            CALL_VEC = 0xE03F; GAMEBSS, WBASE, LITE = gb, wb, lt
        if r[0] is None: failed.append((key, r[1]))
        else: done.append((key, r))
    return done, failed

GAME_CLIPS = {30084: (0x8361, 30839, 90), 17222: (0x9710, 17881, 82)}   # program: (JSR $4417 of sound 6, clip sector, sectors)
Y_GAME = Y_SCREEN                                  # same place as the cutscene subtitles (user); was 112 (over the bulkhead band)
CDDA_PROGS = {5: 284, 6: 412, 7: 33358, 8: 32832, 9: 2292}                      # CD track -> program that plays it (data sector)
CDDA_LOSS = {7: [(8.6, 16 / FPS), (14.5, 15 / FPS)], 9: [(17.94, 14 / FPS)],
             5: [(t, n / FPS) for t, n in ((10.71, 8), (23.22, 12), (32.13, 3), (36.50, 26), (55.14, 27), (78.58, 23), (88.10, 10), (93.56, 3))],
             6: [(t, n / FPS) for t, n in ((15.58, 25), (18.17, 9), (21.72, 21), (27.34, 20), (35.20, 25), (45.28, 15), (55.29, 8), (64.66, 11),
                 (71.57, 19), (81.35, 28), (85.95, 6))],
             8: [(t, n / FPS) for t, n in ((5.81, 15), (16.26, 22), (28.42, 8), (31.64, 11), (35.05, 16), (39.42, 8), (40.91, 10),
                 (43.49, 16), (45.78, 8), (47.25, 16), (50.34, 16), (55.72, 21), (61.47, 6), (67.21, 17), (70.73, 9), (73.57, 18),
                 (82.21, 10), (94.41, 7))]}   # per track: (track s, vblanks lost) - the scene loads video memory at shot changes
                                             # with interrupts off; CPU-bound, so the same on hardware (measured CLK vs frames, test_HD)
CDDA_LEAD = {5: 40, 6: 40, 7: 40, 8: 40, 9: 40}                          # per track: prepare frames (default LEAD 90), shorter where blacks come thick
CDDA_BLACKS = {7: [(8.59, 8.87), (14.47, 14.74)], 9: [(17.94, 18.19), (42.47, 46.0)],
               5: [(10.67, 12.90), (23.08, 24.78), (33.21, 33.56), (37.84, 38.29), (56.48, 57.33), (62.13, 62.82), (79.92, 80.32),
                   (87.60, 88.80), (94.97, 96.52), (112.02, 116.87)],   # intro: measured from boot (rec_KW_bootfull; 87.6-88.8 white)
                   # (jump-state values were: 10.71-12.56, 23.22-24.41, 32.13, 36.50, 55.14, 78.58, 88.10-88.90, 93.56-94.91, 110.9)
               6: [(15.67, 16.10), (18.25, 18.42), (21.72, 21.83), (27.43, 27.78), (35.29, 35.72), (45.36, 45.63), (55.29, 55.35),
                   (56.21, 57.02), (64.78, 66.85), (71.70, 72.04), (81.35, 81.65), (82.71, 82.95), (85.95, 86.08), (88.0, 93.0)],   # black-screen loads (track s, from recordings)   # to 72 s from boot (rec_KW_bootfull); 21.72 white, 55.29 and after 72 s from jump states
               8: [(5.81, 6.07), (16.26, 16.64), (28.42, 28.57), (31.64, 31.84), (35.05, 35.16), (36.23, 36.41), (39.42, 39.57),
                   (40.91, 41.09), (43.49, 43.77), (45.78, 45.91), (47.25, 47.54), (50.34, 50.62), (55.72, 56.08), (61.47, 61.58),
                   (67.21, 67.38), (68.71, 68.86), (70.73, 70.90), (73.57, 73.88), (82.21, 82.39), (94.41, 94.54), (99.8, 104.0)]}
CDDA_OFS = {5: 0.23, 6: 0.45, 7: 0.23, 8: 0.23, 9: 0.23}                         # per track: seconds to add (CD_PLAY return vs track start), measured (6: played right after 5 in the intro)

if __name__ == '__main__':
    root = sys.argv[1]
    subs = json.load(open(os.path.join(root, 'script/voice_subs.json'), encoding='utf-8'))
    a = engine(0x7000, 0x7400, 0x5AD2); print('engine bytes', len(a.assemble()))
    for k, v in subs.items():
        print(k, 'cues', len(v), 'bytes', len(cue_bytes(v)))
