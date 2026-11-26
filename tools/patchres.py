# patchres.py <state files...>: put the current resident hook (tools/subs.py) into jump states, which hold the
# resident program as it was in RAM when they were made (the hook sits in its FF tail at RES_HOOK)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subs
OLD = bytes.fromhex('adfa7fc959d00aadfb7fc953d00320fc7f586c7220')   # the hook before test_EV
new = subs.resident_hook(); span = 0x6000 - subs.RES_HOOK
for f in sys.argv[1:]:
    d = bytearray(open(f, 'rb').read())
    i = d.find(OLD)
    if i < 0:
        j = d.find(new); print(f, 'already current' if j >= 0 else 'NOT FOUND'); continue
    assert d.find(OLD, i + 1) < 0 and all(x == 0xFF for x in d[i + len(OLD):i + span]), f
    d[i:i + span] = new + b'\xff' * (span - len(new)); open(f, 'wb').write(d); print(f, 'patched at', i)
