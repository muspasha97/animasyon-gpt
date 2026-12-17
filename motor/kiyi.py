"""Original procedural coastline and gravity study. Render at 24 fps without assets."""
import math
import random
from PIL import Image, ImageDraw, ImageColor
from . import media

def mix(a,b,f):
    return tuple(round(x*(1-f)+y*f) for x,y in zip(a if isinstance(a,tuple) else ImageColor.getrgb(a),b if isinstance(b,tuple) else ImageColor.getrgb(b)))


def bounce(t):
    h,v,start=4.1,0,0
    while True:
        dt=(v+math.sqrt(v*v+2*9.81*h))/9.81
        if t<start+dt:
            u=t-start
            return max(0,h+v*u-4.905*u*u)
        start+=dt
        v=(9.81*dt-v)*.78
        if v<.16:
            return 0
        h=0


def paint(s,t):
    sky=s["sky"];night=sky=="night";rng=random.Random(160)
    top,horizon,sea,low,hill,ink,glow={
        "night":("#101631","#875577","#334466","#152a48","#403862","#151e38","#ffdd96"),
        "sunset":("#8d739f","#ffc480","#d68673","#576489","#a76a74","#402f4d","#ffefb1"),
        "day":("#4f9fc5","#fce7c9","#60c0c0","#227a8c","#97aab5","#233949","#fff6d9")
    }[sky]
    im=Image.new("RGB",(1280,720))
    d=ImageDraw.Draw(im)
    def rect(x,y,w,h,c,r=0):
        r=max(0,min(round(r),int(min(w,h)/2)-1))
        if r:d.rounded_rectangle((round(x),round(y),round(x+w),round(y+h)),r,c)
        else: d.rectangle((x,y,x+w,y+h),c)
    def ellipse(x,y,w,h,c):
        d.ellipse((x-w,y-h,x+w,y+h),c)
    def line(points,c,w=2):
        d.line(points,c,w)
    def poly(points,c):
        d.polygon(points,c)
    for y in range(720):
        line([(0,y),(1280,y)],mix(top,horizon,y/393) if y<394 else mix(sea,low,(y-394)/326),1)
    if night:
        for _ in range(130):
            ellipse(rng.randrange(1280),rng.randrange(290),1,1,glow)
    sy=222 if sky=="sunset" else 125
    for i in range(8,0,-1):
        ellipse(941,sy,63+i*6,63+i*6,mix(mix(top,horizon,sy/393),glow,.35-i*.04))
    ellipse(941,sy,68,68,glow)
    if not night:
        for x,y,k in [(18,98,1.1),(445,185,.65),(1060,110,.67),(695,75,.26)]:
            x+=t*5
            for dx,r in [(0,33),(62,62),(118,85),(199,45),(240,22)]:
                ellipse(x+dx*k,y+65*k,r*k,r*k,mix(horizon,glow,.44))
            rect(x-25*k,y+65*k,295*k,12*k,glow,5)
    for j in range(2):
        poly([(x,288+45*j+24*math.sin(x/94+j)+16*math.cos(x/55)+rng.random()*7) for x in range(-10,1300,10)]+[(1290,395),(0,395)],mix(hill,ink,.21*j))
    for i in range(73):
        x=i*18
        h=rng.randrange(20,80)+(75 if i in (6,7,12,19) else 0)
        rect(x,396-h,20,h,mix(hill,ink,rng.uniform(.25,.64)))
        for j in range(5):
            rect(x+4+rng.randrange(10),400-rng.randint(8,h),2,4,glow if night else hill)
    # Suspension bridge and two cable spans
    rust=mix("#c45438",ink,.55 if night else .1)
    for x in (450,1060):
        rect(x-10,183,20,217,rust)
        rect(x-6,198,12,145,hill)
        for y in range(210,352,24):
            rect(x-7,y,14,6,rust)
        rect(x-18,392,36,10,ink)
    for center in (145,755,1365):
        points=[]
        for dx in range(-305,306,5):
            yy=309-118*(dx/305)**2
            points.append((center+dx,yy))
            if dx%20==0: line([(center+dx,yy),(center+dx,347)],rust,1)
        line(points,rust,4)
    rect(0,346,1280,9,rust)
    rect(0,355,1280,3,ink)
    for i in range(330):
        y=rng.randrange(404,638)
        x=rng.randrange(-60,1300)+math.sin(t*1.5+y)*6
        if i%4==0:
            x=941+rng.gauss(0,(y-340)*.36)+math.sin(i+2*t)*7
        rect(x,y,rng.randrange(3,38),rng.choice([1,2,3]),mix(sea,glow,.84 if abs(x-941)<80 else .31),1)
    for i in range(6):
        x=235+35*i+17*t
        y=185+24*math.sin(i*1.4+t*.4)
        dy=6*math.sin(i+t*4)
        line([(x-10,y-dy),(x,y+3),(x+10,y-dy)],ink,2)
    u=t/s["seconds"]
    def travel(factor=1,offset=0):
        return 640+offset+s["direction"]*(2*u-1)*560*factor*s["speed"]
    kinds={o["kind"]:o["color"] for o in s["objects"]}
    for kind in ("balloon","sail","boat"):
        if kind not in kinds: continue
        color=kinds[kind]
        x=travel(.46,-190 if kind=="balloon" else (-220 if kind=="sail" and "boat" in kinds else 0))
        if kind=="balloon":
            y=197-100*u+7*math.sin(2*t)
            ellipse(x,y,65,72,color)
            poly([(x-57,y+34),(x+57,y+34),(x+17,y+90),(x-17,y+90)],color)
            ellipse(x,y,40,72,glow)
            ellipse(x,y,21,72,color)
            for side in [-1,1]: line([(x+side*18,y+82),(x+side*11,y+112)],ink,3)
            rect(x-14,y+105,28,19,ink,4)
        else:
            y=(464 if kind=="sail" else 528)+math.sin(t*2)*3
            for k in range(6):
                rect(x-115+k*5,y+5+7*k,230-10*k,3,mix(sea,ink,.32))
            if kind=="sail":
                line([(x,y-157),(x,y)],ink,4)
                poly([(x-5,y-152),(x-90,y-34),(x-5,y-40)],color)
                poly([(x+6,y-134),(x+6,y-37),(x+87,y-42)],glow)
            else:
                rect(x-34,y-112,26,54,ink)
                rect(x-34,y-97,26,10,rust)
                rect(x-101,y-61,202,36,color,4)
                rect(x-72,y-86,144,25,glow,4)
                for k in range(-5,6):
                    rect(x+17*k-5,y-55,10,17,ink,3)
                    if abs(k)<4: rect(x+17*k-5,y-81,10,12,ink,2)
                rect(x-110,y-64,220,5,rust)
            poly([(x-139,y-34),(x+139,y-34),(x+103,y),(x-107,y)],ink)
            rect(x-127,y-29,254,4,rust)
            for i in range(14):
                xx=x-s["direction"]*(115+(i*33+t*60)%130)
                rect(xx,y+6*math.sin(i+3*t),18,2,glow)
    road="tram" in kinds or "car" in kinds
    if road or "ball" in kinds:
        rect(0,604,1280,116,ink)
        rect(0,612,1280,73,mix(ink,hill,.44))
        rect(0,609,1280,3,horizon)
        rect(0,656,1280,4,hill)
        for i in range(12): rect(i*122,686,64,4,horizon)
    def wheel(x,y,r):
        ellipse(x,y,r,r,ink)
        ellipse(x,y,r*.62,r*.62,hill)
        phi=x/r
        for i in range(3):
            a=phi+i*math.pi/3
            dx,dy=math.cos(a)*r*.53,math.sin(a)*r*.53
            line([(x-dx,y-dy),(x+dx,y+dy)],ink,3)
        ellipse(x,y,4,4,glow)
    if "tram" in kinds:
        c=kinds["tram"]
        x=travel()
        line([(0,366),(1280,366)],ink,3)
        line([(x+26,468),(x-27,413),(x+23,366),(x+48,366)],ink,6)
        for dx in [-169,-109,109,169]: wheel(x+dx,630,25)
        rect(x-206,602,412,24,ink,8)
        rect(x-232,458,464,154,c,24)
        rect(x-231,466,462,88,glow,14)
        rect(x-218,446,436,19,ink,9)
        rect(x-231,564,462,5,glow)
        for k in range(-4,5):
            xx=x+50*k
            rect(xx-20,477,40,66,ink,6)
            rect(xx-16,482,32,44,mix(ink,hill,.43),4)
            if k in (-3,3):
                rect(xx-21,477,42,130,ink,5)
                for j in (-18,2): rect(xx+j,482,16,83,mix(ink,glow,.43),2)
            else:
                poly([(xx-16,485),(xx+15,485),(xx-14,509)],mix(ink,hill,.78))
                if k%2==0: ellipse(xx,521,7,9,ink)
        for side in (-1,1): ellipse(x+222*side,584,7,8,glow if side==s["direction"] else rust)
    if "car" in kinds:
        x=travel(.9,125 if "tram" in kinds else 0)
        c=kinds["car"]
        rect(x-83,576,166,77,c,29)
        rect(x-66,586,132,40,ink,15)
        rect(x-6,583,9,44,c)
        rect(x-128,616,256,51,c,17)
        rect(x-121,650,242,6,glow)
        ellipse(x+s["direction"]*114,632,10,6,glow)
        for dx in (-78,78): wheel(x+dx,662,23)
    if "ball" in kinds:
        c=kinds["ball"]
        x=travel(.86);h=bounce(t*s["speed"])
        y=595-h*117
        ellipse(x,651,77-h*8,9,mix(ink,hill,.08+h*.07))
        for i in range(56,0,-1):
            f=1-i/56
            ellipse(x-f*20,y-f*22,i,i,mix(mix(c,ink,.53),c,min(1,f*2.4)))
        ellipse(x-18,y-22,11,8,mix(c,glow,.75))
    if s["rain"]:
        for i in range(540):
            x=(rng.randrange(1350)-90*t)%1300
            y=(rng.randrange(800)+540*t)%760
            line([(x,y),(x-3,y+14)],mix(hill,"#ffffff",.48),1)
    if s["zoom"]:
        pad=int(116*u)
        im=im.crop((pad,pad//2,1280-pad,720-pad//2)).resize(im.size,Image.Resampling.LANCZOS)
    return im


def render(s,tmp,target,quality,progress):
    seconds=s["seconds"]
    size=(640,360) if quality=="hizli" else (1280,720)
    for k in range(seconds*24):
        im=paint(s,k/24)
        if im.size!=size: im=im.resize(size,Image.Resampling.LANCZOS)
        im.save(tmp/f"{k:05}.png",compress_level=1)
        if k%8==0: progress(f"Çizim · {k+1}/{seconds*24} kare")
    clicks=[]
    if s["objects"][0]["kind"]=="ball":
        t=math.sqrt(2*4.1/9.81)
        dt=t*2
        while t/s["speed"]<seconds and dt>.12:
            clicks.append(t/s["speed"])
            dt*=.78
            t+=dt
    media.sound(tmp/"ses.wav",seconds,clicks)
    media.ff("-framerate",24,"-i",tmp/"%05d.png","-i",tmp/"ses.wav",*media.ENCODE,"-c:a","aac","-t",seconds,target)
