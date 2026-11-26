"""Removes the game's own "地球滅亡まであとN日" (N days until Earth's destruction) captions, which the English
subtitles translate, so the subtitles no longer need a black box over them.
Scenes 13/17/22/26 draw it into the background tiles (text pixels in-painted from the surrounding picture),
scene 8 and the track 9 departure scene (program 2292) draw it as sprites (cells blanked).
Patched sets are precomputed by work/sweep2/mkdaycap.py into tools/daycaptions.json; each one is checked
against the original bytes before it is written."""
import json, hashlib, os
def apply(d):
    J = json.load(open(os.path.join(os.path.dirname(__file__), 'daycaptions.json')))
    for e in J:
        o = e['prog'] * 2048 + e['off']; new = bytes.fromhex(e['new'])
        assert hashlib.sha1(bytes(d[o:o + e['n']])).hexdigest() == e['orig'], e['label']
        assert len(new) <= e['n']
        d[o:o + len(new)] = new
    return '%d sets' % len(J)
