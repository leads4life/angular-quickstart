# system python3 -I.  NO camera movement, NO transitions: hard cuts only. Static crops of the same picture give variety.
import json, subprocess, os, math
from concurrent.futures import ThreadPoolExecutor
VB = '/tmp/claude-0/s/650815323670/scratchpad/vb'; V7 = VB + '/v7'; V14 = VB + '/v14'
items = json.load(open(V7 + '/timeline_v7.json')); FPS = 25; OW, OH = 1280, 720
TEXT = {4, 8, 9, 10, 30, 31, 32, 36, 41, 42, 47, 48, 49, 50, 51, 53, 54, 55, 56, 58, 59, 60}   # readable text, or a figure near the edge (59) -> one full static frame
# static framings: (zoom, centre x, centre y)
PLANS = [(1.00, .50, .50), (1.30, .28, .45), (1.30, .72, .50), (1.25, .50, .40), (1.30, .50, .62), (1.25, .35, .55), (1.25, .65, .45)]
def segs_for(it):
    n = int(round(it['dur'] * FPS))
    if it['id'] in TEXT: return [(None, n)]
    k = max(1, math.ceil(it['dur'] / 6.5)); base = n // k; rem = n - base * k
    sizes = [base + (1 if i < rem else 0) for i in range(k)]; order = [0]
    while len(order) < k: order.append(1 + (it['id'] + len(order)) % (len(PLANS) - 1))
    for i in range(1, k):
        if order[i] == order[i - 1]: order[i] = 1 + (order[i] % (len(PLANS) - 1))
    return list(zip(order, sizes))
jobs = []; concat = []
for idx, it in enumerate(items):
    if it['kind'] == 'card':
        jobs.append(('card', idx, it, 0, None, int(round(it['dur'] * FPS)), 1, f"{V14}/clips/{idx:03d}_card.mp4")); concat.append(jobs[-1][-1]); continue
    segs = segs_for(it)
    for si, (pl, nfr) in enumerate(segs):
        jobs.append(('scene', idx, it, si, pl, nfr, len(segs), f"{V14}/clips/{idx:03d}_s{it['id']:02d}_{si}.mp4")); concat.append(jobs[-1][-1])
COM = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
def render(j):
    kind, idx, it, si, pl, n, k, out = j
    if kind == 'card':      # appears at once, no fade
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', f"{V7}/cardpng/C{it['id']:02d}.png",
                        '-vf', 'format=yuv420p', '-frames:v', str(n)] + COM + [out], check=True); return out
    src = f"{VB}/big/S{it['id']:02d}.png"
    if pl is None or PLANS[pl][0] == 1.0: vf = f"scale={OW}:{OH}:flags=lanczos"
    else:
        z, cx, cy = PLANS[pl]
        vf = (f"crop=iw/{z}:ih/{z}:max(0\\,min(iw-iw/{z}\\,iw*{cx}-iw/{z}/2)):max(0\\,min(ih-ih/{z}\\,ih*{cy}-ih/{z}/2)),"
              f"scale={OW}:{OH}:flags=lanczos")
    if it['id'] == 58 and si == k - 1: vf += f",fade=t=out:st={n / FPS - 3.0:.2f}:d=3.0"     # closing fade-out only
    vf += ",format=yuv420p"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', src, '-vf', vf, '-frames:v', str(n)] + COM + [out], check=True); return out
with ThreadPoolExecutor(4) as ex: list(ex.map(render, jobs))
open(V14 + '/concat14.txt', 'w').write(''.join(f"file '{c}'\n" for c in concat))
print('clips', len(concat))
