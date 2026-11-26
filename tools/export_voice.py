"""Export every voiced story-scene clip (ADPCM streamed with AD_CPLAY) to voice_clips/sceneNN_sSSSSS.mp3.
Clips are found from the scene programs' AD_CPLAY calls (sector, length in sectors, rate code 14 = 16 kHz)."""
import sys, os, re, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adpcm, numpy as np
folder = sys.argv[1]
d = open(os.path.join(folder, 'work/track02.bin'), 'rb').read()
clips = {}
for m in re.finditer(rb'\x20\x3f\xe0', d):
    o = m.start(); win = d[max(0, o - 60):o]; regs = {}
    for k in re.finditer(rb'\xa9(.)\x85([\xf8-\xff])', win, re.S): regs[k.group(2)[0]] = k.group(1)[0]
    for k in re.finditer(rb'\x64([\xf8-\xff])', win, re.S): regs[k.group(1)[0]] = 0
    if all(r in regs for r in (0xfc, 0xfd, 0xfe, 0xf8, 0xf9)):
        sec = regs[0xfc] << 16 | regs[0xfd] << 8 | regs[0xfe]; ln = regs.get(0xfa, 0) << 16 | regs[0xf9] << 8 | regs[0xf8]
        clips[sec] = dict(sector=sec, sectors=ln, rate=32000 // (16 - regs.get(0xff, 14)), program_sector=o // 2048)
out = []
for n, sec in enumerate(sorted(clips), 1):
    c = clips[sec]; name = f'scene{n:02d}_s{sec:05d}'
    c['file'] = name + '.mp3'; c['seconds'] = round(c['sectors'] * 4096 / c['rate'], 1); out.append(c)
    mp3 = os.path.join(folder, 'voice_clips', c['file'])
    if os.path.exists(mp3): continue
    pcm = adpcm.decode(d[sec * 2048:(sec + c['sectors']) * 2048], True).astype(np.float64)
    y = (pcm - pcm.mean()); y = np.clip(y * (20000 / max(1, np.percentile(np.abs(y), 99.9))), -32767, 32767).astype(np.int16)
    tmp = os.path.join(os.path.expanduser('~'), 'tmp_clip.wav'); adpcm.wav(tmp, y, c['rate'])
    # high-pass removes the slow DC drift of the 4-bit decoder
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-af', 'highpass=f=60', '-b:a', '96k', mp3], check=True)
    print(name, c['seconds'], 's', flush=True)
json.dump(out, open(os.path.join(folder, 'voice_clips', 'scenes.json'), 'w'), indent=1)
