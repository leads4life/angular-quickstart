# system python3 -I.  0.4 s crossfade between consecutive SCENES (not cards, not crops of one scene). Frame count preserved.
import subprocess, os, sys, numpy as np
from collections import deque
VB = '/tmp/claude-0/s/650815323670/scratchpad/vb'; V14 = VB + '/v14'; V15 = VB + '/v15'
H, W, FPS = 720, 1280, 25; HEAD = 5; L = 2 * HEAD           # 10 frames = 0.4 s
def frames(path):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); n = W * H * 3
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    pr.wait()
clips = [l.split("'")[1] for l in open(V14 + '/concat14.txt') if l.strip()]
name = [os.path.basename(c) for c in clips]; item = [int(n.split('_')[0]) for n in name]; card = ['card' in n for n in name]
def xf(i):   # crossfade at the boundary between clip i and i+1?
    return i < len(clips) - 1 and item[i + 1] != item[i] and not card[i] and not card[i + 1]
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', V15 + '/video_xf.mp4'], stdin=subprocess.PIPE)
tail = None; total = 0; nx = 0
for i, c in enumerate(clips):
    pb = i > 0 and xf(i - 1); pa = xf(i); gen = frames(c); head = []
    if pb:
        for _ in range(HEAD): head.append(next(gen).copy())
        for t in range(L):
            a = (tail[t] if t < HEAD else tail[-1]).astype(np.float32); b = (head[0] if t < HEAD else head[t - HEAD]).astype(np.float32)
            al = (t + 1) / (L + 1); enc.stdin.write(((1 - al) * a + al * b).astype(np.uint8).tobytes()); total += 1
        nx += 1
    buf = deque()
    for fr in gen:
        if pa:
            buf.append(fr.copy())
            if len(buf) > HEAD: enc.stdin.write(buf.popleft().tobytes()); total += 1
        else: enc.stdin.write(fr.tobytes()); total += 1
    if pa: tail = list(buf); assert len(tail) == HEAD, (c, len(tail))
enc.stdin.close(); enc.wait(); print('frames', total, 's', round(total / FPS, 1), 'crossfades', nx)
