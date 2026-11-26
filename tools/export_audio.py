"""Export each CD audio track of the disc to voice_clips/trackNN.mp3 (for Subtitle Edit / Whisper)."""
import os, sys, subprocess, re
folder = sys.argv[1]
img = os.path.join(folder, 'Uchuu Senkan Yamato (JP).img')
cue = open(os.path.join(folder, 'Uchuu Senkan Yamato (JP).cue'), encoding='latin-1').read().split('REM DISC HASHES')[0]
tracks = []; cur = None
for line in cue.splitlines():
    m = re.match(r'\s*TRACK (\d+) (\S+)', line)
    if m: cur = [int(m.group(1)), m.group(2), None, None]; tracks.append(cur)
    m = re.match(r'\s*INDEX (\d+) (\d+):(\d+):(\d+)', line)
    if m:
        lba = (int(m.group(2)) * 60 + int(m.group(3))) * 75 + int(m.group(4))
        if m.group(1) == '00': cur[3] = lba
        else: cur[2] = lba
total = os.path.getsize(img) // 2352
for i, (n, kind, start, _) in enumerate(tracks):
    if kind != 'AUDIO': continue
    end = total
    if i + 1 < len(tracks): end = tracks[i + 1][3] or tracks[i + 1][2]
    out = os.path.join(folder, 'voice_clips', f'track{n:02d}.mp3')
    if os.path.exists(out): continue
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', '44100', '-ac', '2',
           '-ss', str(start * 2352 / (44100 * 4)), '-t', str((end - start) * 2352 / (44100 * 4)),
           '-i', img, '-b:a', '160k', out]
    subprocess.run(cmd, check=True)
    print(n, 'seconds', round((end - start) / 75, 1))
