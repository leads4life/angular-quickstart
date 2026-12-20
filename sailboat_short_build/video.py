import math, random, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from multiprocessing import Pool
IN='/tmp/claude-0/s/650815323670/scratchpad/short_in/sailboat_short_claude_handoff/images/'; OUT='/tmp/claude-0/s/650815323670/scratchpad/short_out/'
W,H,FPS=1080,1920,30
FILES=["01_L1_day1_golden_hour_coffee","02_L2_day3_galley_groceries","03_L3_dock_shower_commute","04_L4_damp_towels_cabin","05_L5_2am_creaking_bunk","06_L6_dock_neighbors_coffee","07_L7_lantern_chart_minimalist","08_L8_land_living_room","09_endcard_twilight_harbor"]
DUR=[6,7,7,7,8,7,7,8,4]
def sp(t,p,ph=0): return math.sin(2*math.pi*t/p+ph)

def paste_patch(base, patch, x, y):
    base.alpha_composite(patch, (int(x), int(y)))

def glow(base,x,y,r,col,a,t,fl=.2,seed=0):
    f=1+fl*(.5*sp(t,.37,seed)+.3*sp(t,.91,seed*2)+.2*sp(t,.13,seed*3)); rr=r*f; m=int(rr*2.4)
    p=Image.new('RGBA',(m*2,m*2),(0,0,0,0)); ImageDraw.Draw(p).ellipse([m-rr,m-rr,m+rr,m+rr],fill=col+(int(min(255,a*f)),))
    p=p.filter(ImageFilter.GaussianBlur(rr*.55)); paste_patch(base,p,x-m,y-m)

def steam(base,x,y,t,n=5,size=34,seed=1):
    for i in range(n):
        u=(t*.28+i/n+seed*.07)%1.0; px=x+26*math.sin(u*5+i*1.7)+u*10; py=y-u*230; r=size*(.5+u*1.5)
        m=int(r*2); p=Image.new('RGBA',(m*2,m*2),(0,0,0,0)); ImageDraw.Draw(p).ellipse([m-r,m-r*1.2,m+r,m+r*1.2],fill=(255,255,255,int(70*math.sin(math.pi*u))))
        p=p.filter(ImageFilter.GaussianBlur(r*.5)); paste_patch(base,p,px-m,py-m)

def motes(base,t,box,n=22,col=(255,240,200),a=120,seed=2,spd=14,size=3):
    r=random.Random(seed); x0,y0,x1,y1=box; d=ImageDraw.Draw(base)
    for i in range(n):
        bx=r.uniform(x0,x1); by=r.uniform(y0,y1); ph=r.uniform(0,6.28); u=(t*spd*r.uniform(.5,1.4))
        x=x0+((bx-x0)+u*.6+14*math.sin(t*.8+ph))%(x1-x0); y=y0+((by-y0)-u)%(y1-y0); al=int(a*(.4+.6*abs(math.sin(t*1.1+ph))))
        s=size*r.uniform(.6,1.6); d.ellipse([x-s,y-s,x+s,y+s],fill=col+(al,))

def shimmer(base,t,box,col=(255,230,170),n=34,a=150,seed=4):
    r=random.Random(seed); x0,y0,x1,y1=box; d=ImageDraw.Draw(base)
    for i in range(n):
        ph=r.uniform(0,6.28); bx=r.uniform(x0,x1); by=r.uniform(y0,y1); L=r.uniform(24,80)
        al=int(a*max(0,math.sin(t*r.uniform(.8,2.0)+ph))**2)
        if al>8: x=bx+10*sp(t,3.1,ph); d.line([(x,by),(x+L,by)],fill=col+(al,),width=3)

def rain_in(base,t,mask,box,n=130,seed=5,a=150,speed=900,ln=46,slant=.25):
    x0,y0,x1,y1=box; w=int(x1-x0); h=int(y1-y0); lay=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(lay); r=random.Random(seed)
    for i in range(n):
        px=r.uniform(0,w+60); py=r.uniform(0,h); v=speed*r.uniform(.7,1.3); y=(py+v*t)%(h+60)-30; x=px-slant*v*t%(w+60)
        d.line([(x,y),(x-ln*slant,y+ln)],fill=(205,222,245,a),width=2)
    lay.putalpha(Image.composite(lay.getchannel('A'),Image.new('L',(w,h),0),mask)); base.alpha_composite(lay,(int(x0),int(y0)))

def rect_mask(w,h): return Image.new('L',(w,h),255)
def ell_mask(w,h): m=Image.new('L',(w,h),0); ImageDraw.Draw(m).ellipse([2,2,w-2,h-2],fill=255); return m

def overlay(i,t,base):
    X=lambda f: f*W; Y=lambda f: f*H
    if i==0:
        shimmer(base,t,(X(.50),Y(.26),X(1.0),Y(.46)),seed=1); steam(base,X(.63),Y(.575),t,seed=1,size=26); motes(base,t,(0,0,W,Y(.6)),n=14,a=100,col=(255,225,170),seed=7)
        glow(base,X(.85),Y(.12),220,(255,200,120),38,t,fl=.15)
    elif i==1:
        steam(base,X(.12),Y(.58),t,size=30,seed=3); glow(base,X(.55),Y(.02),240,(255,240,210),48,t,fl=.12,seed=2); motes(base,t,(0,0,W,Y(.8)),n=18,a=90,seed=8)
        glow(base,X(.5),Y(.20),160,(255,205,140),34,t,fl=.18,seed=4)
    elif i==2:
        glow(base,X(.80),Y(.47),130,(255,196,110),110,t,fl=.35,seed=3); glow(base,X(.95),Y(.33),90,(255,196,110),80,t,fl=.35,seed=5)
        motes(base,t,(0,Y(.2),W,Y(.9)),n=16,col=(200,215,255),a=70,seed=9); shimmer(base,t,(0,Y(.66),X(.45),Y(.70)),col=(200,220,255),a=70,seed=3,n=10)
    elif i==3:
        steam(base,X(.94),Y(.575),t,size=22,seed=2); motes(base,t,(0,0,W,Y(.8)),n=24,a=80,seed=10,col=(255,245,215)); glow(base,X(.12),Y(.12),170,(255,230,180),35,t,fl=.1)
    elif i==4:
        hx0,hy0,hx1,hy1=int(X(.37)),0,int(X(1.0)),int(Y(.11)); rain_in(base,t,rect_mask(hx1-hx0,hy1-hy0),(hx0,hy0,hx1,hy1),n=150,seed=6,a=170,speed=780,ln=34,slant=.2)
        lt=t%4.3; 
        if lt<.18: base.alpha_composite(Image.new('RGBA',(W,H),(200,215,255,int(34*(1-lt/.18)))))
        glow(base,X(.78),Y(.12),90,(255,205,130),40,t,fl=.25,seed=6); motes(base,t,(0,Y(.15),W,Y(.9)),n=10,a=50,seed=11,col=(190,205,240),spd=6)
    elif i==5:
        glow(base,X(.96),Y(.48),120,(255,196,110),100,t,fl=.3,seed=7); steam(base,X(.43),Y(.575),t,size=22,seed=5,n=4)
        shimmer(base,t,(X(.0),Y(.36),X(.7),Y(.45)),col=(255,200,150),a=90,seed=9,n=14); motes(base,t,(0,0,W,Y(.8)),n=12,a=70,seed=12,col=(255,225,185))
    elif i==6:
        glow(base,X(.23),Y(.28),160,(255,190,100),120,t,fl=.4,seed=8)
        pw,ph=int(X(.34)),int(Y(.20)); px0,py0=int(X(.60)),int(Y(.205)); rain_in(base,t,ell_mask(pw,ph),(px0,py0,px0+pw,py0+ph),n=70,seed=13,a=150,speed=520,ln=22,slant=.15)
        steam(base,X(.59),Y(.575),t,size=22,seed=4,n=4); motes(base,t,(0,Y(.1),W,Y(.9)),n=12,a=60,seed=14,col=(255,230,190),spd=8)
    elif i==7:
        motes(base,t,(X(.58),Y(.12),X(.98),Y(.5)),n=9,a=85,seed=15,col=(255,248,225),spd=5,size=2.5)
    else:
        shimmer(base,t,(0,Y(.76),W,Y(.99)),col=(210,225,255),a=120,n=60,seed=16); glow(base,X(.46),Y(.70),70,(255,200,120),70,t,fl=.2,seed=9); glow(base,X(.94),Y(.66),80,(255,200,120),80,t,fl=.3,seed=10)

def render(i):
    img=Image.open(IN+FILES[i]+'.png').convert('RGB').resize((W,H),Image.LANCZOS); n=int(round(DUR[i]*FPS))
    out=f"{OUT}clip{i}.mp4"
    pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for f in range(n):
        b=img.convert('RGBA'); overlay(i,f/FPS,b); pr.stdin.write(b.convert('RGB').tobytes())
    pr.stdin.close(); pr.wait(); print('clip',i,flush=True); return out
if __name__=='__main__':
    with Pool(4) as p: p.map(render,range(9),chunksize=1)
