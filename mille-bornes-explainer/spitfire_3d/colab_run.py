"""Colab driver. Usage (from this folder):  python colab_run.py preview | full
Renders with Blender's own Python (`blender -b -P`), then overlays + encodes with the system Python and ffmpeg."""
import os, subprocess, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
BLENDER = os.environ.get("BLENDER", "blender")
os.environ.setdefault("SPIT_AUDIO", "audio_calm_heart_full")      # full calm narration set (voice af_heart): intro, steps 1-18, paint and decals, reveal
sys.path.insert(0, HERE)
import timeline
FPS, TOTAL = 24, timeline.load_all()["total"]
SOUND = "out/soundtrack_" + os.environ["SPIT_AUDIO"] + ".wav"

def sh(*c): subprocess.run([str(x) for x in c], check=True)

def render(lo, hi, samples):
    env = dict(os.environ, SPIT_GPU="1")
    cmd = [BLENDER, "-b", "-P", "scene3d_full.py", "--", "--out", "out/all2", "--meta", "out/meta2",
           "--samples", str(samples), "--range", f"{lo}:{hi}"]
    subprocess.run(cmd, check=True, env=env)

def encode(lo, hi, out):
    sh(sys.executable, "overlay.py", "--src", "out/all2", "--meta", "out/meta2", "--out", "out/final", "--frames", f"{lo}:{hi}")
    if not os.path.exists(SOUND):
        sh(sys.executable, "-c", f"import asmr_full; asmr_full.build({SOUND!r})")
    t0 = lo / FPS; dur = (hi - lo + 1) / FPS
    sh("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", FPS, "-start_number", lo, "-i", "out/final/o%04d.png",
       "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", SOUND,
       "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out)
    print("WROTE", os.path.abspath(out))

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    os.makedirs("out", exist_ok=True)
    if mode == "preview":      # first 4 seconds: intro with tools and title
        render(0, 95, 8); encode(0, 95, "out/colab_preview.mp4")
    elif mode == "range":      # usage: colab_run.py range LO HI [out.mp4]  (e.g. one scene)
        lo, hi = int(sys.argv[2]), int(sys.argv[3]); render(lo, hi, 12); encode(lo, hi, sys.argv[4] if len(sys.argv) > 4 else f"out/range_{lo}_{hi}.mp4")
    elif mode == "full":
        render(0, TOTAL - 1, 12); encode(0, TOTAL - 1, "out/spitfire_full_relaxing_buildalong.mp4")
    else:
        sys.exit("usage: colab_run.py preview | range LO HI [out.mp4] | full")
