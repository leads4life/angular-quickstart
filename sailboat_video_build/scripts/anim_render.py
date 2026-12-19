# system python3 -I.  Renders the animated Level 6 pilot: card + 9 animated scenes, 12.5 drawn frames/s shown on twos at 25 fps.
import sys, json, subprocess, os
sys.path.insert(0, '/tmp/claude-0/s/650815323670/scratchpad/vb/scripts')
from multiprocessing import Pool
VB = '/tmp/claude-0/s/650815323670/scratchpad/vb'; V17 = VB + '/v17'; FPS = 25
tl = json.load(open(VB + '/v7/timeline_v7.json'))
ORDER = [39, 40, 41, 42, 43, 59, 60, 44, 45]
card = [i for i in tl if i['kind'] == 'card' and i['id'] == 39][0]
scenes = {i['id']: i for i in tl if i['kind'] == 'scene'}
seq = [('card', 39, card)] + [('scene', s, scenes[s]) for s in ORDER]

def render(job):
    kind, sid, it = job; n = int(round(it['dur'] * FPS)); out = f"{V17}/clips/{kind}{sid:02d}.mp4"
    if kind == 'card':
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', f"{VB}/v7/cardpng/C{sid:02d}.png", '-vf', 'format=yuv420p',
                        '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], check=True); return out
    import anim_l6b as A
    from PIL import Image
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    buf = b''
    for i in range(n):
        if i % 2 == 0: buf = A.FUNCS[sid](i / FPS, it['dur']).im.resize((1280, 720), Image.LANCZOS).tobytes()
        pr.stdin.write(buf)
    pr.stdin.close(); pr.wait(); print('done', sid, flush=True); return out

if __name__ == '__main__':
    with Pool(4) as p: outs = p.map(render, seq, chunksize=1)
    open(V17 + '/concat.txt', 'w').write(''.join(f"file '{o}'\n" for o in outs))
    total = sum(int(round(it['dur'] * FPS)) for _, _, it in seq) / FPS
    json.dump(dict(start=card['start'], length=total), open(V17 + '/slice.json', 'w')); print('total', total, 'start', card['start'])
