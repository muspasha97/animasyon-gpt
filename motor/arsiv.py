"""Kare Atölyesi • original illustrated adaptations, deterministic timeline in seconds."""
import math
import random
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageColor
from math import cos, sin, pi
from .kiyi import paint

FILMS={
 "kirmizi-araba-yol":("Kızıl Yol",18,30),
 "sabah-sisi":("Gölün Sabahı",14,24),
 "gezgin-ve-sandik":("Ormanın Kalbindeki Sandık",14,24),
 "besiktas-zaferi":("Dolmabahçe’de Kupa Gecesi",18,24),
 "fener-adasi":("Fener",8,24),
 "ilk-deneme":("Son Pencere",20,30),
 "isiga-dogru":("Işığa Doğru",15,24),
 "iyi-uykular":("İyi Uykular",13.5,24),
 "karli-daglar":("Karlı Dağlar",15,24),
 "manzara-penceresi":("Manzara Penceresi",18,24),
 "sonbahar-parki":("Sonbahar Parkı",18,24),
 "kiyi":("Sabah Seferi",8,24)
}
def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
def phase(t,a,b):
    return ease((t-a)/(b-a))
def lerp(a,b,f): return a+(b-a)*f
@lru_cache(512)
def rgb(c):
    return ImageColor.getrgb(c) if isinstance(c,str) else c
def mix(a,b,q):
    q=max(0,min(1,q))
    return tuple(round(lerp(x,y,q)) for x,y in zip(rgb(a),rgb(b)))
@lru_cache(24)
def font(n):
    return ImageFont.truetype("DejaVuSans-Bold.ttf",n)
INK="#142236";PAPER="#fff2cf";GOLD="#ffc369";RED="#d64235";SKIN="#e7a279"
class Studio:
    def __init__(self,t):
        self.t=t
        self.r=random.Random(77)
        self.im=Image.new("RGB",(1280,720),INK)
        self.d=ImageDraw.Draw(self.im,"RGBA")
    def rect(self,x,y,w,h,c,r=0):
        if w<=0 or h<=0:return
        r=max(0,min(round(r),int(min(w,h)/2)-1))
        if r:self.d.rounded_rectangle((round(x),round(y),round(x+w),round(y+h)),r,c)
        else:self.d.rectangle((x,y,x+w,y+h),c)
    def e(self,x,y,w,h,c):
        self.d.ellipse((x-w,y-h,x+w,y+h),c)
    def line(self,points,c,w=2):
        self.d.line(points,c,max(1,int(w)),joint="curve")
    def poly(self,pts,c):self.d.polygon(pts,c)
    def txt(self,x,y,s,n,c=PAPER):
        self.d.text((x,y),s,anchor="mm",fill=c,font=font(n))
    def grad(self,y,h,a,b):
        strip=Image.new('RGB',(1,2))
        strip.putdata([rgb(a),rgb(b)])
        self.im.paste(strip.resize((1280,h),Image.Resampling.BILINEAR),(0,y))
    def glow(self,x,y,r,c=GOLD,k=1):
        for i in range(9,0,-1):
            self.e(x,y,i*r/9,i*r/9,(*rgb(c),int((10-i)*3*k)))
    def star(self,x,y,r,c):
        self.poly([(x+cos(i*pi/4)*(r if i%2==0 else r*.25),y+sin(i*pi/4)*(r if i%2==0 else r*.25)) for i in range(8)],c)
    def stars(self,alpha=1):
        for i in range(98):
            x,y=self.r.randint(0,1280),self.r.randint(0,380)
            self.star(x,y,(1.4+sin(i+self.t*1.7))*(2 if i%6==0 else 1),(*rgb(PAPER),int(235*alpha)))
    def pine(self,x,y,h,c):
        self.rect(x-h*.027,y-h*.64,h*.054,h*.69,c)
        for j in range(3):
            a=h*(.14+j*.048);b=y-h+j*h*.205
            self.poly([(x,b),(x+a,b+h*.467),(x,b+h*.42),(x-a,b+h*.467)],c)
    def water(self,y,a,b,sun,light=GOLD):
        self.grad(y,720-y,a,b)
        rng=random.Random(25)
        for i in range(380):
            v=rng.random()
            yy=y+v*(720-y)
            xx=(rng.randrange(-30,1310) if i%3 else sun+rng.gauss(0,37+v*120))+sin(i+2*self.t)*12
            self.rect(xx,yy,8+rng.random()*v*83,1+v*3,(*rgb(light),int((.65+.35*sin(i+self.t*3))*(171 if abs(xx-sun)<150 else 47))),1)
    def lake(self,night=0,snow=False,xoff=0,sy=206):
        top=mix("#5599af","#0c1939",night);horizon=mix("#ffce88","#ac6c87",night)
        self.grad(0,410,top,horizon)
        self.stars(night)
        self.glow(846-xoff*.1,sy,173)
        self.e(846-xoff*.1,sy,57,57,PAPER)
        for j in range(3):
            base=245+j*65
            points=[]
            for k in range(-10,22):
                x=131*k-xoff*(.16+.11*j)
                y=base-(72 if k%2==0 else 0)+34*sin(k*31.15+3*j)+28*cos(k*7.44)
                points.append((x,y))
            col=mix(["#b48683","#76697c","#375c68"][j],INK,night*.69)
            self.poly(points+[(1800,450),(-900,450)],col)
            for k in range(2,len(points)-1,2):
                x,y=points[k]
                self.poly([(x,y),(x+36,y+94),(x+131,points[k+1][1])],mix(col,INK,.17))
                if snow and j==0:
                    self.poly([(x,y),(x+59,lerp(y,points[k+1][1],.45)),(x+18,y+23),(x+13,y+43),(x-7,y+19),(x-48,lerp(y,points[k-1][1],.37))],PAPER)
        self.water(405,mix("#efb381","#6b6085",night),mix("#206379",INK,night),846-xoff*.1)
        for side in [0,1]:
            for i in range(33):
                x=(i*11 if not side else 1280-i*11)
                self.pine(x,436-i*.81,138*(1-i/34)*(.52+.45*abs(cos(i*8.11))),mix("#284958",INK,night))
        for i in range(5):
            x=344+i*38+self.t*12;y=185+sin(i*4)*21;dy=6*cos(self.t*3+i)
            self.line([(x-10,y-dy),(x,y+3),(x+10,y-dy)],INK,2)
    def lamp(self,x,y,k,scale=1):
        s=scale
        self.rect(x-6*s,y-250*s,12*s,250*s,INK)
        self.rect(x-15*s,y-43*s,30*s,47*s,INK,5)
        self.poly([(x-31*s,y-304*s),(x+31*s,y-304*s),(x+19*s,y-239*s),(x-19*s,y-239*s)],INK)
        self.poly([(x-23*s,y-297*s),(x+23*s,y-297*s),(x+13*s,y-248*s),(x-13*s,y-248*s)],mix("#405467",PAPER,k))
        self.poly([(x-39*s,y-305*s),(x,y-332*s),(x+39*s,y-305*s)],INK)
        if k:self.glow(x,y-272*s,112*s,GOLD,k*1.35)
    def person(self,x,y,s,coat,step=0,sit=0,hair=INK,reach=0,back=False):
        # Pelvis, knees, heels, shoulders and elbows in a side-facing walk cycle.
        def p(a,b):return (x+a*s,y+b*s)
        hip=-93+sit*39
        for side in [-1,1]:
            heel=side*step*32+sit*(55+8*side)
            knee=side*step*17+11+42*sit
            self.line([p(0,hip),p(knee,hip+44*(1-sit)),p(heel,-9)],mix(INK,coat,.1*side),s*19)
            self.line([p(heel-6,-6),p(heel+17,-6)],"#151c2b",s*12)
        self.poly([p(-27,hip+4),p(-19,hip-67),p(9,hip-76),p(26,hip-60),p(29,hip+6)],coat)
        self.e(*p(4,hip-65),24*s,16*s,coat)
        self.rect(*p(-6,hip-91),18*s,26*s,SKIN)
        self.e(*p(6,hip-97),20*s,24*s,SKIN)
        self.e(*p(-1,hip-111),23*s,14*s,hair)
        self.e(*p(-10,hip-102),13*s,20*s,hair)
        if not back:
            self.e(*p(22,hip-97),2.3*s,2.3*s,INK)
            self.poly([p(23,hip-99),p(31,hip-90),p(21,hip-90)],SKIN)
            self.line([p(14,hip-86),p(19,hip-84),p(23,hip-87)],"#9d4944",s*1.4)
        else:self.e(*p(5,hip-101),22*s,24*s,hair)
        hand=p(11+20*step+reach*50,hip-3-reach*54)
        self.line([p(-5,hip-57),p(-8+step*9+25*reach,hip-21),hand],mix(coat,INK,.24),s*17)
        self.e(*hand,8*s,8*s,SKIN)
        return hand
    def home(self,x,y,s,lit=1):
        self.rect(x-65*s,y-108*s,130*s,109*s,"#42516b")
        self.poly([(x-77*s,y-104*s),(x-8*s,y-167*s),(x+78*s,y-104*s)],INK)
        self.line([(x-77*s,y-104*s),(x-8*s,y-167*s),(x+78*s,y-104*s)],"#a87c70",s*5)
        self.rect(x-33*s,y-87*s,66*s,55*s,INK)
        for i in range(2):
            for j in range(2):self.rect(x+(-28+30*i)*s,y+(-82+j*25)*s,26*s,21*s,mix("#293044",GOLD,lit))
        if lit:self.glow(x,y-62*s,s*72,GOLD,lit*.76)
    def road(self):
        t=self.t;u=t/18
        self.lake(.77*(1-u),False,t*25,338-164*u)
        for j in range(2):
            for i in range(15):
                x=(i*122-(68+40*j)*t)%1800-310
                if x<830-77*t or j==1 and i%5==0:
                    self.pine(x,522+j*20,140+sin(i*13.2)*68+j*49,["#284554","#193141"][j])
        for i in range(24):
            x=(i*64-t*165)%1536-110
            self.rect(x,497,9,50,INK)
            self.rect(x,503,9,7,GOLD)
        self.rect(0,527,1280,193,INK)
        self.rect(0,534,1280,98,"#505063")
        self.rect(0,543,1280,3,"#b0a2a0")
        for j in range(9):self.rect((j*180-t*236)%1620-160,612,93,5,PAPER)
        x=352+u*496;y=565+1.3*sin(t*12)-6*math.exp(-25*(t-9.42)**2)
        self.e(x,y+27,163,10,(0,0,0,77))
        self.rect(x-103,y-91,175,81,RED,32)
        self.poly([(x+45,y-87),(x+108,y-35),(x+42,y-35)],RED)
        self.rect(x-89,y-83,68,43,"#293646",12)
        self.poly([(x-10,y-83),(x+47,y-83),(x+91,y-40),(x-10,y-40)],"#293646")
        self.rect(x-137,y-46,282,62,"#c92e28",19)
        self.rect(x-132,y-43,270,8,"#ff7050",4)
        self.rect(x-136,y+3,281,6,"#fba268")
        self.e(x+136,y-21,9,11,PAPER)
        self.glow(x+137,y-21,48,k=.65)
        for dx in [-90,88]:
            self.e(x+dx,y+4,25,25,INK);self.e(x+dx,y+4,15,15,"#ae9da1")
            for k in range(3):
                a=k*pi/3+t*236/25
                self.line([(x+dx+side*12*cos(a),y+4+side*12*sin(a)) for side in [-1,1]],INK,3)
        bx=600-(t-9.5)*388
        if -800<bx<2080:
            for i in range(26):
                a=pi*i/26;b=pi*(i+1)/26
                self.poly([(bx+cos(q)*r,560-sin(q)*r) for r,q in [(412,a),(412,b),(530,b),(530,a)]],mix("#373047",INK,.16*(i%4)))
            for d in (-1,1):
                self.rect(bx+(-530 if d==-1 else 412),550,119,140,INK)
            self.rect(bx-530,18,1060,44,INK)
        for k in range(80):
            xx=(k*23-t*423)%1600-140
            self.line([(xx,700),(xx+24,631+22*sin(k))],"#243645",5)
    def fisher(self):
        t=self.t;u=phase(t,4.5,14);a=phase(t,.6,3.5);b=phase(t,3.4,5.2)
        self.lake(.49*(1-u),False,0,327-u*151)
        for i in range(9):self.e(70+170*i+17*t,392+13*sin(i*44),301,23,(255,239,222,int(21*(1-u))))
        self.poly([(0,488),(291,543),(390,595),(327,624),(506,720),(0,720)],"#233946")
        x=408+169*a+404*u;y=604-110*u+3*sin(3*t);s=1-.37*u
        self.e(x,y+7,s*208,12,(17,32,38,94))
        px=x+lerp(-213,-25,b)
        self.person(px,y-12-39*sin(b*pi),s*.78,"#b84e28",sin(t*9)*(1-b),b,"#dbd5be",.86)
        self.poly([(x+dx*s,y+dy*s) for dx,dy in [(-215,-58),(-170,-48),(140,-47),(213,-65),(153,-2),(-156,0)]],"#763a2d")
        self.line([(x-214*s,y-57*s),(x-117*s,y-44*s),(x+127*s,y-44*s),(x+211*s,y-65*s)],"#f5bc76",7*s)
        if b>.5:
            dx=sin(t*3.7)*123*s
            self.line([(px+37*s,y-91*s),(x+dx,y+23*s)],"#492930",7*s)
            self.e(x+dx,y+17*s,15*s,6*s,"#5e3532")
            self.line([(x+dx-25,y+24),(x+dx+19,y+26)],PAPER,2)
        for j in range(52):
            xx=j*6
            self.line([(xx,720),(xx+20*sin(t+j),546+110*abs(sin(j*17)))],INK,6)
    def tower(self):
        t=self.t;n=phase(t,1,5.7)
        self.grad(0,420,mix("#d88278","#0c1634",n),mix("#ffd38b","#525385",n))
        self.stars(n)
        self.e(292,234+t*47,84,84,PAPER)
        self.water(414,mix("#cb7761","#254261",n),INK,280)
        for i in range(2):
            self.poly([(212-i*25,531),(370,421),(575,384),(741,398),(1036,498),(876,586),(474,604)],"#253448")
        for i in range(11):
            xx=357+i*48
            self.poly([(xx,440),(xx+62,390+29*sin(i*2)),(xx+119,470),(xx+40,513)],mix("#517469","#26394b",i%4/4))
        for i in range(6):
            f=phase(t,i*.62,i*.62+.55)
            if f==0:continue
            y=408-i*46-(1-f)*580
            c=PAPER if i%2==0 else "#cf3834"
            w=80-i*6
            self.poly([(630-w,y+45),(630+w,y+45),(625+w,y-1),(636-w,y-1)],c)
            self.poly([(629,y+45),(630+w,y+45),(625+w,y-1),(653,y-1)],mix(c,INK,.4))
            self.rect(606,y+9,13,20,INK,4)
        y=177-(1-phase(t,3.55,4.62))*480
        self.rect(558,y,145,13,INK);self.rect(590,y-62,80,64,INK)
        self.rect(600,y-55,60,51,mix("#344361",PAPER,phase(t,4.9,5.1)))
        self.poly([(565,y-59),(630,y-107),(695,y-59)],RED)
        if t>5:
            dx=cos(3*(t-5))*1050
            self.poly([(630,y-25),(630+dx,y+110),(630+dx,y-95)],(255,227,144,77))
            self.glow(630,y-27,139,k=1.9)
    def moon(self):
        t=self.t;u=phase(t,3.8,13);k=phase(t,13,14.3)
        self.grad(0,720,"#091838","#595079");self.stars()
        self.glow(291,155,166,PAPER)
        self.e(291,155,79,79,PAPER);self.e(325,134,68,68,"#162442")
        for j in range(3):
            for i in range(13):
                x=(i*149+j*60)%1480-83
                self.home(x,505+j*115+51*sin(i*4),.95+j*.32,.4+j*.23)
        self.home(882,706,2.53,k)
        x=289+593*u;y=163+373*u-155*sin(2*pi*u)
        if t<14:
            self.glow(x,y,62)
            self.star(x,y,14,GOLD)
        if t>13:
            x=882+36*phase(t,13,16)
            y=536-220*phase(t,13,16)
        dy=(46*sin(t*11)) if t<16 else -13
        self.poly([(x-55,y-19),(x+22,y-12),(x+43,y-31),(x+51,y-27),(x+32,y-18),(x,y+4)],PAPER)
        self.poly([(x-8,y-5),(x-43,y-33+dy),(x+22,y-12)],"#e6c687")
    def paper(self):
        t=self.t;f=phase(t,0,13.5)
        self.grad(0,720,"#0e1b2c","#285276")
        for i in range(11):
            self.rect(i*131-30,0,117,311,mix(INK,"#414d66",.2+.14*(i%4)))
            for j in range(3):self.rect(131*i-9,52+j*89,48,60,"#494556" if i%3==0 else INK)
        self.water(310,"#243d59","#102134",945)
        self.poly([(0,390),(493,343),(684,420),(495,442),(0,469)],"#162536")
        self.poly([(0,606),(622,505),(722,694),(0,720)],"#111e2c")
        self.line([(0,609),(622,509),(721,692)],"#577086",7)
        self.lamp(986,355,1,1.07)
        for i in range(16):self.e(966,514,291-i*13,133-i*6,(255,174,83,9))
        for i in range(57):
            x=self.r.randrange(1280);y=self.r.randrange(346,720);r=(t*1.6+i*.419)%1
            self.d.ellipse((x-r*28,y-6*r,x+r*28,y+6*r),outline=(197,229,255,int(114*(1-r))),width=2)
        x=107+865*f;y=524-62*sin(f*pi)+6*sin(4*t)
        a=sin(3*t)*(.05+.21*math.exp(-.9*(t-6)**2))
        def p(xx,yy):return x+xx*cos(a)-yy*sin(a),y+yy*cos(a)+xx*sin(a)
        self.poly([p(-99,-71),p(58,-29),p(127,-70),p(61,0),p(-77,-2)],mix("#d5e1ec",GOLD,f**3))
        self.poly([p(-61,-34),p(0,-118),p(64,-36)],PAPER)
        self.poly([p(0,-118),p(2,-33),p(64,-36)],"#bfa78b")
        self.poly([p(-99,-71),p(-74,0),p(25,-28)],"#92aab8")
        for i in range(410):
            x=(self.r.randint(0,1300)-164*t)%1300;y=(self.r.randrange(810)+717*t)%810
            self.line([(x,y),(x-8,y+33)],(198,226,240,102),1)
    def room(self,snow):
        t=self.t
        self.lake(.49,snow,0,258)
        for x in [0,1]:
            for i in range(10):self.pine(185+i*17 if x==0 else 1130-i*15,596,176+90*cos(i*6.9),INK)
        self.rect(0,0,1280,63,INK);self.rect(0,0,247,720,"#392d38");self.rect(1095,0,185,720,"#392d38")
        self.rect(0,550,1280,170,"#8f5540")
        for i in range(8):self.line([(i*160,550),(i*217-200,720)],"#542f30",3)
        for x in [230,510,808,1090]:
            self.rect(x,48,22,510,"#3a2930");self.rect(x+17,48,5,510,"#e5985b")
        self.rect(202,537,950,29,"#281f2b")
        for side in [0,1]:
            for j in range(6):
                x=157+j*24 if not side else 1034+j*24
                self.poly([(x,39),(x+38,39),(x+(58 if side else -3),589),(x+(-38 if not side else 19),595)],mix("#713b3b","#db7955",j%2*.48))
        self.e(618,668,463,53,"#693940");self.e(618,668,430,43,"#985845")
        self.rect(19,428,439,173,"#183f47",36)
        self.rect(29,529,469,91,"#24515a",26);self.rect(25,479,90,147,"#16353f",24)
        self.rect(40,609,24,44,INK);self.rect(443,609,24,44,INK)
        self.rect(120,267,8,162,GOLD)
        self.poly([(74,226),(175,226),(204,316),(46,316)],"#ffb855");self.glow(123,288,123)
        self.rect(1125,379,127,43,"#c57136",12)
        for i in range(8):
            self.line([(1180,382),(1131+i*15,234+67*sin(i))],"#446e57",13)
        if snow:
            a=phase(t,5,7);b=phase(t,7,13)
            self.person(355+48*a+352*b,632-33*b,1.59,"#c4643f",sin(6*t)*sin(pi*b),1-a,back=b>.9)
        elif t>=3:
            u=phase(t,3,13)
            hand=self.person(-106+862*u,630-40*u,1.66,"#367077",sin(t*5)*sin(u*pi),0,INK,.95,back=u>.98)
            x,y=hand
            self.e(x+48,y-13,17,18,PAPER);self.e(x+48,y-13,10,11,"#5e4c45")
            self.rect(x+3,y-37,45,48,PAPER,8)
            self.e(x+25,y-36,21,6,"#642e22")
            for i in range(3):self.line([(x+20+i*6+sin(j*.4+t*3+i)*5,y-50-j*2) for j in range(23)],(255,251,233,117),2)
    def park(self):
        t=self.t;n=phase(t,1,15)
        self.lake(n,False,0,283+148*n)
        self.grad(452,268,mix("#b35330","#372d41",n),INK)
        for i in range(17):
            x=i*83
            if 260<x<1000:continue
            self.line([(x,597),(x+24,260),(x-51,-20)],"#342533",23+6*(i%3))
            for j in range(27):
                xx=x+self.r.randint(-177,177);yy=self.r.randint(-71,230)
                self.e(xx,yy,62,48,mix(["#a73b25","#d58029","#ce481c"][j%3],"#281d32",n*.58))
        for x,y,a in [(1155,556,6),(985,510,8),(221,618,10),(391,512,12)]:
            self.lamp(x,y,phase(t,a,a+.6),1.21 if x==221 else .89)
        for i in range(4):self.rect(462,458+27*i,411,20,"#7f402d",4)
        self.rect(457,552,430,24,"#c67641",5)
        for x in [480,853]:self.rect(x,569,18,79,INK)
        self.person(636,645,1.51,"#356573",sit=1,hair="#d9d3c6",reach=.21)
        for i in range(118):
            x=(i*77+t*(56+i%12)+sin(t*2+i)*51)%1370-50
            y=(i*131+t*(42+i%27))%777-43
            self.e(x,y,5+4*sin(i+t*5),4,["#ed7639",GOLD,"#b83a32"][i%3])
    def nap(self):
        t=self.t;u=phase(t,1,4);f=phase(t,4.55,8.75)
        self.grad(0,720,"#081631","#29456c");self.stars()
        self.e(1084,124,70,70,GOLD);self.e(1115,103,63,63,"#111e3c")
        self.rect(-55,204,742,434,"#96553f",100)
        self.rect(45,259,503,278,"#9fafcb",77)
        self.e(286,348,137,131,"#4b2d36")
        self.e(302,365,117,113,"#feb179")
        for i in range(6):self.e(207+i*37,274+17*cos(i),39,38,"#542f36")
        for x in [263,358]:
            self.e(x+3,399,21,10,"#ee866c")
            self.line([(x-13,362),(x-5,368),(x+4,368),(x+12,362)],INK,5)
            self.e(x,364,5,max(1,9*(1-phase(t,.3,1.6))),INK)
        self.line([(289,411),(304,417),(316,410)],"#7a3733",4)
        y=551-u*118+3*sin(2*t)
        self.rect(-22,y,748,760-y,"#3c7498",41)
        self.rect(-22,y,748,51,"#68abb9",25)
        for i in range(12):self.star(61*i,y+79+(i%2)*46,12,GOLD)
        for x in (174,430):
            for j in range(4):self.rect(x+j*13,y-14,14,32-j*3,"#ffb685",7)
        w,h=29+208*f,30+82*f
        self.e(969,403,w+4,h+6,(0,0,0,55))
        self.poly([(964-w,379-h),(950+w,371-h),(982+w,396+h),(955-w,409+h)],PAPER)
        self.poly([(964-w,379-h),(978,395),(955-w,409+h)],mix("#bfb29a",PAPER,f*.85))
        self.poly([(950+w,371-h),(978,395),(982+w,396+h)],mix("#baa89b",PAPER,f*.88))
        if f>.86:self.txt(964,383,"İyi uykular",54,mix(PAPER,INK,phase(t,7.9,8.75)))
        self.glow(958,393,302,PAPER,.7*sin(f*pi))
    def forest(self):
        t=self.t;u=phase(t,0,8);f=phase(t,10.15,11.9)
        self.grad(0,720,"#1a5a64","#f1d997")
        for i in range(5): self.home(66+209*i-1055*u,501,1.44)
        for j in range(2):
            for i in range(24):
                x=790+i*91-(1350+j*330)*u
                self.pine(x,539,342+128*cos(i*9.3),["#437661","#16534e"][j])
        for x in [211,481,784,1031]:self.poly([(x,0),(x+61,0),(x-212,589),(x-428,589)],(255,238,162,38))
        self.rect(0,515,1280,207,"#447038")
        self.rect(0,578,1280,93,"#b5864a")
        for i in range(235):
            x=(i*33-u*2116)%1380-49
            self.rect(x,541+i%37,12,6,"#9db240")
            self.rect(x,626+i%39,14,5,"#926342")
            self.rect(x,663+i%51,22,11,"#184538")
        for i in range(47):
            x=(i*91-u*2116)%1777-210;y=135+142*sin(i*11)+75*cos(i+2*t)
            self.rect(x,y,5,5,GOLD)
        x=263+326*phase(t,1,10);y=606-11*abs(sin(7*t))*(1-phase(t,8,10))
        for side in (-1,1):
            k=sin(t*7)*side*(1-phase(t,8,10))
            self.rect(x+side*19+14*k-13,y-41,31,41,INK)
        self.rect(x-37,y-116,76,80,"#234457")
        self.rect(x-44,y-166,91,67,"#653526")
        self.rect(x-19,y-145,66,47,"#f5bc77")
        self.rect(x+23,y-136,9,14,INK)
        self.rect(x-57,y-173,102,16,"#be542a")
        self.rect(x-46,y-193,76,23,"#e9893d")
        self.rect(x-46,y-108,94,22,RED)
        for j in range(16):self.rect(x-48-j*7,y-103+8*sin(j*.6+6*t),8,19,RED)
        self.rect(x+36,y-89-f*64,22,70,INK);self.rect(x+35,y-37-f*104,25,26,SKIN)
        xx=2310-1577*u
        self.rect(xx,515,141,89,"#532e29")
        self.rect(xx+7,522,128,69,"#a4552e")
        for j in [11,109]:self.rect(xx+j,515,18,86,GOLD)
        self.rect(xx-4,466-46*f,150,50,"#60342a",12)
        self.rect(xx-4,498-46*f,150,12,GOLD)
        self.rect(xx+57,503,24,26,"#eab036")
        if f:
            self.glow(xx+49,480,211,k=f*1.8)
            self.poly([(xx+34,501),(xx-105,506-350*f),(xx+157,506-350*f),(xx+92,501)],(255,224,97,55))
            for j in range(28):
                self.star(xx+40+145*sin(j*8),493-((t*160+77*j)%303)*f,4+j%8,PAPER)
            xx-=88*f
            yy=478-132*f
            self.poly([(xx,yy-39),(xx+24,yy),(xx,yy+35),(xx-24,yy)],GOLD)
            self.poly([(xx,yy-39),(xx,yy+35),(xx-24,yy)],PAPER)
        self.im=self.im.resize((320,180),Image.Resampling.NEAREST).resize((1280,720),Image.Resampling.NEAREST)
    def stadium(self):
        t=self.t;scored=t>9.6
        self.grad(0,520,"#070d26","#7985a8")
        for x in [158,1100]:
            self.line([(x,256),(x,85)],INK,19)
            for i in range(11):self.e(x-74+i*15,86,6,8,PAPER)
            self.glow(x,86,127,PAPER,1.3)
        self.poly([(0,89),(181,154),(643,201),(1099,154),(1280,89),(1280,468),(0,468)],"#25344d")
        for j in range(1550):
            x=self.r.randrange(1280);y=self.r.randint(199,431)+5*sin(6*t+j)
            self.rect(x,y,10,8,self.r.choice([INK,PAPER,"#7186a0",RED if x>972 else "#cdced0"]))
        self.rect(0,412,1280,30,INK)
        self.grad(442,278,"#41845d","#174539")
        for i in range(10):self.rect(i*162,442,81,278,(0,20,22,27))
        self.line([(0,674),(1260,674)],PAPER,4)
        x=756 if t>4 else 902
        for j in range(17):self.line([(x+j*24,286),(x+j*24,501)],(226,228,244,115))
        for j in range(10):self.line([(x,286+j*23),(x+384,286+j*23)],(226,228,244,115))
        self.line([(x,501),(x,286),(x+384,286),(x+384,501)],PAPER,9)
        self.rect(47,35,422,57,INK,10)
        self.txt(257,64,("BJK    3 – 0    LEV     90+2" if scored else "BJK    2 – 0    LEV     90+1"),25)
        def player(x,y,s,n,c,step,arms):
            self.e(x,y,49*s,7*s,(0,0,0,95))
            for a in [-1,1]:
                px=x+a*step*58*s
                self.line([(x,y-89*s),(x+a*step*22*s,y-47*s),(px,y-9*s-20*abs(step)*s)],INK,19*s)
                self.line([(px-7*s,y-7*s-20*abs(step)*s),(px+21*s,y-7*s-20*abs(step)*s)],PAPER,9*s)
                self.line([(x+a*19*s,y-159*s),(x+a*52*s,y-(122+59*arms)*s),(x+a*74*s,y-(106+117*arms)*s)],SKIN,15*s)
            self.rect(x-30*s,y-179*s,61*s,91*s,c,10*s)
            for a in [-1,1]:self.rect(x+a*22*s-4*s,y-172*s,9*s,84*s,INK)
            self.e(x,y-199*s,22*s,26*s,SKIN);self.e(x,y-210*s,23*s,18*s,"#322236")
            self.txt(x,y-132*s,str(n),int(27*s),INK)
        if t<11.4:
            p=phase(t,4,8.5);k=phase(t,8.33,9.65)
            player(936+103*phase(t,8.57,9.75),503,.82,1,"#efaa38",0,k)
            for i in range(2):player(158+i*516,515,.62,4+i,RED,.46*sin(7*t+i),0)
            player(265+p*263,632,1.08,10,PAPER,sin(t*9)*(1-p)+sin(pi*phase(t,8,8.8)),phase(t,9.8,11))
            xx=305+p*269+522*k;yy=617-k*246-77*sin(pi*k)+109*phase(t,9.6,10.5)
            self.e(xx,627-129*k,21,5,(0,0,0,80))
            self.e(xx,yy,16,16,PAPER);self.e(xx+6*sin(t*12),yy,6,6,INK)
        else:
            for j in (-1,1,0):
                a=phase(t,11.4,14)
                player(640+j*(353-215*a),849+16*sin(7*t+j),2.62,10+j,PAPER,0,.64+.34*cos(t*3+j))
            for j in range(154):
                self.rect((j*83+33*sin(j+t))%1280,(j*97+t*149)%748,6,14,[PAPER,INK,GOLD][j%3])
    def frame(self,k):
        t=self.t
        if k=="kiyi":
            scene=dict(sky="day",rain=False,direction=1,speed=1,zoom=False,seconds=8,objects=[dict(kind="tram",color=RED)])
            frame=paint(scene,t)
            if 3<=t<5:
                x=640+(t/8*2-1)*560
                frame=frame.crop((int(x-300),350,int(x+300),687)).resize((1280,720))
            return frame
        if k=="kirmizi-araba-yol":self.road()
        elif k=="sabah-sisi":self.fisher()
        elif k=="gezgin-ve-sandik":self.forest()
        elif k=="fener-adasi":self.tower()
        elif k=="ilk-deneme":self.moon()
        elif k=="isiga-dogru":self.paper()
        elif k=="iyi-uykular":self.nap()
        elif k=="sonbahar-parki":self.park()
        elif k=="besiktas-zaferi":self.stadium()
        elif k in ("karli-daglar","manzara-penceresi"):self.room(k=="karli-daglar")
        else:raise ValueError("Bilinmeyen film")
        if k in ("karli-daglar","manzara-penceresi","sonbahar-parki","ilk-deneme","sabah-sisi"):
            f=phase(t,0,FILMS[k][1])
            factor={"karli-daglar":.14*f,"manzara-penceresi":.35*(1-f),"sonbahar-parki":.28*f,"ilk-deneme":.11*f,"sabah-sisi":.12*(1-f)}[k]
            ax=685;ay=354+97*sin(pi*f)
            w=int(1280*factor);h=int(720*factor)
            x=int(ax*factor);y=int(ay*factor)
            self.im=self.im.crop((x,y,1280-w+x,720-h+y)).resize((1280,720),Image.Resampling.BICUBIC)
        return self.im
