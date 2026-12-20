# "Bring the stills to life" test: ambient animation over the real images. system python3 -I
import math, random, json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from multiprocessing import Pool
VB='/tmp/claude-0/s/650815323670/scratchpad/vb'; OUT=VB+'/v20'; W,H,FPS=1280,720,25
tl=json.load(open(VB+'/v7/timeline_v7.json'))
SEL=tl                                       # full timeline: S1..S58 incl. level cards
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


def bx(a,b,c,d): return (X(a),Y(b),X(c),Y(d))
def twinkle(b,t,x,y,r=15,seed=0,per=2.4):
    u=((t+seed*.71)%per)/per
    if u<.3:
        s=math.sin(math.pi*u/.3); d=ImageDraw.Draw(b); L=r*s
        d.line([(x-L,y),(x+L,y)],fill=(255,255,245,int(230*s)),width=2); d.line([(x,y-L),(x,y+L)],fill=(255,255,245,int(230*s)),width=2); glow(b,x,y,r*.7,(255,255,240),int(120*s),t,fl=0)
def sweat(b,t,x,y,seed=0): drip(b,t,x,y,fall=30,per=2.9,seed=seed,col=(215,232,246))
def smoke(b,t,x,y,col=(150,158,168),n=5,size=22,seed=1):
    for i in range(n):
        u=(t*.3+i/n+seed*.07)%1.0; px=x+u*90+8*math.sin(u*6+i); py=y-u*70; r=size*(.5+u*1.6); m=int(r*2)
        p=Image.new('RGBA',(m*2,m*2),(0,0,0,0)); ImageDraw.Draw(p).ellipse([m-r,m-r,m+r,m+r],fill=col+(int(120*math.sin(math.pi*u)),)); paste(b,p.filter(ImageFilter.GaussianBlur(r*.5)),px-m,py-m)
def steam(b,t,x,y,n=4,size=22,seed=1):
    for i in range(n):
        u=(t*.28+i/n+seed*.07)%1.0; px=x+16*math.sin(u*5+i*1.7); py=y-u*130; r=size*(.5+u*1.4); m=int(r*2)
        p=Image.new('RGBA',(m*2,m*2),(0,0,0,0)); ImageDraw.Draw(p).ellipse([m-r,m-r*1.2,m+r,m+r*1.2],fill=(255,255,255,int(70*math.sin(math.pi*u)))); paste(b,p.filter(ImageFilter.GaussianBlur(r*.5)),px-m,py-m)
def birds(b,t,box,n=3,seed=1,spd=55):
    r=random.Random(seed); x0,y0,x1,y1=box; d=ImageDraw.Draw(b)
    for i in range(n):
        bx_=r.uniform(x0,x1); by=r.uniform(y0,y1); x=x0+(bx_-x0-spd*t*r.uniform(.8,1.2))%(x1-x0); y=by+8*math.sin(t*1.1+i); fl=6*math.sin(t*9+i*2)
        d.line([(x-13,y+fl*.8),(x,y),(x+13,y+fl*.8)],fill=(40,36,44,220),width=3)
def fan(b,t,x,y,r):
    lay=Image.new('RGBA',(int(r*2.6),int(r*2.6)),(0,0,0,0)); d=ImageDraw.Draw(lay); c=r*1.3; a0=t*22
    for k in range(4): a=a0+k*math.pi/2; d.polygon([(c,c),(c+r*math.cos(a-.35),c+r*math.sin(a-.35)),(c+r*math.cos(a+.35),c+r*math.sin(a+.35))],fill=(205,205,200,95))
    paste(b,lay.filter(ImageFilter.GaussianBlur(2)),x-c,y-c)
def spark(b,t,x,y):
    rr=random.Random(int(t*30)); on=rr.random()>.25
    glow(b,x,y,34,(190,225,255),int(190 if on else 70),t,fl=0)
    if on:
        d=ImageDraw.Draw(b)
        for _ in range(6):
            a=rr.uniform(0,6.28); L=rr.uniform(25,80); pts=[(x,y)]
            for k in range(1,4): pts.append((x+math.cos(a+rr.uniform(-.5,.5))*L*k/3,y+math.sin(a+rr.uniform(-.5,.5))*L*k/3))
            d.line(pts,fill=(225,240,255,230),width=2)
def stream(b,t,p0,p1,w=6,curve=1.8):
    d=ImageDraw.Draw(b); pts=[]
    for k in range(22):
        u=k/21; pts.append((p0[0]+(p1[0]-p0[0])*u**.8,p0[1]+(p1[1]-p0[1])*u**curve))
    d.line(pts,fill=(215,235,250,150),width=w)
    for k in range(10):
        u=((t*1.6+k/10)%1.0); i=min(20,int(u*21)); d.ellipse([pts[i][0]-w*.6,pts[i][1]-w*.6,pts[i][0]+w*.6,pts[i][1]+w*.6],fill=(255,255,255,220))
def lightning(b,t,times,pts):
    for ft in times:
        u=t-ft
        if 0<=u<.25:
            k=1-u/.25
            for px,py in pts: glow(b,X(px),Y(py),90,(200,220,255),int(170*k),t,fl=0)
            b.alpha_composite(Image.new('RGBA',(W,H),(190,210,255,int(30*k))))
def sunwater(b,t,box,seed=1,n=36,a=120,col=(255,255,245),tw=3):
    shimmer(b,t,box,col=col,n=n,a=a,seed=seed)
    r=random.Random(seed+50)
    for k in range(tw): twinkle(b,t,r.uniform(box[0],box[2]),r.uniform(box[1],box[3]),r=11,seed=k*1.3+seed,per=2.8)

def fx(sid,t,b):
    if sid==1:
        rain(b,t,n=140,a=60,speed=1000,ln=46,slant=.3); lightning(b,t,(1.4,1.55,5.0),((.16,.19),(.77,.08),(.64,.185),(.045,.07)))
        glow(b,X(.47),Y(.235),26,(255,250,220),170,t,fl=.25,seed=1); glow(b,X(.60),Y(.42),90,(255,235,170),22,t,fl=.3,seed=2)
        shimmer(b,t,bx(.06,.66,.94,.98),col=(190,215,240),a=110,seed=1); ripples(b,t,X(.53),Y(.87),n=3,maxr=110,seed=0); ripples(b,t,X(.45),Y(.92),n=2,maxr=70,seed=.7,per=2.1); droplets(b,t,X(.55),Y(.8),seed=3)
        for dx,dy,s in ((.075,.50,0),(.80,.36,.9),(.835,.60,1.7),(.66,.60,.4),(.43,.85,0)): drip(b,t,X(dx),Y(dy),seed=s)
    elif sid==2:
        shimmer(b,t,bx(.10,.50,.95,.96),col=(190,215,240),a=120,seed=2); ripples(b,t,X(.46),Y(.58),n=3,maxr=130,seed=0,per=2.0); ripples(b,t,X(.62),Y(.80),n=2,maxr=90,seed=.9,per=2.4)
        glow(b,X(.50),Y(.04),200,(255,235,170),55,t,fl=.25,seed=2); glow(b,X(.46),Y(.36),22,(255,60,50),150,t,fl=.7,seed=4)
        for dx,dy,s in ((.78,.30,0),(.20,.22,1.1),(.90,.40,.6)): drip(b,t,X(dx),Y(dy),seed=s)
        motes(b,t,(0,0,W,H*.6),n=14,a=70,seed=5)
    elif sid==3:
        glow(b,X(.72),Y(.25),30,(255,70,50),90,t,fl=.25,seed=3); glow(b,X(.52),Y(.62),70,(180,210,255),70,t,fl=.3,seed=5)
        sweep(b,t,bx(.42,.50,.62,.74),per=4,a=40); shimmer(b,t,bx(.50,.12,.95,.40),col=(255,255,245),a=90,n=22,seed=6); motes(b,t,(0,0,W,H*.8),n=16,a=85,seed=7)
    elif sid==4:
        glow(b,X(.5),Y(.40),170,(190,215,255),52,t,fl=.2,seed=6); sweep(b,t,bx(.365,.04,.635,.85),per=3.4,a=55); glow(b,X(.84),Y(.20),36,(255,70,50),90,t,fl=.3,seed=8)
        motes(b,t,(0,0,W,H*.9),n=14,a=70,seed=9,col=(255,250,235)); shimmer(b,t,bx(.04,.14,.30,.30),col=(255,255,245),a=80,n=14,seed=10)
    elif sid==5:
        flicker_lights(b,t,[(.26,.07,55),(.16,.13,45),(.38,.17,45),(.61,.13,50),(.77,.10,50),(.67,.24,40),(.79,.22,36)])
        bt=(t*1.25)%1.0; glow(b,X(.70),Y(.455),30,(255,160,30),int(220*(1 if bt<.4 else .1)),t,fl=0); motes(b,t,(0,Y(.05),W,Y(.75)),n=22,a=70,seed=11,col=(255,250,235),spd=6)
    elif sid==6:
        sunwater(b,t,bx(.55,.30,1.0,.98),seed=6,n=60,a=130,tw=5); motes(b,t,(0,0,W,H*.7),n=14,a=70,seed=61,col=(255,250,235)); ripples(b,t,X(.88),Y(.90),n=2,maxr=70,seed=.4,per=2.2)
    elif sid==7:
        twinkle(b,t,X(.40),Y(.80),r=22,seed=1); twinkle(b,t,X(.80),Y(.82),r=16,seed=2.2,per=3.1); twinkle(b,t,X(.20),Y(.40),r=16,seed=.5,per=3.4)
        sweep(b,t,bx(.15,.25,.50,.65),per=5,a=28); motes(b,t,(0,0,W,H),n=12,a=60,seed=7,col=(255,255,245),spd=5)
    elif sid==8:
        sunwater(b,t,bx(.02,.45,.12,.85),seed=8,n=12,a=100,tw=1); sunwater(b,t,bx(.36,.40,.46,.85),seed=9,n=12,a=100,tw=1); glow(b,X(.80),Y(.04),160,(255,245,215),45,t,fl=.25,seed=8); motes(b,t,(0,0,W,H),n=14,a=70,seed=81)
    elif sid==9:
        glow(b,X(.84),Y(.18),46,(255,205,120),130,t,fl=.3,seed=9); glow(b,X(.52),Y(.47),22,(255,205,120),90,t,fl=.4,seed=10)
        shimmer(b,t,bx(.0,.40,.55,.65),col=(160,190,235),a=100,seed=9,n=26); motes(b,t,bx(.6,.05,1.0,.5),n=14,a=100,seed=91,col=(255,235,180),spd=4,size=1.8)
    elif sid==10:
        sunwater(b,t,bx(.0,.45,.98,.72),seed=10,n=60,a=125,col=(255,215,150),tw=4); glow(b,X(.06),Y(.58),24,(255,205,120),110,t,fl=.3,seed=10); glow(b,X(.62),Y(.30),200,(255,200,130),26,t,fl=.15,seed=11)
        motes(b,t,(0,0,W,H*.6),n=12,a=80,seed=101,col=(255,225,170))
    elif sid==11:
        birds(b,t,bx(.30,.10,1.0,.42),n=4,seed=11); glow(b,X(.72),Y(.40),230,(255,200,110),34,t,fl=.2,seed=11); sunwater(b,t,bx(.0,.42,.45,.60),seed=11,n=24,a=110,col=(255,225,170),tw=3); motes(b,t,(0,0,W,H*.8),n=14,a=80,seed=111,col=(255,225,170))
    elif sid==12:
        fan(b,t,X(.30),Y(.36),30); glow(b,X(.59),Y(.17),60,(255,225,150),95,t,fl=.18,seed=12); glow(b,X(.70),Y(.31),14,(120,255,150),90,t,fl=.5,seed=13)
        motes(b,t,bx(.30,.25,.95,.7),n=14,a=70,seed=121,col=(255,235,190),spd=-6); b.alpha_composite(Image.new('RGBA',(W,H),(255,150,60,int(12+8*sp(t,3.2)))))
    elif sid==13:
        glow(b,X(.43),Y(.04),70,(255,235,170),100,t,fl=.2,seed=14); drip(b,t,X(.82),Y(.62),fall=40,seed=1.1); motes(b,t,(0,0,W,H*.8),n=14,a=70,seed=131); sweat(b,t,X(.50),Y(.30),seed=.3)
    elif sid==14:
        for k,(lx,ly,r,s) in enumerate(((.37,.08,70,1),(.68,.03,70,2),(.53,.20,40,3),(.60,.24,30,4),(.45,.27,26,5))): glow(b,X(lx),Y(ly),r,(255,210,130),110,t,fl=.25,seed=s)
        glow(b,X(.50),Y(.34),20,(255,245,220),130,t,fl=.2,seed=6)
        for k in range(10):                                  # moths and bugs orbiting the lamps
            lx,ly=((.37,.08),(.68,.03))[k%2]; a=t*(2+k*.3)+k; d=ImageDraw.Draw(b); px=X(lx)+math.cos(a)*(18+k*3); py=Y(ly)+math.sin(a*1.3)*(10+k*2)+14; d.ellipse([px-1.6,py-1.6,px+1.6,py+1.6],fill=(255,240,200,200))
        motes(b,t,bx(.2,.1,.95,.6),n=12,a=80,seed=141,col=(255,235,160),spd=3,size=1.8); shimmer(b,t,bx(.62,.60,.95,.80),col=(255,210,140),a=60,n=10,seed=14)
    elif sid==15:
        sunwater(b,t,bx(.45,.55,1.0,.98),seed=15,n=50,a=125,tw=4); sunwater(b,t,bx(.0,.15,.5,.35),seed=16,n=16,a=90,tw=1); motes(b,t,(0,0,W,H*.7),n=12,a=70,seed=151,col=(255,250,235))
    elif sid==16:
        sunwater(b,t,bx(.65,.25,1.0,.60),seed=17,n=36,a=120,tw=3); motes(b,t,(0,0,W,H*.8),n=12,a=70,seed=161,col=(255,250,235)); sweat(b,t,X(.47),Y(.30),seed=.5)
    elif sid==17:
        stream(b,t,(X(.525),Y(.645)),(X(.575),Y(.90)),w=7); ripples(b,t,X(.58),Y(.92),n=3,maxr=70,seed=0,per=1.4); droplets(b,t,X(.57),Y(.9),per=.9,n=8,seed=5)
        sunwater(b,t,bx(.0,.0,.40,.35),seed=18,n=16,a=90,tw=1); sweat(b,t,X(.80),Y(.34),seed=.2); motes(b,t,(0,0,W,H*.7),n=10,a=60,seed=171,col=(255,250,235))
    elif sid==18:
        sunwater(b,t,bx(.70,.50,1.0,.95),seed=19,n=40,a=120,tw=3); sweat(b,t,X(.74),Y(.27),seed=.4); motes(b,t,(0,0,W,H*.7),n=12,a=70,seed=181,col=(255,250,235))
    elif sid==19:
        stream(b,t,(X(.70),Y(.74)),(X(.87),Y(.87)),w=7,curve=1.4); ripples(b,t,X(.88),Y(.89),n=3,maxr=80,seed=0,per=1.4); droplets(b,t,X(.86),Y(.86),per=.9,n=10,seed=7)
        sunwater(b,t,bx(.65,.55,1.0,.98),seed=20,n=40,a=120,tw=3); sweat(b,t,X(.46),Y(.26),seed=.3)
    elif sid==20:
        sweat(b,t,X(.40),Y(.14),seed=0); sweat(b,t,X(.49),Y(.18),seed=1.2); drip(b,t,X(.80),Y(.57),fall=34,seed=.7); twinkle(b,t,X(.78),Y(.22),r=10,seed=2); motes(b,t,(0,0,W,H*.8),n=10,a=60,seed=201,col=(255,250,235))
    elif sid==21:
        smoke(b,t,X(.73),Y(.78),col=(120,160,200),n=6,size=22); sunwater(b,t,bx(.15,.65,1.0,.98),seed=21,n=40,a=120,tw=3); ripples(b,t,X(.81),Y(.92),n=3,maxr=80,seed=.2,per=1.5); motes(b,t,(0,0,W,H*.7),n=10,a=60,seed=211,col=(255,250,235))
    elif sid==22:
        sunwater(b,t,bx(.55,.02,1.0,.30),seed=22,n=16,a=90,tw=1); sunwater(b,t,bx(.0,.10,.35,.30),seed=23,n=12,a=90,tw=1); glow(b,X(.23),Y(.51),30,(255,255,230),70,t,fl=.3,seed=22); sweat(b,t,X(.62),Y(.24),seed=.3); motes(b,t,(0,0,W,H*.7),n=10,a=60,seed=221,col=(255,250,235))
    elif sid==23:
        spark(b,t,X(.825),Y(.47)); glow(b,X(.40),Y(.04),70,(255,235,170),70,t,fl=.2,seed=23); sweat(b,t,X(.58),Y(.26),seed=.2); sweat(b,t,X(.50),Y(.30),seed=1.4); motes(b,t,(0,0,W,H*.8),n=10,a=60,seed=231,col=(255,240,200))
    elif sid==24:
        glow(b,X(.52),Y(.36),70,(255,245,200),90,t,fl=.3,seed=24); sunwater(b,t,bx(.55,.55,1.0,.98),seed=25,n=36,a=110,col=(190,215,255),tw=3); motes(b,t,(0,0,W,H*.8),n=12,a=60,seed=241,col=(200,215,255),spd=4)
    elif sid==25:
        drip(b,t,X(.50),Y(.12),fall=H*.52-Y(.12)+10,per=2.4,seed=0); ripples(b,t,X(.50),Y(.62),n=3,maxr=40,seed=.0,per=2.4); drip(b,t,X(.30),Y(.30),fall=35,seed=1.3); drip(b,t,X(.72),Y(.28),fall=35,seed=.8); motes(b,t,(0,0,W,H*.7),n=12,a=60,seed=251)
    elif sid==26:
        glow(b,X(.63),Y(.50),50,(255,190,100),110,t,fl=.4,seed=26); sweat(b,t,X(.60),Y(.25),seed=.5); twinkle(b,t,X(.70),Y(.20),r=10,seed=1); motes(b,t,(0,0,W,H*.8),n=12,a=60,seed=261,col=(255,235,190))
    elif sid==27:
        stream(b,t,(X(.86),Y(.52)),(X(.87),Y(.80)),w=7,curve=1.1); ripples(b,t,X(.87),Y(.88),n=3,maxr=50,seed=0,per=1.3); sweat(b,t,X(.45),Y(.30),seed=.3); twinkle(b,t,X(.60),Y(.12),r=10,seed=2); motes(b,t,(0,0,W,H*.8),n=10,a=60,seed=271,col=(255,240,200))
    elif sid==28:
        sunwater(b,t,bx(.65,.45,1.0,.95),seed=28,n=36,a=120,tw=3); sweat(b,t,X(.74),Y(.20),seed=.4); motes(b,t,(0,0,W,H*.7),n=10,a=60,seed=281,col=(255,250,235))
    elif sid==29:
        smoke(b,t,X(.44),Y(.62),col=(235,240,245),n=4,size=20,seed=3); glow(b,X(.52),Y(.15),50,(255,235,170),80,t,fl=.2,seed=29); twinkle(b,t,X(.22),Y(.12),r=10,seed=1); motes(b,t,(0,0,W,H*.8),n=10,a=60,seed=291,col=(255,240,200))
    elif sid==30:
        glow(b,X(.43),Y(.22),34,(255,255,210),80,t,fl=.35,seed=30); sunwater(b,t,bx(.72,.50,1.0,.95),seed=31,n=34,a=120,tw=3); motes(b,t,(0,0,W,H*.6),n=10,a=60,seed=301,col=(255,250,235))
    elif sid==31:
        sunwater(b,t,bx(.55,.03,1.0,.40),seed=32,n=26,a=110,tw=2); sweat(b,t,X(.58),Y(.33),seed=.5); motes(b,t,(0,0,W,H*.7),n=10,a=60,seed=311,col=(255,250,235))
    elif sid==32:
        sunwater(b,t,bx(.75,.02,1.0,.30),seed=33,n=14,a=100,tw=1); sweep(b,t,bx(.30,.08,.82,.90),per=6,a=26); motes(b,t,(0,0,W,H*.8),n=12,a=70,seed=321,col=(255,255,245),spd=5)
    elif sid==33:
        glow(b,X(.55),Y(.12),60,(255,235,170),80,t,fl=.2,seed=33); glow(b,X(.50),Y(.74),30,(190,215,255),80,t,fl=.3,seed=34); twinkle(b,t,X(.34),Y(.28),r=10,seed=1); twinkle(b,t,X(.90),Y(.14),r=12,seed=2); motes(b,t,(0,0,W,H*.8),n=12,a=60,seed=331,col=(255,240,200))
    elif sid==34:
        for k,(dx,dy) in enumerate(((.38,.78),(.45,.80),(.55,.82),(.50,.77))): drip(b,t,X(dx),Y(dy),fall=Y(.12),per=1.5,seed=k*.37)
        ripples(b,t,X(.45),Y(.90),n=2,maxr=60,seed=0,per=1.5); ripples(b,t,X(.57),Y(.92),n=2,maxr=60,seed=.5,per=1.7); sunwater(b,t,bx(.25,.74,.75,.97),seed=34,n=24,a=110,tw=2); motes(b,t,(0,0,W,H*.7),n=10,a=60,seed=341,col=(255,250,235))
    elif sid==35:
        for k in range(5): twinkle(b,t,X(.45+.06*k),Y(.18+.04*(k%3)),r=9,seed=k*.9,per=2.6)
        twinkle(b,t,X(.54),Y(.22),r=16,seed=.7,per=3.0); drip(b,t,X(.55),Y(.45),fall=Y(.1),seed=0); sweat(b,t,X(.43),Y(.47),seed=.4); motes(b,t,(0,0,W,H*.8),n=10,a=60,seed=351,col=(255,250,235))
    elif sid==36:
        twinkle(b,t,X(.66),Y(.30),r=18,seed=1); twinkle(b,t,X(.88),Y(.55),r=16,seed=2.1); twinkle(b,t,X(.75),Y(.20),r=12,seed=.6,per=3.2)
        glow(b,X(.60),Y(.75),60,(255,60,50),int(70+40*sp(t,1.6)),t,fl=.2,seed=36); sweep(b,t,bx(.1,.1,.85,.9),per=6,a=22); motes(b,t,(0,0,W,H),n=14,a=70,seed=361,col=(255,240,200),spd=5)
    elif sid==37:
        glow(b,X(.40),Y(.53),24,(190,215,255),70,t,fl=.3,seed=37); motes(b,t,bx(0,.3,1,.95),n=26,a=80,seed=371,col=(230,210,170),spd=8,size=1.8); twinkle(b,t,X(.58),Y(.28),r=12,seed=1); twinkle(b,t,X(.80),Y(.18),r=10,seed=2.4)
    elif sid==38:
        rain(b,t,n=190,a=75,speed=1200,ln=52,slant=.35); lightning(b,t,(2.2,2.4,7.5,11.0),((.5,.12),(.7,.14),(.9,.12)))
        sunwater(b,t,bx(.40,.60,1.0,.98),seed=38,n=44,a=130,col=(230,240,255),tw=0); ripples(b,t,X(.60),Y(.88),n=3,maxr=80,seed=.2,per=1.4); droplets(b,t,X(.60),Y(.80),per=.9,n=10,seed=9)
        droplets(b,t,X(.83),Y(.80),per=1.1,n=8,seed=11)
    elif sid==39:
        rain(b,t,n=140,a=60,speed=900,ln=40,slant=.25); glow(b,X(.36),Y(.44),22,(255,250,220),150,t,fl=.25,seed=1); glow(b,X(.21),Y(.82),44,(255,60,40),int(80+80*max(0,sp(t,1.1))),t,fl=.1,seed=2)
        glow(b,X(.08),Y(.72),50,(255,200,110),90,t,fl=.3,seed=3); sunwater(b,t,bx(.0,.42,1.0,.78),seed=39,n=30,a=100,col=(150,190,220),tw=0); ripples(b,t,X(.50),Y(.70),n=2,maxr=90,seed=.3,per=2.0)
    elif sid==40:
        rain(b,t,n=170,a=75,speed=1300,ln=52,slant=.3); lightning(b,t,(2.0,6.4,11.0),((.4,.15),(.7,.1))); sunwater(b,t,bx(.0,.55,1.0,.95),seed=40,n=44,a=120,col=(235,242,250),tw=0)
        ripples(b,t,X(.83),Y(.68),n=3,maxr=90,seed=.2,per=1.2); droplets(b,t,X(.83),Y(.66),per=.8,n=9,seed=5)
    elif sid==41:
        glow(b,X(.65),Y(.40),120,(255,60,60),int(60+50*max(0,sp(t,.7))),t,fl=.1,seed=4); motes(b,t,bx(.1,.55,.9,.92),n=22,a=120,seed=41,col=(180,205,235),spd=-22,size=2.8)
        ripples(b,t,X(.5),Y(.52),n=2,maxr=120,seed=0,per=2.2)
    elif sid==42:
        sunwater(b,t,bx(.0,.68,1.0,.98),seed=42,n=36,a=100,col=(150,190,220),tw=0); ripples(b,t,X(.72),Y(.90),n=3,maxr=90,seed=0,per=1.6); glow(b,X(.73),Y(.41),24,(255,250,220),150,t,fl=.25,seed=5)
        drip(b,t,X(.20),Y(.30),fall=Y(.2),seed=.3); motes(b,t,(0,0,W,H*.6),n=10,a=60,seed=421,col=(255,235,190))
    elif sid==43:
        for k,(lx,ly) in enumerate(((.22,.35),(.56,.35),(.45,.61))): glow(b,X(lx),Y(ly),40,(255,50,40),int(60+70*max(0,sp(t,.9,k*1.3))),t,fl=.1,seed=k)
        spark(b,t,X(.50),Y(.57)); glow(b,X(.5),Y(.0),130,(255,240,200),40,t,fl=.3,seed=6); sweep(b,t,bx(.15,.15,.85,.85),per=5,a=22)
    elif sid==59:
        rain(b,t,n=150,a=70,speed=1100,ln=44,slant=.25); glow(b,X(.65),Y(.62),60,(255,200,100),130,t,fl=.4,seed=7); glow(b,X(.65),Y(.72),150,(255,190,90),32,t,fl=.3,seed=8)
    elif sid==60:
        glow(b,X(.35),Y(.50),170,(255,190,110),36,t,fl=.25,seed=9); sweep(b,t,bx(.15,.15,.55,.85),per=4.5,a=40); twinkle(b,t,X(.20),Y(.30),r=14,seed=1); motes(b,t,(0,0,W,H),n=14,a=70,seed=601,col=(255,235,190),spd=4)
    elif sid==44:
        sunwater(b,t,bx(.0,.52,1.0,.98),seed=44,n=36,a=110,col=(235,240,248),tw=3); birds(b,t,bx(.0,.04,1.0,.28),n=3,seed=44); ripples(b,t,X(.5),Y(.80),n=2,maxr=80,seed=.2,per=2.4); motes(b,t,(0,0,W,H*.5),n=10,a=50,seed=441,col=(255,255,245),spd=4)
    elif sid==45:
        sunwater(b,t,bx(.5,.52,1.0,.68),seed=45,n=20,a=100,col=(235,240,248),tw=2); motes(b,t,(0,0,W,H*.6),n=10,a=50,seed=451,col=(255,255,245),spd=4)
    elif sid==46:
        glow(b,X(.13),Y(.12),50,(255,230,160),120,t,fl=.25,seed=10); glow(b,X(.79),Y(.75),38,(150,200,255),70,t,fl=.3,seed=11); glow(b,X(.80),Y(.25),110,(255,170,110),50,t,fl=.2,seed=12)
        twinkle(b,t,X(.40),Y(.82),r=12,seed=1); motes(b,t,(0,0,W,H*.8),n=14,a=70,seed=461,col=(255,230,180),spd=4)
    elif sid==47:
        glow(b,X(.5),Y(.38),120,(120,255,190),int(45+25*sp(t,1.8)),t,fl=.15,seed=13); sweep(b,t,bx(.05,.1,.95,.5),per=6,a=26); motes(b,t,(0,0,W,H),n=12,a=60,seed=471,col=(255,235,190),spd=4)
    elif sid==48:
        sweep(b,t,bx(.05,.1,.95,.85),per=6,a=24); twinkle(b,t,X(.88),Y(.30),r=14,seed=1); glow(b,X(.5),Y(.92),150,(255,215,120),int(35+20*sp(t,2.0)),t,fl=.1,seed=14); motes(b,t,(0,0,W,H),n=12,a=60,seed=481,col=(255,235,190),spd=4)
    elif sid==49:
        glow(b,X(.58),Y(.66),90,(255,60,50),int(50+40*sp(t,1.3)),t,fl=.1,seed=15); sweep(b,t,bx(.3,.15,.95,.85),per=6,a=22); motes(b,t,(0,0,W,H),n=12,a=60,seed=491,col=(255,235,190),spd=4)
    elif sid==50:
        steam(b,t,X(.82),Y(.53),n=4,size=20,seed=2); sweep(b,t,bx(.1,.1,.9,.9),per=7,a=14); motes(b,t,(0,0,W,H),n=12,a=50,seed=501,col=(255,255,245),spd=4)
    elif sid==51:
        glow(b,X(.5),Y(.80),90,(60,140,255),int(45+35*sp(t,1.5)),t,fl=.1,seed=16); sweep(b,t,bx(.34,.08,.66,.95),per=4.2,a=40); motes(b,t,(0,0,W,H),n=10,a=50,seed=511,col=(255,235,190),spd=4)
    elif sid==52:
        sunwater(b,t,bx(.0,.62,1.0,.82),seed=52,n=40,a=120,col=(255,205,150),tw=4); glow(b,X(.45),Y(.30),220,(255,190,120),30,t,fl=.2,seed=17); motes(b,t,(0,0,W,H*.7),n=12,a=70,seed=521,col=(255,225,170),spd=4)
    elif sid==53:
        for k,(lx,ly) in enumerate(((.74,.19),(.80,.52),(.71,.83))): glow(b,X(lx),Y(ly),70,(255,215,100),int(55+40*max(0,sp(t,1.6,k*1.1))),t,fl=.1,seed=k)
        twinkle(b,t,X(.74),Y(.14),r=12,seed=1); twinkle(b,t,X(.82),Y(.48),r=12,seed=2.2); motes(b,t,(0,0,W,H),n=14,a=70,seed=531,col=(255,225,170),spd=4)
    elif sid==54:
        glow(b,X(.25),Y(.40),70,(60,200,230),int(35+30*sp(t,1.7)),t,fl=.1,seed=18); sweep(b,t,bx(.05,.0,.60,.95),per=4.5,a=36); motes(b,t,(0,0,W,H),n=10,a=50,seed=541,col=(255,235,190),spd=4)
    elif sid==55:
        sunwater(b,t,bx(.35,.52,.65,.98),seed=55,n=16,a=100,col=(255,255,255),tw=2); twinkle(b,t,X(.16),Y(.49),r=13,seed=1); sweep(b,t,bx(.02,.02,.32,.98),per=5,a=26); sweep(b,t,bx(.68,.02,.98,.98),per=6.5,a=26)
    elif sid==56:
        sunwater(b,t,bx(.0,.52,1.0,.98),seed=56,n=44,a=120,col=(255,255,245),tw=4); birds(b,t,bx(.0,.02,.5,.2),n=2,seed=56)
    elif sid==57:
        birds(b,t,bx(.0,.03,1.0,.22),n=4,seed=57); glow(b,X(.22),Y(.40),140,(255,215,130),50,t,fl=.15,seed=19); steam(b,t,X(.78),Y(.52),n=3,size=12,seed=3); sunwater(b,t,bx(.0,.82,1.0,.92),seed=57,n=20,a=100,col=(255,205,150),tw=3)
    elif sid==58:
        glow(b,X(.79),Y(.21),90,(255,60,50),int(70+45*sp(t,1.9)),t,fl=.1,seed=20); glow(b,X(.68),Y(.60),120,(190,215,255),int(40+25*sp(t,1.2)),t,fl=.2,seed=21); sweep(b,t,bx(.57,.30,.80,.90),per=4.0,a=40)
        for k,lx in enumerate((.15,.26,.38,.50)): glow(b,X(lx),Y(.55),30,(160,170,200),int(30+25*max(0,sp(t,2.3,k))),t,fl=.1,seed=30+k)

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
