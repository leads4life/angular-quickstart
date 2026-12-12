"""Word-level forced alignment of synthesised narration with PocketSphinx (BSD-2, bundled US English model).

Gives each spoken word a start/end time so animations can be keyed to the exact word. If alignment
fails (e.g. a word is missing from the pronouncing dictionary), falls back to character-proportional
estimates and marks the phrase as `estimated`.
"""
import re
import subprocess
import numpy as np

_dec = None


def _decoder():
    global _dec
    if _dec is None:
        from pocketsphinx import Decoder
        _dec = Decoder(samprate=16000, bestpath=False, loglevel="FATAL")
    return _dec


def norm_words(text):
    t = text.lower().replace("-", " ").replace("’", "'")
    t = re.sub(r"[^a-z0-9' ]+", " ", t)
    return [w for w in t.split() if w]


def _to16k(x, sr):
    from scipy.signal import resample_poly
    y = resample_poly(x, 2, 3) if sr == 24000 else x
    return (np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()


def align(x, sr, say_text, subs=None):
    """Returns list of dict(word, start, end) in seconds relative to x, plus flag estimated."""
    words = norm_words(say_text)
    subs = subs or {}
    q = [subs.get(w, w) for w in words]
    try:
        d = _decoder()
        d.set_align_text(" ".join(q))
        d.start_utt()
        d.process_raw(_to16k(x, sr), full_utt=True)
        d.end_utt()
        segs = [(s.word.split("(")[0], s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg()]
        segs = [s for s in segs if s[0] not in ("<sil>", "<s>", "</s>", "[noise]")]
        if len(segs) == len(words):
            return [dict(word=w, start=round(a, 3), end=round(b, 3)) for w, (_, a, b) in zip(words, segs)], False
    except Exception:
        pass
    # fallback: proportional to characters
    dur = len(x) / sr
    total = sum(len(w) + 1 for w in words)
    out, t = [], 0.0
    for w in words:
        d_ = dur * (len(w) + 1) / total
        out.append(dict(word=w, start=round(t, 3), end=round(t + d_, 3)))
        t += d_
    return out, True


class SceneTimeline:
    """Timing lookup for one scene, built from the TTS manifest (scene-local seconds)."""

    def __init__(self, manifest):
        self.m = manifest
        self.duration = manifest["duration"]
        self.ph = {p["id"]: p for p in manifest["phrases"]}

    def start(self, pid):
        return self.ph[pid]["start"]

    def end(self, pid):
        return self.ph[pid]["end"]

    def word(self, pid, word, nth=0, edge="start"):
        """Absolute (scene-local) time of the nth occurrence of `word` (spoken form) in phrase pid."""
        p = self.ph[pid]
        target = norm_words(word)
        ws = p["words"]
        hits = 0
        for i in range(len(ws) - len(target) + 1):
            if [w["word"] for w in ws[i:i + len(target)]] == target:
                if hits == nth:
                    seg = ws[i] if edge == "start" else ws[i + len(target) - 1]
                    return p["start"] + seg[edge]
                hits += 1
        raise KeyError(f"word {word!r} (#{nth}) not in phrase {pid}: {[w['word'] for w in ws]}")
