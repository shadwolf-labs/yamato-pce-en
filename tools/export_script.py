"""Export the Yamato on-screen script to a translation workbook (script/Yamato_script.xlsx) + JSON master."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract as E
import translations as TR, extras as X
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
root = sys.argv[1]
d = open(os.path.join(root, 'work/track02.bin'), 'rb').read()

def sorted_run(t):      # font/glyph-order tables decode as kana in code order: not text
    c = [x for x in t if x != '　']
    if len(c) < 6: return False
    up = sum(1 for a, b in zip(c, c[1:]) if b.encode('cp932') >= a.encode('cp932'))
    return up / (len(c) - 1) >= 0.7
def clean(t): return re.sub('　+', ' ', t.replace('▼', '').replace('{P}', ' / ')).strip(' /')

msgs = E.entries(d)
uniq = {}
for m in msgs:
    if m['off'] < 11 * 2048 or 540 * 2048 <= m['off'] < 541 * 2048 or m['off'] >= 34598 * 2048 + 0x400: continue  # boot / titles / credits handled below
    if sorted_run(m['text']): continue
    u = uniq.setdefault(m['text'], dict(text=m['text'], locs=[]))
    u['locs'].append([m['off'], m['end'] - m['off']])

def slots(start, end, sep=b'\x00'):
    out = []; o = start
    for piece in d[start:end].split(sep):
        if piece:
            try: out.append(dict(text=piece.decode('cp932'), locs=[[o, len(piece)]]))
            except UnicodeDecodeError: pass
        o += len(piece) + 1
    return out
# chapter titles: 9 x 16-char fixed slots at sector 540
t0 = d.index('　　　　ヤマト発進！'.encode('cp932'))
titles = [dict(text=d[t0 + 32*i:t0 + 32*i + 32].decode('cp932'), locs=[[t0 + 32*i, 32]]) for i in range(9)]
# crew names (sector 2594 and copies)
c0 = d.index('古代\x00島\x00'.encode('cp932')); crew = slots(c0, d.index(b'\x00\x02', c0))
crew_copies = len(re.findall(re.escape(d[c0:c0+20]), d))
# staff/cast credits
k0 = d.index('　　　　　　キャスト'.encode('cp932')); k1 = d.index(b'\xff\xff\xff\xff', k0)
credits = slots(k0, k1)
# BGM / movie viewer menus (two layouts: chapters 1-8 and the final chapter)
menus = []
for key in ('ＢＧＭ　セレクト', 'ＢＧＭセレクト'):
    m0 = d.index(key.encode('cp932')); m1 = d.index(b'\x00\x00', m0)
    n = d.count(d[m0:m1])
    for x in slots(m0, m1): x['copies'] = n; menus.append(x)
menu_ranges = [(x['locs'][0][0], x['locs'][0][0] + x['locs'][0][1]) for x in menus]
crew_set = {x['text'] for x in crew}
uniq = {t: u for t, u in uniq.items() if t not in crew_set and not any(t in x['text'] or x['text'].endswith(t) for x in menus)}
ccount = lambda t: len(t.replace('　', '').replace('{P}', '').replace('▼', ''))

data = dict(messages=[], menus=menus, titles=titles, crew=crew, credits=credits)
for u in sorted(uniq.values(), key=lambda u: u['locs'][0][0]): data['messages'].append(u)
json.dump(data, open(os.path.join(root, 'script/script_master.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

wb = Workbook(); H = Font(bold=True, color='FFFFFF'); HF = PatternFill('solid', fgColor='1F3864')
def sheet(name, cols, rows, widths):
    ws = wb.create_sheet(name); ws.append(cols)
    for c in ws[1]: c.font = H; c.fill = HF; c.alignment = Alignment(vertical='center', wrap_text=True)
    for r in rows: ws.append(r)
    for i, w in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(vertical='top', wrap_text=True)
    ws.freeze_panes = 'A2'; return ws
cols = ['ID', 'Disc sector', 'Copies on disc', 'Bytes in slot', 'Japanese (raw, padding kept)', 'Japanese (readable)', 'English', 'Notes']
W = [9, 11, 9, 9, 48, 40, 48, 30]
story = [m for m in data['messages'] if len(m['locs']) <= 3]
shared = [m for m in data['messages'] if len(m['locs']) > 3]
IDX = {m['text']: i for i, m in enumerate(data['messages'])}
def english(m):
    i = IDX.get(m['text'])
    if i is None: return ''
    pages = TR.FIXED.get(i) or TR.T.get(i) or []
    return ' / '.join(p.replace('|', ' ').replace('？', '#') for p in pages)
row = lambda p, i, m: [f'{p}{i+1:04d}', m['locs'][0][0] // 2048, len(m['locs']), m['locs'][0][1], m['text'], clean(m['text']), english(m), '']
sheet('Battle Dialogue', cols, [row('D', i, m) for i, m in enumerate(story)], W)
sheet('Shared Battle Msgs', cols, [row('S', i, m) for i, m in enumerate(shared)], W)
mrow = [row('M', i, m) for i, m in enumerate(menus)]
for r, m in zip(mrow, menus): r[2] = m['copies']
for r, m in zip(mrow, menus): r[6] = X.MENU.get(m['text'], '')
sheet('Menus', cols, mrow, W)
trow = [row('T', i, m) for i, m in enumerate(titles)]
for r, e in zip(trow, X.TITLES): r[6] = e
sheet('Chapter Titles', cols, trow, W)
crow = [row('N', i, m) for i, m in enumerate(crew)]
for r, e in zip(crow, X.NAMES_EN): r[2] = crew_copies; r[6] = e.strip()
sheet('Crew Names', cols, crow, W)
krow = [row('C', i, m) for i, m in enumerate(credits)]
_cr = {off: new for off, raw, new in X.credits_rows(data)}
for r, m in zip(krow, credits):
    nb = _cr.get(m['locs'][0][0])
    r[6] = nb.decode('cp932').strip() if nb else '(names kept in Japanese)'
sheet('Credits', cols, krow, W)
del wb['Sheet']
ws = wb.create_sheet('Read Me', 0)
notes = ['Uchuu Senkan Yamato (PC Engine Super CD-ROM², Human 1992) - English translation workbook',
 '',
 'Fill in the English column only. Do not edit the other columns.',
 'Text is plain Shift-JIS drawn with the System Card font, in boxes padded with full-width spaces.',
 '{P} = the game waits for a button press and starts a new box. ▼ = the "more" arrow before it.',
 'English column = what is in the current test disc (from tools/translations.py and tools/extras.py).',
 '  " / " separates pages (button presses); # marks a number the game fills in.',
 '  English must fit the original slot: about 2 letters per Japanese character, box lines of 20 or 24 letters.',
 '"Copies on disc" > 1: the same line is stored once per chapter file; one English line fixes all copies.',
 'Rows are in disc order, which follows the story order of the 9 chapters.',
 '',
 'Battle Dialogue: crew dialogue, briefings and enemy-analysis reports during each chapter.',
 'Shared Battle Msgs: damage/repair/launch/result messages repeated in every chapter.',
 'Menus: the BGM select / movie viewer menu.',
 'Chapter Titles: the 9 chapter names on the chapter select screen (16 characters each).',
 'Crew Names: bridge crew name labels.  Credits: the ending cast and staff roll.',
 'Story cutscenes are voiced (spoken audio with no on-screen text); subtitles would be a later phase.']
for n in notes: ws.append([n])
ws.column_dimensions['A'].width = 110; ws['A1'].font = Font(bold=True, size=13)
wb.save(os.path.join(root, 'script/Yamato_script.xlsx'))
print('menus', [x['text'] for x in menus]); print('dialogue', len(story), 'shared', len(shared), 'titles', len(titles), 'crew', len(crew), 'credits', len(credits))
print('chars to translate', sum(ccount(m['text']) for m in data['messages'] + menus + titles + crew + credits))
