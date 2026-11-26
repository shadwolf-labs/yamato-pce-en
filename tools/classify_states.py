"""Sort survey save states by the scene program sitting in bank $68 when each was taken.
usage: classify_states.py <folder>  -> renames work/survey/run_*.state to sceneNN_k.state (or other_*.state)"""
import sys, os, glob, json
root = sys.argv[1]
d = open(os.path.join(root, 'work/track02.bin'), 'rb').read()
S = json.load(open(os.path.join(root, 'voice_clips/scenes.json')))
progs = {s['file'][:7]: d[s['program_sector'] * 2048:s['program_sector'] * 2048 + 1024] for s in S}
SR = 98333
for f in sorted(glob.glob(os.path.join(root, 'work/survey/run_*.state'))):
    st = open(f, 'rb').read(); b = st[SR:SR + 1024]
    key = next((k for k, p in progs.items() if p == b), None)
    if key is None: dst = f.replace('run_', 'other_')
    else:
        n = 1
        while os.path.exists(os.path.join(root, f'work/survey/{key}_{n}.state')): n += 1
        dst = os.path.join(root, f'work/survey/{key}_{n}.state')
    os.rename(f, dst); print(os.path.basename(f), '->', os.path.basename(dst))
