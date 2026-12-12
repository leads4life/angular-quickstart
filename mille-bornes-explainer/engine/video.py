"""Frame renderer: draws frames with skia into numpy buffers and streams them to ffmpeg (H.264)."""
import os
import subprocess
from multiprocessing import Pool
import numpy as np
import skia

from .gfx import W, H

_ctx = {}


def _init(factory, scale):
    _ctx["draw"] = factory()
    _ctx["scale"] = scale


def _render(t):
    s = _ctx["scale"]
    w, h = int(W * s), int(H * s)
    buf = np.zeros((h, w, 4), np.uint8)
    with skia.Surface(buf) as c:
        c.scale(s, s)
        _ctx["draw"](c, t)
    return buf.tobytes()


def render_frame_png(factory, t, path, scale=1.0):
    _init(factory, scale)
    w, h = int(W * scale), int(H * scale)
    buf = np.frombuffer(_render(t), np.uint8).reshape(h, w, 4)
    from PIL import Image
    Image.fromarray(buf[:, :, :3]).save(path)


def render_video(factory, duration, out_path, audio_path=None, fps=30, scale=1.0, workers=None,
                 crf=18, preset="medium"):
    """factory: zero-arg callable returning draw(canvas, t). Must be picklable (module-level)."""
    w, h = int(W * scale), int(H * scale)
    n = int(round(duration * fps))
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
    if audio_path:
        cmd += ["-i", audio_path]
    cmd += ["-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-r", str(fps), "-movflags", "+faststart"]
    if audio_path:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
    cmd += [out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    workers = workers or max(1, (os.cpu_count() or 2))
    times = [i / fps for i in range(n)]
    with Pool(workers, initializer=_init, initargs=(factory, scale)) as pool:
        for i, frame in enumerate(pool.imap(_render, times, chunksize=4)):
            proc.stdin.write(frame)
            if i % (fps * 5) == 0:
                print(f"  frame {i}/{n}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return n
