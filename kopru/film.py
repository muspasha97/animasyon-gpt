"""Çizim komutlarını doğrula ve hazır motorlardan birini kullan."""
import math
import re
import json
from pathlib import Path

SHAPES = "circle box mountain water boat bird pine cloud star rocket moon heart diamond".split()
MOTIONS = "linear ease arc float spin".split()
EFFECTS = "none stars rain snow".split()
HEX = re.compile(r"#[0-9a-fA-F]{6}")
BOUNDS = dict(x=(-960,1920), y=(-540,1080), w=(1,1920), h=(1,1080),
              dx=(-1920,1920), dy=(-1080,1080), angle=(-360,360))


def require(condition):
    if not condition:
        raise ValueError("Geçersiz sahne")


def validate(p):
    require(type(p) is dict)
    mode = p.get("type")
    if mode in ("cafe","astra"):
        require(set(p)=={"type","seconds"} and type(p["seconds"]) is int)
        require(p["seconds"]==15 if mode=="cafe" else 2<=p["seconds"]<=20)
        return p
    if mode == "cinema":
        from .sinema import validate as cinema
        return cinema(p)
    if mode == "puppy":
        require(set(p) == {"type"})
    elif mode == "archive":
        require(set(p) == {"type","index"} and type(p["index"]) is int and 1 <= p["index"] <= 12)
    elif mode == "studio":
        require(set(p) == {"type","story"} and isinstance(p["story"],str)
                and 1 <= len(p["story"]) <= 1000 and re.fullmatch(r"[a-zçğıöşü0-9 \n]+", p["story"]))
    else:
        require(mode == "vector" and set(p) == {"type","seconds","sky","horizon","effect","layers"})
        require(type(p["seconds"]) is int and 2 <= p["seconds"] <= 12 and p["effect"] in EFFECTS)
        for key in ("sky","horizon"):
            require(type(p[key]) is str and HEX.fullmatch(p[key]))
        require(type(p["layers"]) is list and 1 <= len(p["layers"]) <= 32)
        for layer in p["layers"]:
            require(type(layer) is dict and set(layer) == set(BOUNDS) | {"shape","motion","color"})
            require(layer["shape"] in SHAPES and layer["motion"] in MOTIONS
                    and type(layer["color"]) is str and HEX.fullmatch(layer["color"]))
            for key,(lo,hi) in BOUNDS.items():
                require(type(layer[key]) is int and lo <= layer[key] <= hi)
    return p


def frame(plan, t):
    from PIL import Image, ImageDraw, ImageColor
    from math import sin, cos, pi, radians
    import random
    rng = random.Random(682)
    strip = Image.new("RGB",(1,2))
    strip.putdata([ImageColor.getrgb(plan[k]) for k in ("sky","horizon")])
    im = strip.resize((1920,1080),Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(im,"RGBA")
    u = t / plan["seconds"]
    if plan["effect"] == "stars":
        for i in range(145):
            x,y = rng.randrange(1920),rng.randrange(750)
            r = 1.8 + sin(2*t+i)
            d.ellipse((x-r,y-r,x+r,y+r),(255,242,214,round(170+75*sin(t*3+i))))
    for index,l in enumerate(plan["layers"]):
        k,c,m = l["shape"],l["color"],l["motion"]
        q = u*u*(3-2*u) if m in ("ease","arc") else u
        x,y = l["x"]+q*l["dx"],l["y"]+q*l["dy"]
        a = radians(l["angle"])
        if m == "float":
            y += 4*sin(3*t+index)
            a += .034*sin(3*t+index)
        if m == "arc": y -= 300*u*(1-u)
        if m == "spin": a += 2*pi*u
        w,h = l["w"],l["h"]
        def pt(v,z):
            return (2*(x+w*v*cos(a)-h*z*sin(a)),2*(y+w*v*sin(a)+h*z*cos(a)))
        def poly(points,color=c):
            d.polygon([pt(*v) for v in points],color)
        def oval(v,z,r,s,color=c):
            poly([(v+r*cos(i*pi/32),z+s*sin(i*pi/32)) for i in range(64)],color)
        def line(points,color,width):
            d.line([pt(*v) for v in points],color,width=max(1,round(width*2)),joint="curve")
        if k in ("box","water"):
            poly([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)])
            if k=="water":
                for j in range(230):
                    v,z=rng.uniform(-.48,.46)+.013*sin(j+2*t),rng.uniform(-.49,.49)
                    line([(v,z),(v+rng.uniform(.003,.036),z)],(255,223,175,round(75+56*sin(2*t+j))),rng.uniform(.5,2.3))
        elif k=="circle": oval(0,0,.5,.5)
        elif k=="heart":
            poly([(sin(i*pi/50)**3/2,-(13*cos(i*pi/50)-5*cos(2*i*pi/50)-2*cos(3*i*pi/50)-cos(4*i*pi/50))/34) for i in range(100)])
        elif k=="diamond": poly([(0,-.5),(.5,0),(0,.5),(-.5,0)])
        elif k=="moon":
            oval(0,0,.5,.5)
            for v,z,r in [(-.21,-.14,.09),(.19,.25,.11),(-.09,.27,.06)]: oval(v,z,r,r,(30,20,20,34))
        elif k=="star":
            poly([(r*sin(j*pi/5),-r*cos(j*pi/5)) for j in range(10) for r in [.50 if j%2==0 else .22]])
        elif k=="mountain":
            poly([(-.5,.5),(-.5,-.03),(-.28,-.29),(-.2,-.21),(.03,-.5),(.29,-.12),(.35,-.19),(.5,.02),(.5,.5)])
            poly([(.03,-.5),(.29,-.12),(.35,-.19),(.5,.02),(.5,.5),(-.03,.5),(.08,-.21)],(6,18,40,46))
        elif k=="bird":
            tip=-.4*cos(6*t+index)
            line([(-.5,tip),(-.27,tip*.5-.12),(0,.2),(.27,tip*.5-.12),(.5,tip)],c,w*.065)
        elif k=="cloud":
            oval(0,.17,.5,.24)
            oval(-.17,-.02,.23,.31)
            oval(.09,-.1,.22,.38)
            oval(.31,.08,.15,.21)
        elif k=="pine":
            line([(0,.5),(0,.2)],c,w*.08)
            for j in range(3):
                r=.26+j*.12
                poly([(0,-.5+.19*j),(-r,.02+.18*j),(r,.02+.18*j)])
        elif k=="boat":
            oval(0,.47,.49,.036,(15,25,45,130))
            line([(-.07,-.49),(-.07,.32)],"#302738",w*.021)
            poly([(-.09,-.41),(-.09,.22),(-.45,.22)],c)
            poly([(-.035,-.46),(.41,.19),(-.035,.23)],"#fff4d4")
            poly([(-.5,.27),(.5,.27),(.35,.44),(-.36,.44)],"#26293f")
            line([(-.48,.29),(.48,.29)],c,w*.033)
        elif k=="rocket":
            poly([(-.19,.23),(0,.45+.05*sin(t*25)),(.19,.23)],"#ffb543")
            poly([(-.2,.0),(-.48,.34),(0,.23),(.48,.34),(.2,0)],c)
            oval(0,-.08,.275,.35,"#fff1db")
            poly([(-.24,-.24),(0,-.5),(.24,-.24)])
            oval(0,-.09,.15,.085,"#244258")
            oval(-.04,-.11,.052,.029,"#8ed5e4")
    if plan["effect"] in ("rain","snow"):
        for i in range(480):
            x=(rng.randrange(1920)-100*t)%1920
            y=(rng.randrange(1080)+(780 if plan["effect"]=="rain" else 100)*t)%1080
            if plan["effect"]=="rain": d.line((x,y,x-4,y+22),(220,240,255,99),2)
            else: d.ellipse((x-3,y-3,x+3,y+3),(255,253,246,200))
    return im.resize((960,540),Image.Resampling.LANCZOS)


def build(p, folder):
    import subprocess
    validate(p)
    folder = Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    if p["type"]=="astra":
        raise ValueError("İmzalı iş gerekli")
    if p["type"] in ("cinema","cafe"):
        from .sinema import build as cinema
        return cinema(p,folder)
    from motor import hikaye, sinema, media
    if p["type"]=="puppy":
        from .kelebek import build as puppy
        return puppy(folder)
    if p["type"]=="archive":
        return sinema.film(list(sinema.FILMS)[p["index"]-1],folder)
    if p["type"]=="studio":
        return hikaye.build(p["story"],folder,"hd")
    seconds = p["seconds"]
    target = folder/"film.mp4"
    sinema.soundtrack("sabah-sisi",seconds,folder/"ses.wav")
    cmd=[media.tool("ffmpeg"),"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","960x540",
         "-r","24","-i","pipe:0","-i",str(folder/"ses.wav"),*media.ENCODE,"-c:a","aac","-t",str(seconds),str(target)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(24*seconds):
            proc.stdin.write(frame(p,i/24).tobytes())
        proc.stdin.close()
        require(proc.wait()==0)
    info=media.check(target,seconds)
    require(info["audio"] and int(info["frames"])==seconds*24)
    media.write(folder/"kontrol.json",info)
    return info


if __name__=="__main__":
    import sys
    print(build(json.loads(Path(sys.argv[1]).read_text()),"cikti/bot"))
