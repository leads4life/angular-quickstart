"""SRT caption writer. Splits long phrases into readable cues (<= 2 lines, ~42 chars/line)."""
import textwrap


def _ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _chunks(text, max_chars):
    """Greedy split that prefers breaking after punctuation; never mid-clause if avoidable."""
    words = text.split()
    if len(text) <= max_chars:
        return [words]
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        cand = " ".join(cur)
        rest = " ".join(words[i + 1:])
        if not rest:
            break
        nxt = len(cand) + 1 + len(words[i + 1])
        if w[-1] in ",:;.!?" and len(cand) >= max_chars * 0.35 and (nxt > max_chars * 0.6 or len(rest) <= max_chars):
            out.append(cur)
            cur = []
        elif nxt > max_chars:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def split_phrase(text, start, end, max_chars=84, words=None):
    """Split a phrase into caption cues. If aligned `words` (relative times) match the caption's word
    count, cue times come from the alignment; otherwise they are shared in proportion to characters."""
    from .align import norm_words
    chunks = _chunks(text, max_chars)
    flat = [w for ch in chunks for w in ch]
    aligned = words is not None and len(norm_words(" ".join(flat))) == len(words)
    out, t, k = [], start, 0
    total = sum(len(" ".join(ch)) for ch in chunks)
    for i, ch in enumerate(chunks):
        s = " ".join(ch)
        if aligned:
            n = len(norm_words(s))
            a = start + words[k]["start"]
            b = start + words[k + n - 1]["end"] if i < len(chunks) - 1 else end
            k += n
        else:
            a = t
            b = t + (end - start) * len(s) / total
            t = b
        out.append((a, b, s))
    return out


def write_srt(cues, path, min_dur=0.8):
    """cues: [(start, end, text)] in absolute seconds."""
    lines = []
    for i, (a, b, txt) in enumerate(cues, 1):
        b = max(b, a + min_dur)
        wrapped = "\n".join(textwrap.wrap(txt, 42)[:2]) if len(txt) > 42 else txt
        lines += [str(i), f"{_ts(a)} --> {_ts(b)}", wrapped, ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
