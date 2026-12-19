import json, glob, os, shutil
from PIL import Image
base = '/tmp/claude-0/s/650815323670/scratchpad'
NJ = json.load(open('/root/.claude/uploads/cd47510f-d1d6-5f75-bd3e-05e4c9a4fbc2/da7cf9d8-narration_s01_s38.json'))['scenes']
# frame chosen by matching each scene's description to the pictures (zip prefix numbers)
pick = [4,6,8,12,13,14,15,16,17,18, 34,20,21,22,23,24,25, 45,46,47,48,49,50,51, 55,56,57,58,59,60,61, 62,63,64,65,66,67,68]
durs = [s['duration_seconds'] for s in NJ]
assert len(pick) == 38 and len(set(pick)) == 38 and len(durs) == 38 and sum(durs) == 567
files = {}
for f in glob.glob(f'{base}/pk_part[23]/scenes_batch_*/*.png'):
    files[int(os.path.basename(f).split('_')[0])] = f
os.makedirs('stills', exist_ok=True)
tl = []; t = 0
for i, n in enumerate(pick, 1):
    d = durs[i - 1]
    im = Image.open(files[n]).convert('RGB').resize((1344, 756), Image.LANCZOS)
    im.save(f'stills/S{i:02d}.png')
    tl.append(dict(id=i, start=t, dur=d, src=f'existing #{n:02d}', narration=NJ[i-1]['narration'], level=NJ[i-1]['level'], sfx=NJ[i-1]['audio_sfx'])); t += d
assert t == 567, t
for fn in ('level_6_the_2am_squall', 'level_7_the_math', 'level_8_the_way_out'):
    d = json.load(open(f'{base}/pk_part1/specs/{fn}.json'))
    for s in d['scenes']:
        sid = s['scene_id']
        shutil.copy(f'frames/S{sid:02d}.png', f'stills/S{sid:02d}.png')
        tl.append(dict(id=sid, start=t, dur=s['duration_seconds'], src='drawn placeholder', narration=s['narration'], level=s['section'], sfx=s['audio_sfx'])); t += s['duration_seconds']
assert t == 886, t
json.dump(tl, open('timeline.json', 'w'), indent=1)
print(len(tl), 'scenes', t, 's =', f'{t//60}:{t%60:02d}')
