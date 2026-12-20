# kokoro venv python. Builds voice + ambient beds + captions for the Short.
import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
KW='/tmp/claude-0/s/650815323670/scratchpad/kokoro_work'; OUT='/tmp/claude-0/s/650815323670/scratchpad/short_out'
SR=24000; FADE=.45
DUR=[6,7,7,7,8,7,7,8,4]
LINES=["Day 1 feels like a movie.","Day 3: nowhere to put two grocery bags.","Showers become a whole commute.","Every towel stays a little damp.","Two a.m.: is that wind... or a problem?","Nobody visits. Until dock neighbors do.","You stop missing half your stuff.","Land feels huge, quiet, and weird.",None]
CAP=["Day 1 feels like a movie.","Day 3: nowhere to put two grocery bags.","Showers become a whole commute.","Every towel stays a little damp.","2 a.m.: is that wind... or a problem?","Nobody visits—until dock neighbors do.","You stop missing half your stuff.","Land feels huge, quiet, and weird."]
SPEED=[.95,.92,.95,.95,.9,.95,.95,.88]
starts=[sum(DUR[:i])-i*FADE for i in range(9)]; T=sum(DUR)-8*FADE
k=Kokoro(KW+'/kokoro-v1.0.onnx',KW+'/voices-v1.0.bin')
def synth(text,speed):
    parts=[p.strip() for p in re.split(r'(?<=[.!?])\s+',text) if p.strip()]; out=[]
    for i,p in enumerate(parts):
        s,_=k.create(p,voice='am_michael',speed=speed,lang='en-us'); s=np.asarray(s,np.float32)
        idx=np.where(np.abs(s)>.01)[0]; s=s[max(0,idx[0]-int(.03*SR)):idx[-1]+int(.06*SR)]; out.append(s)
        if i<len(parts)-1: out.append(np.zeros(int(.5*SR),np.float32))
    return np.concatenate(out)
voice=np.zeros(int((T+2)*SR),np.float32); srt=[]; vt=[]
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}"
for i,l in enumerate(LINES):
    if not l: continue
    v=synth(l,SPEED[i]); st=starts[i]+.75 if i else .4; a=int(st*SR); voice[a:a+len(v)]+=v
    srt.append(f"{len(srt)+1}\n{ts(st)} --> {ts(st+len(v)/SR+.25)}\n{CAP[i]}\n"); vt.append((i,round(st,2),round(len(v)/SR,2)))
open(OUT+'/captions.srt','w').write('\n'.join(srt)); print(vt,'T',T)
# ambient beds
rng=np.random.default_rng(3); N=len(voice)
def lp(x,a):
    n=int(min(len(x),8/a)); ker=(a*(1-a)**np.arange(n)).astype(np.float64); L=1<<int(np.ceil(np.log2(len(x)+n)))
    return np.fft.irfft(np.fft.rfft(x.astype(np.float64),L)*np.fft.rfft(ker,L),L)[:len(x)].astype(np.float32)
def noise(): return rng.standard_normal(N).astype(np.float32)
t=np.arange(N)/SR
water=lp(noise(),.02)*(.6+.4*np.sin(2*np.pi*.17*t))*6      # soft lapping
rain=(noise()-lp(noise(),.2))*.5                              # hiss
room=lp(noise(),.005)*3
def env(i,fadein=FADE,fadeout=FADE):
    e=np.zeros(N,np.float32); a=int(starts[i]*SR); b=int((starts[i]+DUR[i])*SR)
    e[a:b]=1; r=int(FADE*SR)
    if i>0: e[a:a+r]=np.linspace(0,1,r)
    if i<8: e[b-r:b]=np.linspace(1,0,r)
    return e
bed=np.zeros(N,np.float32)
for i in (0,2,5,8): bed+=water*env(i)*.9
bed+=rain*env(4)*1.0+rain*env(6)*.7
bed+=room*env(7)*.25+water*env(1)*.3+room*env(3)*.35
bed/= (np.abs(bed).max()+1e-6); bed*=.5
def ring(f,dur,amp,at):
    n=int(dur*SR); x=np.sin(2*np.pi*f*np.arange(n)/SR)*np.exp(-np.arange(n)/SR*7)*amp; a=int(at*SR); fx[a:a+n]+=x
fx=np.zeros(N,np.float32)
ring(2600,.5,.5,starts[0]+3.6); ring(1900,.4,.25,starts[0]+3.62)          # mug clink
ring(660,2.4,.4,starts[5]+2.6)                                              # harbor bell
n=int(1.6*SR); cr=lp(noise()[:n],.03)*np.sin(np.linspace(0,np.pi,n))**2*np.sin(2*np.pi*(60+25*np.linspace(0,1,n))*np.arange(n)/SR)*14; a=int((starts[4]+3.2)*SR); fx[a:a+n]+=cr[:min(n,N-a)]  # hull creak
fx/= (np.abs(fx).max()+1e-6); 
def rms(x): return float(np.sqrt(np.mean(x[np.abs(x)>1e-4]**2)))
vr=rms(voice); mix=voice+bed*(vr*10**(-21/20)/ (rms(bed)+1e-9))+fx*(vr*10**(-17/20)/(rms(fx)+1e-9))*.9
mix=mix[:int(T*SR)]; fo=int(1.5*SR); mix[-fo:]*=np.linspace(1,0,fo)
sf.write(OUT+'/mix.wav',mix,SR); print('audio ok',len(mix)/SR)
