"""Offline narration with Kokoro-82M (Apache-2.0) via kokoro-onnx (MIT).

Each phrase is synthesised separately so its exact start/end time is known; phrases are then
joined with fixed pauses. Results are cached by a hash of (text, voice, speed, model).
"""
import hashlib
import json
import os
import numpy as np
import soundfile as sf

SR = 24000
MODEL_DIR = os.environ.get("MB_MODEL_DIR", os.path.join(os.path.dirname(__file__), "..", "models"))
_kokoro = None


def _engine():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    return _kokoro


def trim_silence(x, thresh_db=-45.0, pad=0.03):
    """Trim leading/trailing near-silence, keeping `pad` seconds."""
    if len(x) == 0:
        return x
    win = int(0.01 * SR)
    n = len(x) // win
    if n == 0:
        return x
    rms = np.sqrt(np.mean(x[: n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms / (np.max(np.abs(x)) + 1e-9))
    idx = np.where(db > thresh_db)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] * win - int(pad * SR))
    b = min(len(x), (idx[-1] + 1) * win + int(pad * SR))
    return x[a:b]


def synth(text, voice="af_heart", speed=1.0, cache_dir="audio/cache"):
    os.makedirs(cache_dir, exist_ok=True)
    key = hashlib.sha1(json.dumps([text, voice, speed, "kokoro-v1.0"]).encode()).hexdigest()[:16]
    path = os.path.join(cache_dir, key + ".wav")
    if os.path.exists(path):
        x, _ = sf.read(path, dtype="float32")
        return x
    samples, sr = _engine().create(text, voice=voice, speed=speed, lang="en-us")
    assert sr == SR
    x = trim_silence(np.asarray(samples, dtype=np.float32))
    sf.write(path, x, SR, subtype="PCM_16")
    return x


def build_scene(scene, out_dir, voice="af_heart", speed=1.0, lead_in=0.6, tail=0.9):
    """scene: dict(id, phrases=[dict(id, text, say, pause)]). Writes <out_dir>/<id>.wav and per-phrase wavs.
    Returns timing manifest with phrase start/end in scene-local seconds."""
    os.makedirs(out_dir, exist_ok=True)
    pdir = os.path.join(out_dir, scene["id"])
    os.makedirs(pdir, exist_ok=True)
    parts = [np.zeros(int(scene.get("lead", lead_in) * SR), np.float32)]
    phrases = []
    for ph in scene["phrases"]:
        x = synth(ph.get("say", ph["text"]), voice=voice, speed=ph.get("speed", speed))
        sf.write(os.path.join(pdir, f"{ph['id']}.wav"), x, SR, subtype="PCM_16")
        t = sum(len(p) for p in parts) / SR
        from .align import align
        words, est = align(x, SR, ph.get("say", ph["text"]), subs=ph.get("align_subs"))
        phrases.append(dict(id=ph["id"], text=ph["text"], say=ph.get("say", ph["text"]),
                            start=round(t, 4), end=round(t + len(x) / SR, 4), words=words, estimated=est))
        parts.append(x)
        parts.append(np.zeros(int(ph.get("pause", 0.25) * SR), np.float32))
    pad = scene.get("tail", tail)
    parts.append(np.zeros(int(pad * SR), np.float32))
    full = np.concatenate(parts)
    sf.write(os.path.join(out_dir, f"{scene['id']}.wav"), full, SR, subtype="PCM_16")
    return dict(id=scene["id"], duration=round(len(full) / SR, 4), phrases=phrases)
