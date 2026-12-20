# "Bring the stills to life" test: ambient animation over the real images. system python3 -I
import math, random, json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from multiprocessing import Pool
VB='/tmp/claude-0/s/650815323670/scratchpad/vb'; OUT=VB+'/v18'; W,H,FPS=1280,720,25
tl=json.load(open(VB+'/v7/timeline_v7.json'))
SEL=[i for i in tl[:6]]                      # S1, S2, card L1, S3, S4, S5
T0=SEL[0]['start']; TEND=SEL[-1]['start']+SEL[-1]['dur']
def sp(t,p,ph=0): return math.sin(2*math.pi*t/p+ph)
def X(f): return f*W
def Y(f): return f*H

def paste(b,p,x,y): b.alpha_composite(p,(int(x),int(y)))
def glow(b,x,y,r,col,a,t,fl=.2,seed=0):
    f=1+fl*(.5*sp(t,.37,seed)+.3*sp(t,.91,seed*2)+.2*sp(t,.13,seed*3)); rr=max(2,r*f); m=int(rr*2.4)
    p=Image.new('RGBA',(m*2,m*2),(0,0,0,0)); ImageDraw.Draw(p).ellipse([m-rr,m-rr,m+rr,m+rr],fill=col+(int(max(0,min(255,a*f))),))
    paste(b,p.filter(ImageFilter.GaussianBlur(rr*.55)),x-m,y-m)
def motes(b,t,box,n=20,col=(255,240,200),a=110,seed=2,spd=10,size=2.2):
    r=random.Random(seed); x0,y0,x1,y1=box; d=ImageDraw.Draw(b)
    for i in range(n):
        bx=r.uniform(x0,x1); by=r.uniform(y0,y1); ph=r.uniform(0,6.28); u=t*spd*r.uniform(.5,1.4)
        x=x0+((bx-x0)+u*.6+12*math.sin(t*.8+ph))%(x1-x0); y=y0+((by-y0)-u)%(y1-y0); al=int(a*(.4+.6*abs(math.sin(t*1.1+ph)))); s=size*r.uniform(.6,1.5)
        d.ellipse([x-s,y-s,x+s,y+s],fill=col+(al,))
def shimmer(b,t,box,col=(190,215,240),n=40,a=120,seed=4):
    r=random.Random(seed); x0,y0,x1,y1=box; d=ImageDraw.Draw(b)
    for i in range(n):
        ph=r.uniform(0,6.28); bx=r.uniform(x0,x1); by=r.uniform(y0,y1); L=r.uniform(18,60); al=int(a*max(0,math.sin(t*r.uniform(.8,2.0)+ph))**2)
        if al>8: x=bx+8*sp(t,3.1,ph); d.line([(x,by),(x+L,by)],fill=col+(al,),width=2)
def rain(b,t,n=110,seed=5,a=55,speed=900,ln=40,slant=.2,box=None):
    x0,y0,x1,y1=box or (0,0,W,H); w=int(x1-x0); h=int(y1-y0); lay=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(lay); r=random.Random(seed)
    for i in range(n):
        px=r.uniform(0,w+60); py=r.uniform(0,h); v=speed*r.uniform(.7,1.3); y=(py+v*t)%(h+60)-30; x=px-(slant*v*t)%(w+60)
        d.line([(x,y),(x-ln*slant,y+ln)],fill=(205,222,245,a),width=1)
    paste(b,lay,x0,y0)
def ripples(b,t,x,y,n=3,maxr=70,col=(220,235,250),a=150,seed=0,per=1.6):
    d=ImageDraw.Draw(b)
    for i in range(n):
        u=((t+seed)/per+i/n)%1.0; r=6+maxr*u; d.ellipse([x-r,y-r*.38,x+r,y+r*.38],outline=col+(int(a*(1-u)),),width=2)
def drip(b,t,x,y0,fall=45,per=2.4,seed=0,col=(190,215,240)):
    u=((t+seed)%per)/per
    if u<.25: s=u/.25; yy=y0+fall*s*s; ImageDraw.Draw(b).ellipse([x-2,yy-3,x+2,yy+4],fill=col+(int(190*(1-s*.4)),))
def droplets(b,t,x,y,per=1.1,n=9,seed=0):
    r=random.Random(seed); d=ImageDraw.Draw(b)
    for i in range(n):
        u=((t/per)+i/n)%1.0; vx=r.uniform(-60,60); vy=r.uniform(120,190); px=x+vx*u; py=y-vy*u+260*u*u; d.ellipse([px-2,py-2,px+2.5,py+2.5],fill=(235,245,255,int(220*(1-u))))
def flicker_lights(b,t,pts,seed=1):
    for k,(fx,fy,r) in enumerate(pts):
        base=1.0; bad=(k==2)
        v=1+.06*sp(t,.2+k*.07,k)
        if bad and (t%5.0)<.3: v=.2+.8*abs(math.sin(t*40))
        glow(b,X(fx),Y(fy),r,(255,252,235),int(75*v),t,fl=.04,seed=k)
def sweep(b,t,box,per=3.6,a=70):
    x0,y0,x1,y1=[int(v) for v in box]; w=x1-x0; h=y1-y0; lay=Image.new('RGBA',(w,h),(0,0,0,0)); u=(t%per)/per*1.6-.3
    ImageDraw.Draw(lay).polygon([(u*w,0),(u*w+w*.18,0),(u*w+w*.18-h*.25,h),(u*w-h*.25,h)],fill=(255,255,255,a)); paste(b,lay.filter(ImageFilter.GaussianBlur(6)),x0,y0)

def fx(sid,t,b):
    if sid==1:
        rain(b,t,n=140,a=60,speed=1000,ln=46,slant=.3)
        for ft in (1.4,1.55,5.0):
            u=t-ft
            if 0<=u<.25:
                k=1-u/.25
                for px,py in ((.16,.19),(.77,.08),(.64,.185),(.045,.07)): glow(b,X(px),Y(py),60,(200,220,255),int(180*k),t,fl=0)
                b.alpha_composite(Image.new('RGBA',(W,H),(190,210,255,int(28*k))))
        glow(b,X(.47),Y(.235),26,(255,250,220),170,t,fl=.25,seed=1); glow(b,X(.60),Y(.42),90,(255,235,170),22,t,fl=.3,seed=2)
        shimmer(b,t,(X(.06),Y(.66),X(.94),Y(.98)),a=110,seed=1); ripples(b,t,X(.53),Y(.87),n=3,maxr=110,seed=0); ripples(b,t,X(.45),Y(.92),n=2,maxr=70,seed=.7,per=2.1)
        droplets(b,t,X(.55),Y(.8),seed=3)
        for dx,dy,s in ((.075,.50,0),(.80,.36,.9),(.835,.60,1.7),(.66,.60,.4),(.43,.85,0)): drip(b,t,X(dx),Y(dy),seed=s)
    elif sid==2:
        shimmer(b,t,(X(.10),Y(.50),X(.95),Y(.96)),a=120,seed=2); ripples(b,t,X(.46),Y(.58),n=3,maxr=130,seed=0,per=2.0); ripples(b,t,X(.62),Y(.80),n=2,maxr=90,seed=.9,per=2.4)
        glow(b,X(.50),Y(.04),200,(255,235,170),55,t,fl=.25,seed=2); glow(b,X(.46),Y(.36),22,(255,60,50),150,t,fl=.7,seed=4)
        for dx,dy,s in ((.78,.30,0),(.20,.22,1.1),(.90,.40,.6)): drip(b,t,X(dx),Y(dy),seed=s)
        motes(b,t,(0,0,W,H*.6),n=14,a=70,seed=5,col=(255,240,200))
    elif sid==3:
        glow(b,X(.68),Y(.27),32,(255,70,50),90,t,fl=.25,seed=3); glow(b,X(.52),Y(.62),70,(180,210,255),70,t,fl=.3,seed=5)
        sweep(b,t,(X(.42),Y(.50),X(.62),Y(.74)),per=4,a=40)
        shimmer(b,t,(X(.50),Y(.12),X(.95),Y(.40)),col=(255,255,245),a=90,n=22,seed=6); motes(b,t,(0,0,W,H*.8),n=16,a=85,seed=7)
    elif sid==4:
        glow(b,X(.5),Y(.40),170,(190,215,255),52,t,fl=.2,seed=6); sweep(b,t,(X(.365),Y(.04),X(.635),Y(.85)),per=3.4,a=55)
        glow(b,X(.81),Y(.12),36,(255,70,50),90,t,fl=.3,seed=8); motes(b,t,(0,0,W,H*.9),n=14,a=70,seed=9,col=(255,250,235))
        shimmer(b,t,(X(.04),Y(.14),X(.30),Y(.30)),col=(255,255,245),a=80,n=14,seed=10)
    elif sid==5:
        flicker_lights(b,t,[(.26,.07,55),(.16,.13,45),(.38,.17,45),(.61,.13,50),(.77,.10,50),(.67,.24,40),(.79,.22,36)])
        bt=(t*1.25)%1.0; glow(b,X(.70),Y(.455),30,(255,160,30),int(220*(1 if bt<.4 else .1)),t,fl=0)
        motes(b,t,(0,Y(.05),W,Y(.75)),n=22,a=70,seed=11,col=(255,250,235),spd=6)

CACHE={}
def base(sid):
    if sid not in CACHE: CACHE[sid]=Image.open(f'{VB}/big/S{sid:02d}.png').convert('RGB').resize((W,H),Image.LANCZOS)
    return CACHE[sid]
def frame_item(it,t):
    if it['kind']=='card':
        if 'c' not in CACHE: CACHE['c']=Image.open(f"{VB}/v7/cardpng/C{it['id']:02d}.png").convert('RGB').resize((W,H),Image.LANCZOS)
        return CACHE['c']
    b=base(it['id']).convert('RGBA'); fx(it['id'],t,b); return b.convert('RGB')
def make(n):
    T=T0+n/FPS; idx=max(i for i,it in enumerate(SEL) if it['start']<=T+1e-9); it=SEL[idx]; im=frame_item(it,T-it['start'])
    HW=5/FPS                                    # half-window of a 0.4 s crossfade between two consecutive scenes
    if it['kind']=='scene' and idx+1<len(SEL) and SEL[idx+1]['kind']=='scene' and T>=it['start']+it['dur']-HW:
        nx=SEL[idx+1]; a=(T-(it['start']+it['dur']-HW))/(2*HW); return Image.blend(im,frame_item(nx,T-nx['start']),min(1,a))
    if it['kind']=='scene' and idx>0 and SEL[idx-1]['kind']=='scene' and T<it['start']+HW: return im   # handled by previous item's window
    return im
def chunk(rng):
    a,b=rng; return [(n,make(n).tobytes()) for n in range(a,b)]
if __name__=='__main__':
    N=int(round((TEND-T0)*FPS)); pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',OUT+'/raw.mp4'],stdin=subprocess.PIPE)
    ch=[(i,min(N,i+25)) for i in range(0,N,25)]
    with Pool(4) as p:
        for res in p.imap(chunk,ch):
            for n,by in res: pr.stdin.write(by)
    pr.stdin.close(); pr.wait(); print('frames',N,'dur',N/FPS,'T0',T0)
