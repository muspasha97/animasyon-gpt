"""Çiçekçinin çırağı • eklemli çizim ve küçük bir ziyaretçi."""
from math import sin,cos,pi,hypot
from random import Random
import cairo
from PIL import Image
import numpy as np
import subprocess
from pathlib import Path
from motor import media, sinema

W,H=1280,720
def ease(a,b,t):
    u=min(1,max(0,(t-a)/(b-a)))
    return u*u*(3-2*u)

def rgb(c):
    return tuple(i/255 for i in bytes.fromhex(c))
def paint(t):
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H)
    g=cairo.Context(surf)
    g.set_line_cap(cairo.LINE_CAP_ROUND)
    g.set_line_join(cairo.LINE_JOIN_ROUND)
    def fill(c,alpha=1):
        if isinstance(c,str): g.set_source_rgba(*rgb(c),alpha)
        else: g.set_source(c)
    def grad(x,y,X,Y,*colors):
        a=cairo.LinearGradient(x,y,X,Y)
        for j,c in enumerate(colors):a.add_color_stop_rgb(j/(len(colors)-1),*rgb(c))
        return a
    def halo(x,y,r,c,a):
        p=cairo.RadialGradient(x,y,1,x,y,r)
        p.add_color_stop_rgba(0,*rgb(c),a)
        p.add_color_stop_rgba(1,*rgb(c),0)
        box(x-r,y-r,r*2,r*2,p)
    def box(x,y,w,h,c,a=1):
        g.rectangle(x,y,w,h);fill(c,a);g.fill()
    def oval(x,y,w,h,c,a=1,rot=0):
        g.save();g.translate(x,y);g.rotate(rot);g.scale(max(.01,w),max(.01,h))
        g.arc(0,0,1,0,2*pi);g.restore();fill(c,a);g.fill()
    def path(c,p,*segs,width=0,a=1):
        g.move_to(*p)
        for v in segs:
            if len(v)==2:g.line_to(*v)
            else:g.curve_to(*v)
        fill(c,a)
        if width:g.set_line_width(width);g.stroke()
        else:g.close_path();g.fill()
    def leaf(x,y,r,angle,c):
        g.save();g.translate(x,y);g.rotate(angle);g.scale(r,r)
        path(c,(0,0),(-.35,-.34,-.21,-.8,0,-1),(.29,-.62,.3,-.28,0,0))
        path("fff6b5",(0,0),(0,-.68),width=.016,a=.29)
        g.restore()
    def flower(x,y,r,c):
        g.save();g.translate(x,y)
        for j in range(9):
            g.rotate(2*pi/9)
            oval(0,-r*.58,r*.2,r*.47,c)
            oval(0,-r*.43,r*.085,r*.25,"ffad53",.28)
        oval(0,0,r*.38,r*.36,"ca6b32")
        oval(-.6,-r*.06,r*.32,r*.31,"ffbf40")
        for i in range(7):oval(.2*r*cos(i*2.4),.18*r*sin(i*2.4),r*.05,r*.05,"ffe897")
        g.restore()
    r=Random(19)
    box(0,0,W,H,grad(0,0,0,650,"16494c","337866","10343b"))
    # The panes, back garden and sun through trees.
    box(45,0,810,510,grad(0,0,0,530,"80c6be","ffebb1","86a35a"))
    for j in range(480):
        x,y=r.uniform(50,850),r.gauss(235,151)
        sz=r.uniform(6,50)
        oval(x,y,sz,sz,r.choice(["fff8bd","e6eeb1","2f7a59","88ae5b","ffe596"]),r.uniform(.09,.46))
    for x in (23,270,824):
        box(x,0,32,540,"285653");box(x+28,0,6,540,"ffd584")
    box(30,117,798,22,"31635a")
    box(30,136,800,5,"ffe1a0")
    box(870,0,410,510,grad(870,0,1280,460,"153d3e","0b272f"))
    for y in [140,347,526]:
        for j in range(4):
            x=915+j*105
            base=r.choice(["bd6a45","688e78","f1af6a","3e7772"])
            for k in range(17):
                leaf(x,y-55,r.randint(46,127),r.uniform(-1.2,1.2),r.choice(["45795a","9ba950","1e5d50","719150"]))
            for k in range(8):flower(x+r.randint(-44,40),y-r.randint(88,150),r.randint(8,18),r.choice(["ffca61","ffebc0","df6850"]))
            path(base,(x-44,y-73),(x+42,y-73),(x+30,y),(x-31,y))
            box(x-46,y-78,91,12,"ffdfa7",.7)
        box(850,y,430,18,"bc7752");box(850,y+18,430,13,"613e32")
    for j in range(9):
        x=r.randint(5,735);n=r.randint(2,12)
        for k in range(n):
            X=x+14*sin(k*.46+j);Y=18*k
            leaf(X,Y,r.randint(34,58),pi+(-1)**k*.73+.07*sin(t*2+k),r.choice(["2f7053","457b4b","669349","99a842"]))
    halo(410,165,465,"fff8d4",.60)
    # Backlight and floating motes.
    for j in range(60):
        x=(r.randrange(W)+t*12)%W;y=(r.randrange(600)-t*8+6*sin(t+j))%600
        oval(x,y,1+j%3,1+j%3,"fff6c8",.5+.36*sin(t*2+j))
    # Butterfly follows one continuous path and perches above the nose.
    knots=[(0,-60,315),(1.2,300,205),(2.4,505,111),(3.35,722,177),(4.18,648,284),(5.12,648,284),(6,890,147),(7,1360,45)]
    def fly(tt):
        for (l,x,y),(h,X,Y) in zip(knots,knots[1:]):
            if tt<=h:
                u=ease(l,h,tt)
                return x+(X-x)*u,y+(Y-y)*u+sin(pi*u)*(-44 if x!=X else 0)
        return knots[-1][1:]
    bx,by=fly(t)
    def pose(tt):
        lift=ease(.58,1.42,tt)-ease(6.4,7.4,tt)*.37
        tilt=-.245*(ease(1.14,1.86,tt)-ease(2.55,3.35,tt))+.16*(ease(3,3.53,tt)-ease(3.6,4.1,tt))+.205*ease(5.28,6.21,tt)
        return 640+tilt*115,389-128*lift+3*sin(tt*3),tilt
    x,y,angle=pose(t)
    gold=grad(516,275,718,622,"f4aa46","bd632e")
    oval(643,548,224,202,gold)
    oval(645,517,131,167,"ffdfa4")
    path("a73729",(491,386),(535,451,730,453,798,379),(803,414),(735,490,531,486,485,419))
    oval(644,463,25,26,"975323");oval(644,459,23,24,"ffba44")
    oval(637,449,10,6,"fff0af")
    g.save();g.translate(x,y);g.rotate(angle)
    # Shoulders anchor the skull. The ears follow with a short inertial lag.
    for side in [-1,1]:
        g.save();g.scale(side,1);g.translate(131,-69)
        g.rotate(side*(pose(t-.14)[2]-angle)*1.9+.12*sin(2*t)*.15+.21*(ease(.68,.87,t)-ease(.87,1.22,t)))
        path(grad(0,-34,110,169,"e99838","c26627","743421"),(-39,-12),
             (13,-47,74,-6,77,34),(88,96,154,155,89,200),(41,232,-4,204,-14,161),(-22,94,-37,78,-39,-12))
        path("ffca67",(-20,-16),(50,-54,67,11,73,44),(42,-13,25,-9,-20,-16),a=.8)
        for j in range(7):
            k=j*8
            path("6b331b",(32+k*.52,61+k*.4),(52+k*.58,124,95+k*.45,153,56+k*.35,182),width=3,a=.16)
        g.restore()
    oval(0,4,178,154,grad(-127,-114,103,151,"ffdf8c","efaa48","d17b31"))
    for side in [-1,1]:
        g.save();g.scale(side,1)
        oval(91,54,83,70,"e08c37")
        path("ffcd68",(126,13),(143,59,157,58,183,69),(166,73),(154,104,116,98,87,98))
        g.restore()
    path("ffce66",(-59,-123),(-54,-152,-9,-176,25,-164),(7,-154),(47,-161,65,-143,78,-119))
    path("ffedb0",(-67,-119),(-45,-138,-22,-151,5,-153),(-19,-143,-25,-122,-67,-119))
    path("ffe4a0",(-17,-85),(17,-56,-8,-4,49,57),(-55,51),(-28,16,-16,-16,-17,-85),a=.54)
    # Gaze tracking and independent eyelids.
    blink=max([max(0,1-abs(t-b)/.13) for b in (.43,1.54,3.96,4.99,6.31)])
    opened=(.20+.8*ease(.5,1.05,t))*(1-blink)
    dx=bx-x;dy=by-y
    for side in [-1,1]:
        ax=side*76;ay=-2
        oval(ax,ay+6,37,33,"ab5626",.3)
        oval(ax,ay-42-6*opened,27,10,"ffdc8d",1,side*.19)
        oval(ax*1.44,44,27,11,"e37242",.52)
        if opened>.07:
            g.save()
            g.translate(ax,ay);g.scale(1,opened)
            g.arc(0,0,26,0,2*pi);g.clip()
            oval(0,0,28,28,"fff4cf")
            vx=dx-side*72
            dist=max(68,hypot(vx,dy))
            px=8*vx/dist;py=7*dy/dist
            oval(px,py,24,25,grad(0,-18,0,22,"311e21","8c4b22"))
            oval(px,py,19,19,"271f25")
            oval(px-8,py-9,6.4,6.4,"fffbe6");oval(px+7,py+7,2.8,2.8,"edb263")
            g.restore()
        path("482823",(ax-26,ay),(ax-20,ay-33*opened+6,ax+18,ay-34*opened+6,ax+26,ay),width=5)
    oval(0,92,82,52,"753620",.45)
    oval(0,94,62,39,"ffe3a5")
    if t>1:
        pant=ease(1,1.38,t)-ease(3.68,4,t)+ease(5.31,5.8,t)
        oval(0,95,47,37*pant,"542426")
        oval(0,102+10*pant,27,34*pant,"ed796b")
        if pant>.4:path("b84946",(0,99),(0,119),width=3)
    for side in [-1,1]:
        oval(side*37,70,60,43,grad(0,34,0,119,"fff1bf","ffdf9a"))
        for k in range(3):oval(side*(49+k*10),68+(-1)**k*6,2.3,2.3,"b47643")
    path("4c2923",(0,59),(0,88),width=5)
    path("4c2923",(-48,94),(-28,109,-9,100,0,85),(10,101,31,108,48,94),width=4)
    path(grad(0,28,0,78,"51403b","231e27"),(-41,42),(-40,16,40,16,41,41),(40,58,16,76,0,76),(-17,76,-43,53,-41,42))
    oval(-11,34,17,5,"fff0d4",.45,-.15)
    oval(-24,51,8,5,"18151a",.70,.48);oval(24,51,8,5,"18151a",.70,-.48)
    g.restore()
    # Counter, wood grain and paws.
    box(0,510,W,210,grad(0,510,0,720,"ffcf85","c58150","865037"))
    for i in range(115):
        X=r.randrange(W);Y=r.randrange(512,720)
        oval(X,Y,r.randrange(14,212),r.uniform(.3,2),"713d2a",.22)
    for xx in [370,1020]:path("623d2d",(xx,510),(xx*1.48-306,720),width=6,a=.55)
    oval(640,534,258,23,"733423",.38)
    for side in [-1,1]:
        px=640+side*159
        oval(px,551,91,19,"612e26",.54)
        oval(px,512,78,49,grad(px,470,px,552,"efa141","ffdb85"))
        for j in (-1,0,1):
            oval(px+j*41,527+4*(j==0),31,36,grad(px,493,px,562,"ffdf89","ffe4ac","cf7c39"))
        for j in [-1,1]:path("b2622f",(px+j*21,556),(px+j*20,539),width=3,a=.7)
    for side in [0,1]:
        g.save()
        if side:g.translate(W,90);g.scale(-.84,.86)
        for i in range(58):
            xx=r.randint(-120,195);yy=r.randint(310,740)
            leaf(xx,yy,r.randint(65,195),r.uniform(-.9,1.2)+.04*sin(i+t*2),r.choice(["163f3e","2e6755","52824c","88a74f"]))
        for i in range(15):
            xx=r.randint(-40,225);yy=r.randint(330,700)
            flower(xx+3*sin(i+2*t),yy,r.randint(24,55),r.choice(["fff3c4","f99b64","ffca62","ef6c56"]))
        g.restore()
    # A butterfly, with two independently foreshortened wings.
    g.save();g.translate(bx,by)
    g.rotate(.22*sin(t*4))
    for side in (-1,1):
        g.save();g.scale(side*(.58+.4*sin(30*t-26*max(0,min(.94,t-4.18)))),1)
        for scale,c in [(1,"143548"),(.85,"28abc0"),(.61,"75e2df")]:
            g.save();g.scale(scale,scale)
            path(c,(0,0),(3,-27,39,-49,42,-35),(48,-21,29,-2,14,1),(0,0))
            oval(16,6,15,10,c,1,.25);g.restore()
        path("18445b",(0,0),(36,-25),width=1.7)
        for j in range(3):oval(39-j*4,-31+j*7,1.8,1.8,"fffde0")
        path("1d3343",(0,-6),(5,-17,7,-15,8,-17),width=1.5)
        g.restore()
    oval(0,0,3.8,14,"132f3c");g.restore()
    im=Image.frombuffer("RGB",(W,H),surf.get_data(),"raw","BGRX",0,1)
    return im

def build(folder):
    folder=Path(folder)
    target=folder/"film.mp4"
    sinema.soundtrack("sabah-sisi",7,folder/"ses.wav")
    cmd=[media.tool("ffmpeg"),"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r","24",
         "-i","pipe:0","-i",str(folder/"ses.wav"),*media.ENCODE,"-c:a","aac","-t","7",str(target)]
    grain=np.random.default_rng(6).normal(0,2.6,(H,W,1)).astype(np.int16)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(168):
            image=np.asarray(paint(i/24))
            proc.stdin.write(np.clip(image+grain,0,255).astype(np.uint8).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError("Kodlama hatası")
    info=media.check(target,7)
    if not info["audio"] or int(info["frames"])!=168:raise ValueError("Eksik film")
    media.write(folder/"kontrol.json",info)
    return info
