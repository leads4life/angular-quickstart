"""All music and sound effects are synthesized here, so nothing needs a licence or credits."""
import numpy as np
SR = 48000
rng = np.random.default_rng(4)

def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a=.005, d=.2): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def noise(d, lo, hi):
    n = int(d * SR); f = np.fft.rfft(rng.standard_normal(n)); hz = np.fft.rfftfreq(n, 1 / SR)
    f *= np.clip((hz - lo) / (lo * .3 + 1), 0, 1) * np.clip((hi - hz) / (hi * .3), 0, 1)
    y = np.fft.irfft(f, n); return y / np.abs(y).max()
def tone(f, d, dec, harm=(1, .3, .12)):
    x = t_(d); y = sum(a * np.sin(2 * np.pi * f * (i + 1) * x) for i, a in enumerate(harm)); return y * env(len(x), .006, dec)
def at(buf, x, t, g=1.0):
    i = int(t * SR)
    if 0 <= i < len(buf): buf[i:i + len(x)] += g * x[:len(buf) - i]

def fx(name):
    if name == "pop":
        x = t_(.12); return np.sin(2 * np.pi * (380 * x + 2200 * x ** 2)) * env(len(x), .004, .035) * .7
    if name == "place":
        x = t_(.2); return np.sin(2 * np.pi * 120 * x) * env(len(x), .002, .045) * .9 + noise(.2, 600, 3500) * env(len(x), .001, .014) * .45
    if name == "thud":
        x = t_(.6); return np.sin(2 * np.pi * (90 * x - 40 * x ** 2)) * env(len(x), .003, .16) + noise(.6, 40, 400) * env(len(x), .002, .08) * .5
    if name == "dice":
        out = np.zeros(int(.75 * SR)); t = 0
        while t < .6:
            at(out, noise(.05, 1500, 7000) * env(int(.05 * SR), .001, .007), t, rng.uniform(.4, .9))
            at(out, tone(rng.uniform(900, 1900), .04, .006), t, .25); t += rng.uniform(.035, .1)
        return out
    if name == "card":
        x = noise(.16, 1800, 9000); n = len(x); return x * np.sin(np.pi * np.arange(n) / n) ** 2 * .35
    if name == "whoosh":
        x = noise(.5, 250, 2600); n = len(x); return x * np.sin(np.pi * np.arange(n) / n) ** 3 * .45
    if name == "coin":
        out = np.zeros(int(.5 * SR)); at(out, tone(988, .2, .06), 0, .45); at(out, tone(1319, .4, .12), .07, .45); return out
    if name == "chime":
        out = np.zeros(int(1.6 * SR))
        for i, f in enumerate((784, 988, 1175, 1568)): at(out, tone(f, 1.2, .35, (1, .2, .08)), i * .09, .28)
        return out
    if name == "magic":
        out = np.zeros(int(1.2 * SR))
        for i, f in enumerate((1047, 1319, 1568, 1976, 2093, 2637)): at(out, tone(f, .6, .16, (1, .1)), i * .06, .18)
        return out
    if name == "wrong":
        out = np.zeros(int(.45 * SR)); at(out, tone(196, .18, .09, (1, .6, .4, .3)), 0, .35); at(out, tone(147, .28, .12, (1, .6, .4, .3)), .13, .4); return out
    if name == "sting":
        out = np.zeros(int(1.4 * SR))
        for i, f in enumerate((220, 208, 156)): at(out, tone(f, .8, .25, (1, .7, .5, .35, .2)), i * .18, .25)
        at(out, fx("thud"), 0, .5); return out
    if name == "fanfare":
        out = np.zeros(int(2.2 * SR))
        for i, f in enumerate((523, 659, 784)): at(out, tone(f, .3, .15, (1, .5, .35, .2)), i * .13, .3)
        for f in (523, 659, 784, 1047): at(out, tone(f, 1.6, .5, (1, .45, .3, .15)), .42, .18)
        return out
    if name == "splash":
        x = noise(2.0, 100, 1800); n = len(x); return x * np.sin(np.pi * np.arange(n) / n) ** 2 * .5
    raise KeyError(name)

def pluck(f, d, bright=.5):
    """Karplus-Strong lute string."""
    N = int(SR / f); n = int(d * SR)
    block = rng.uniform(-1, 1, N); block = bright * block + (1 - bright) * np.convolve(block, np.ones(6) / 6, "same"); block -= block.mean()
    out = []
    for _ in range(n // N + 1):
        out.append(block); block = .498 * (block + np.roll(block, 1))
    y = np.concatenate(out)[:n]; y[-400:] *= np.linspace(1, 0, 400); return y

def music(total):
    """A gentle original folk tune: 8 bars of D dorian-flavoured lute over a soft drone."""
    beat = 60 / 92; bar = 4 * beat; loop = np.zeros(int((8 * bar + 3) * SR))
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [(50, 57, 62, 65), (48, 55, 60, 64), (53, 60, 65, 69), (48, 55, 60, 64), (50, 57, 62, 65), (55, 59, 62, 67), (48, 55, 60, 64), (50, 57, 62, 65)]
    tune = [[74, None, 77, 76], [72, None, 76, None], [77, 79, 81, None], [79, 76, 72, None], [74, 77, 81, 79], [79, None, 74, 71], [72, 76, 74, 72], [74, None, None, None]]
    for b, (ch, mel) in enumerate(zip(chords, tune)):
        for k, idx in enumerate((0, 1, 2, 3, 2, 1, 2, 1)):
            at(loop, pluck(hz(ch[idx]), 1.6, .35), b * bar + k * beat / 2, .28 if k else .4)
        for k, m in enumerate(mel):
            if m: at(loop, pluck(hz(m), 2.0, .6), b * bar + k * beat, .3)
        x = t_(bar + .4); drone = (np.sin(2 * np.pi * hz(ch[0] - 12) * x) + .5 * np.sin(2 * np.pi * hz(ch[1] - 12) * x * 1.002))
        r = int(.4 * SR); e = np.ones(len(x)); e[:r] = np.linspace(0, 1, r); e[-r:] = np.linspace(1, 0, r)
        at(loop, drone * e, b * bar, .07)
    n = int(8 * bar * SR); tail = loop[n:]; loop = loop[:n]; loop[:len(tail)] += tail
    y = np.tile(loop, int(total * SR) // n + 1)[:int(total * SR)]
    return y / np.abs(y).max()

def mix(voice, cues, total):
    n = int(round(total * SR)); v = np.zeros(n); v[:len(voice)] = voice[:n]
    v *= .82 / np.abs(v).max()
    hop = 480; e = np.array([np.abs(v[i:i + hop]).max() for i in range(0, n, hop)])
    talking = np.convolve((e > .025).astype(float), np.ones(60) / 60, "same")  # ~0.6 s smoothing
    duck = np.interp(np.arange(n), np.arange(len(e)) * hop, .17 - .115 * np.clip(talking * 1.8, 0, 1))
    m = music(total + 1)[:n] * duck   # +1 s guards against float rounding
    m[:SR] *= np.linspace(0, 1, SR); m[-4 * SR:] *= np.linspace(1, 0, 4 * SR)
    s = np.zeros(n); cache = {}
    for t, name, vol in cues:
        if name not in cache: cache[name] = fx(name)
        at(s, cache[name], t, vol * .28)
    out = v + m + s
    return np.tanh(out * 1.05) / np.tanh(1.3)
