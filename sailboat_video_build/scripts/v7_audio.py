# Run with the kokoro venv python.  Builds v7 narration, timeline_v7.json, voice_v7.wav
import json, re, os, subprocess, hashlib, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
VB = '/tmp/claude-0/s/650815323670/scratchpad/vb'; V7 = VB + '/v7'; KW = '/tmp/claude-0/s/650815323670/scratchpad/kokoro_work'
SR = 24000; VOICE = 'am_michael'
SLOW = {2,10,17,24,31,38,44,45,51,54,57,58}   # emotional beats / level endings
TIGHT = {9,28,30,47,48,49,50}                  # lists and math
def speed_for(sid): return 0.90 if sid in SLOW else 1.0 if sid in TIGHT else 0.97
SC = json.load(open(V7 + '/script_v7.json')); cards = {int(k): v for k, v in SC['cards'].items()}
k = Kokoro(KW + '/kokoro-v1.0.onnx', KW + '/voices-v1.0.bin')

def synth(text, speed=0.97):
    parts = [p.strip() for p in re.split(r'(?<=[.!?])\s+', text.strip()) if p.strip()]
    out = []
    for i, p in enumerate(parts):
        s, _ = k.create(p, voice=VOICE, speed=speed, lang='en-us'); s = np.asarray(s, np.float32)
        idx = np.where(np.abs(s) > 0.01)[0]
        if len(idx): s = s[max(0, idx[0] - int(.03 * SR)): idx[-1] + int(.06 * SR)]
        out.append(s)
        if i < len(parts) - 1:
            n = len(p.split()); out.append(np.zeros(int((.65 if n <= 3 else .5 if n <= 5 else .38) * SR), np.float32))
    return np.concatenate(out)

def shift(x, path):
    sf.write(path, x, SR); return x

ORDER = list(range(1, 44)) + [59, 60] + list(range(44, 59))   # 59 = Ray's lantern, 60 = voltmeter, both inside Level 6
def get_voice(path, text, speed):
    key = hashlib.sha1(f'{text}|{speed:.2f}'.encode()).hexdigest()
    if os.path.exists(path) and os.path.exists(path + '.key') and open(path + '.key').read() == key:
        y, sr = sf.read(path, dtype='float32'); assert sr == SR; return y
    v = shift(synth(text, speed), path); open(path + '.key', 'w').write(key); return v
items = []; voices = []; t = 0.0
for pos, sid in enumerate(ORDER):
    nxt = ORDER[pos + 1] if pos + 1 < len(ORDER) else None
    if sid in cards:
        v = get_voice(f'{V7}/narr/C{sid:02d}.wav', cards[sid][0], 0.92); L = len(v) / SR
        lead = .9; dur = max(5.0, lead + L + 1.8)
        items.append(dict(kind='card', id=sid, start=t, dur=dur, text=cards[sid][0], l1=cards[sid][1], l2=cards[sid][2], lead=lead)); voices.append((t + lead, v)); t += dur
    v = get_voice(f'{V7}/narr/S{sid:02d}.wav', SC['scenes'][str(sid)], speed_for(sid)); L = len(v) / SR
    lead = .3 if sid <= 2 else .6
    tail = .7 if sid == 1 else (1.8 if nxt in cards else 1.0)
    if sid == 58: tail = 4.5
    dur = max(5.0, lead + L + tail)
    items.append(dict(kind='scene', id=sid, start=t, dur=dur, text=SC['scenes'][str(sid)], lead=lead, voice_len=L)); voices.append((t + lead, v)); t += dur
    print(sid, round(L, 1), round(dur, 1), flush=True)
T = t; N = int(np.ceil(T * SR)) + SR; mix = np.zeros(N, np.float32)
for st, v in voices:
    i = int(st * SR); mix[i:i + len(v)] += v
sf.write(V7 + '/voice_v7.wav', mix[:int(T * SR)], SR)
json.dump(items, open(V7 + '/timeline_v7.json', 'w'), indent=1)
# stats
sc = [it for it in items if it['kind'] == 'scene']; words = sum(len(it['text'].split()) for it in sc)
sents = [len(q.split()) for it in sc for q in re.split(r'(?<=[.!?])\s+', it['text']) if q.strip()]
print('TOTAL', round(T, 1), 's =', f'{int(T)//60}:{int(T)%60:02d}', '| words', words, '| wpm', round(words / T * 60),
      '| sentences', len(sents), 'avg', round(sum(sents) / len(sents), 1), '| <6w', round(100 * sum(1 for n in sents if n < 6) / len(sents)), '%')
