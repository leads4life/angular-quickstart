"""Soundtrack assembly: narration + SFX + ducked music, then two-pass EBU R128 loudness normalisation."""
import json
import re
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

SR = 48000


def load_24k_as_48k(path):
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr == SR:
        return x
    assert sr == 24000, sr
    return resample_poly(x, 2, 1).astype(np.float32)


def _add(buf, x, at):
    a = int(round(at * SR))
    if a < 0:
        x = x[-a:]
        a = 0
    n = min(len(x), len(buf) - a)
    if n > 0:
        buf[a:a + n] += x[:n]


def speech_envelope(voice, attack=0.08, release=0.45, thresh=0.01):
    """0..1 'speech active' envelope (smoothed), used to duck the music."""
    hop = SR // 100
    n = len(voice) // hop + 1
    act = np.zeros(n)
    for i in range(n):
        seg = voice[i * hop:(i + 1) * hop]
        act[i] = 1.0 if len(seg) and np.sqrt(np.mean(seg ** 2)) > thresh else 0.0
    # hold gaps shorter than 0.6 s so music doesn't pump between words
    hold = int(0.6 * 100)
    last = -10 ** 9
    for i in range(n):
        if act[i]:
            last = i
        elif i - last < hold:
            act[i] = 1.0
    env = np.zeros(n)
    a_c = 1 - np.exp(-1 / (attack * 100))
    r_c = 1 - np.exp(-1 / (release * 100))
    v = 0.0
    for i in range(n):
        c = a_c if act[i] > v else r_c
        v += (act[i] - v) * c
        env[i] = v
    return np.interp(np.arange(len(voice)) / hop, np.arange(n), env)


def mix(duration, voice_events, sfx_events, music, music_db_open=-14.0, music_db_ducked=-25.0,
        sfx_db=-12.0, voice_db=-3.0):
    """voice_events: [(t, array)], sfx_events: [(t, array, gain_db)], music: array (>= duration)."""
    n = int(duration * SR)
    voice = np.zeros(n, np.float32)
    for t, x in voice_events:
        _add(voice, x, t)
    fx = np.zeros(n, np.float32)
    for t, x, g in sfx_events:
        _add(fx, x * 10 ** ((sfx_db + g) / 20), t)
    env = speech_envelope(voice)
    g_open, g_duck = 10 ** (music_db_open / 20), 10 ** (music_db_ducked / 20)
    mus = np.zeros(n, np.float32)
    mus[: min(n, len(music))] = music[:n]
    mus *= (g_open + (g_duck - g_open) * env).astype(np.float32)
    out = voice * 10 ** (voice_db / 20) + fx + mus
    return np.stack([out, out], axis=1).astype(np.float32)


def loudnorm(in_wav, out_wav, target=-14.0, tp=-1.0, lra=11.0):
    """Two-pass ffmpeg loudnorm (linear mode when possible)."""
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", in_wav, "-af",
           f"loudnorm=I={target}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    stats = json.loads(m.group(0))
    af = (f"loudnorm=I={target}:TP={tp}:LRA={lra}:measured_I={stats['input_i']}:"
          f"measured_TP={stats['input_tp']}:measured_LRA={stats['input_lra']}:"
          f"measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true,"
          f"aresample=48000")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", in_wav, "-af", af,
                    "-ar", "48000", "-c:a", "pcm_s16le", out_wav], check=True)
    return stats


def measure(path):
    """Integrated loudness (LUFS) and true peak (dBTP) via ffmpeg ebur128."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
    return dict(lufs=i, true_peak_dbtp=tp)
