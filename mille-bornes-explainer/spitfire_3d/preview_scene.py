"""Animatic of one scene: renders every STEP-th frame at low samples, composites overlays, muxes the matching sound.
Usage: SPIT_AUDIO=audio_calm_heart_full python preview_scene.py c03 [step=4] [samples=4]   (run with the python that has bpy)"""
import os, subprocess, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
os.environ.setdefault("SPIT_AUDIO", "audio_calm_heart_full")
import timeline
sid = sys.argv[1]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 4; samples = sys.argv[3] if len(sys.argv) > 3 else "4"
G = timeline.load_all(); sc = [s for s in G["scenes"] if s["id"] == sid][0]
lo, n = sc["f0"], sc["n"]; frames = list(range(lo, lo + n, step))
out = f"out/prev_{sid}"; os.makedirs(out, exist_ok=True)
subprocess.run([os.environ.get("PY_RENDER", sys.executable), "scene3d_full.py", "--out", out + "/r", "--meta", out + "/m", "--samples", samples, "--only", ",".join(map(str, frames))], check=True)
import overlay
overlay.run(out + "/r", out + "/m", out + "/o", frames)
for i, f in enumerate(frames):                              # sequential names for ffmpeg
    os.replace(f"{out}/o/o{f:04d}.png", f"{out}/o/s{i:05d}.png")
snd = "out/soundtrack_" + os.environ["SPIT_AUDIO"] + ".wav"
if not os.path.exists(snd):
    subprocess.run([sys.executable, "-c", f"import asmr_full; asmr_full.build({snd!r})"], check=True)
mp4 = f"out/prev_{sid}.mp4"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(24 / step), "-i", out + "/o/s%05d.png",
                "-ss", f"{lo / 24:.3f}", "-t", f"{n / 24:.3f}", "-i", snd, "-vf", "fps=24", "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4], check=True)
print("WROTE", mp4)
