# kokoro venv python. Ambient beds + effects for scenes 1-38, mixed under the existing voice.
import json, numpy as np, soundfile as sf
VB='/tmp/claude-0/s/650815323670/scratchpad/vb'; SR=24000
tl=json.load(open(VB+'/v7/timeline_v7.json')); last=max(k for k,i in enumerate(tl) if i['kind']=='scene' and i['id']==38); items=tl[:last+1]
T=items[-1]['start']+items[-1]['dur']; N=int(T*SR)
voice,sr=sf.read(VB+'/v7/voice_v7.wav',dtype='float32'); assert sr==SR; voice=np.pad(voice,(0,max(0,N-len(voice))))[:N]
rng=np.random.default_rng(11)
def lp(x,a):
    n=int(min(len(x),8/a)); ker=(a*(1-a)**np.arange(n)); L=1<<int(np.ceil(np.log2(len(x)+n)))
    return np.fft.irfft(np.fft.rfft(x.astype(np.float64),L)*np.fft.rfft(ker,L),L)[:len(x)].astype(np.float32)
def noise(n): return rng.standard_normal(n).astype(np.float32)
def norm(x): return x/(np.sqrt(np.mean(x**2))+1e-9)
def bed(kind,n):
    t=np.arange(n)/SR
    if kind=='rain': return norm(noise(n)-lp(noise(n),.25))*(.8+.2*np.sin(2*np.pi*.3*t))+.6*norm(lp(noise(n),.01))
    if kind=='water': return norm(lp(noise(n),.03))*(.55+.45*np.sin(2*np.pi*.19*t+1))
    if kind=='room': return norm(lp(noise(n),.006))
    if kind=='car': return norm(lp(noise(n),.012))*.9+.35*np.sin(2*np.pi*95*t)*.5
    if kind=='warehouse': return norm(lp(noise(n),.01))*.8+.25*np.sin(2*np.pi*120*t)+.12*np.sin(2*np.pi*240*t)
    if kind=='night':
        g=(np.sin(2*np.pi*11*t)>0.2)*(np.sin(2*np.pi*.7*t+2)>-.3); c=np.sin(2*np.pi*4300*t)*g*.25
        return norm(lp(noise(n),.02))*.8+c
    if kind=='wind': return norm(lp(noise(n),.004))*(.6+.4*np.sin(2*np.pi*.11*t))
    if kind=='fan': return norm(lp(noise(n),.01))*.7+.3*np.sin(2*np.pi*58*t)*(.7+.3*np.sin(2*np.pi*3.3*t))
    return np.zeros(n,np.float32)
BED={1:'rain',2:'rain',3:'car',4:'car',5:'warehouse',6:'water',7:'room',8:'water',9:'water',10:'water',11:'water',12:'fan',13:'room',14:'night',15:'water',16:'water',17:'water',18:'water',
     19:'water',20:'room',21:'water',22:'water',23:'room',24:'night',25:'room',26:'room',27:'room',28:'water',29:'room',30:'water',31:'water',32:'water',33:'room',34:'water',35:'wind',36:'room',37:'wind',38:'rain'}
EXTRA={38:'water',1:'water',2:'water',12:'room',14:'water',24:'water'}                    # second bed layered under the first
LV={'rain':1.0,'water':1.0,'room':.8,'car':.7,'warehouse':.8,'night':.8,'wind':.9,'fan':.8}
vr=float(np.sqrt(np.mean(voice[np.abs(voice)>1e-4]**2))); db=lambda d: vr*10**(d/20)
bedmix=np.zeros(N,np.float32); fx=np.zeros(N,np.float32)
FADE=int(.4*SR)
for it in items:
    if it['kind']!='scene': continue
    sid=it['id']; a=int(it['start']*SR); n=int(it['dur']*SR); b=min(N,a+n); n=b-a
    env=np.ones(n,np.float32); r=min(FADE,n//2); env[:r]=np.linspace(0,1,r); env[-r:]=np.linspace(1,0,r)
    for k,lvl in ((BED.get(sid),-23),(EXTRA.get(sid),-30)):
        if k: bedmix[a:b]+=bed(k,n)*env*db(lvl)*LV[k]
def event(x,at,amp):
    a=int(at*SR); L=min(len(x),N-a)
    if a>=0 and L>0: fx[a:a+L]+=x[:L]*amp
def drip_snd():
    n=int(.12*SR); t=np.arange(n)/SR; f=1500-4000*t; return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*45)).astype(np.float32)
def thunder():
    n=int(3.2*SR); t=np.arange(n)/SR; return (norm(lp(noise(n),.004))*np.exp(-t/1.1)*np.minimum(1,t/.15)).astype(np.float32)
def crackle(n):
    x=np.zeros(n,np.float32); idx=rng.integers(0,n,int(n/SR*14)); x[idx]=rng.uniform(-1,1,len(idx)); return lp(x,.5)*3+lp(noise(n),.4)*.1*(rng.random(n)>.9)
def pour(n): return norm(noise(n)-lp(noise(n),.1))*(.8+.2*np.sin(np.arange(n)/SR*9))
sc={i['id']:i for i in items if i['kind']=='scene'}
def dripsched(sid,per,seed,amp=1.0,start=0):
    s=sc[sid]['start']; k=0
    while True:
        tt=s+start+k*per-seed+.25*per
        if tt>s+sc[sid]['dur']-.2: break
        if tt>=s: event(drip_snd(),tt,db(-17)*amp)
        k+=1
for sid,per,seed in ((25,2.4,0),(1,3.1,0),(2,3.4,.5),(13,3.0,1.1),(20,2.8,.7),(34,1.5,0),(35,3.0,0),(27,3.5,0)): dripsched(sid,per,seed,.8 if sid not in (25,34) else 1.1)
for sid,ts in ((1,(1.4,5.0)),(38,(2.2,7.5,11.0))):
    for q in ts: event(thunder(),sc[sid]['start']+q+.08,db(-13))
for sid in (17,19,27):
    s=sc[sid]; n=int(s['dur']*SR); a=int(s['start']*SR); env=np.ones(n,np.float32); r=int(.5*SR); env[:r]=np.linspace(0,1,r); env[-r:]=np.linspace(1,0,r); fx[a:a+n]+=pour(n)*env*db(-26)
s=sc[23]; n=int(s['dur']*SR); a=int(s['start']*SR); fx[a:a+n]+=crackle(n)*db(-19)
mix=voice+bedmix+fx; mix=np.clip(mix,-1,1)
sf.write(VB+'/v19/mix_all.wav',mix,SR); print('ok',T,'voice rms',vr,'bed rms',float(np.sqrt(np.mean(bedmix**2))),'fx peak',float(np.abs(fx).max()))
