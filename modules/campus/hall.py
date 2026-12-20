"""Interpreted exhibition, services and reading furnishings. All are movable prototypes."""
from .model import *
from . import model as M

def journal(i):
    proto('主题书格'+str(i))
    r=random.Random(1140+i)
    base('wood',0,.125,.001,.839,.021,.371)
    base('oak',0,.001,.0,.842,.337,.031)
    base('alu',0,-.167,.002,.839,.012,.009)
    base('wood',-.407,-.004,.028,.025,.345,.363)
    base('wood',.407,-.004,.028,.025,.345,.363)
    base('light',0,-.129,.374,.707,.018,.016)
    x=-.381
    while x<.359:
        w=min(r.uniform(.024,.06),.389-x)
        if w<.014:break
        h=r.uniform(.223,.292);d=r.uniform(.19,.254)
        j=r.randrange(12)
        if .064<x<.16 or i==2 and -.33<x<-.1:
            x+=w;continue
        y=.086-d*.5+r.uniform(-.024,.02)
        base('book'+str(j),x+w*.5,y,.031,w-.002,d,h)
        if w>.022:
            label(str(r.randrange(28)),x+w*.5,y-d*.5-.001,.031+h*.5,w*.852,h*.98,0,3 if j in [1,2,4,5,7,9] else 4)
        base('paper',x+w*.5,y+.004,.03+h,w-.007,d-.015,.003)
        x+=w
    if i==2:
        for j in range(5):
            x=-.246+r.uniform(-.019,.019)
            base('book'+str(j+2),x,-.024,.031+j*.038,.207,.202,.036,r.uniform(-.077,.082))

def wall():
    for i in range(6):journal(i)
    group("22 馆舍/二层主题书墙")
    y=22.192
    titles=['东南大学','止于至善']
    for sign in [-1,1]:
        x=9.278*sign
        block('walnut',x,y,.0,4.328,.704,.144)
        base('wood',x,y,.126,4.271,.051,3.211)
        for j in range(6):
            b=x+(j-2.5)*.861
            block('oak',b,y,.126,.037,.771,3.183)
            base('bronze',b,y-.391,.12,.024,.031,3.207)
        solid(x,y,.021,4.318,.776,3.455)
        for col in range(5):
            u=x+(col-2)*.862
            for row in range(8):
                for s in (-1,1):
                    if s<0 and col in (1,2,3) and row in (3,4):continue
                    put('主题书格'+str((row+col*3+sign*2+s+6)%6),u,y+.201*s,.144+row*.39,pi if s>0 else 0)
        base('walnut',x,y-.172,1.312,2.547,.485,.782)
        base('wood',x,y-.412,1.343,2.489,.028,.713)
        label(titles[int(sign>0)],x,y-.434,1.704,1.992,.397,0,1)
        for h in [1.346,2.049]:base('bronze',x,y-.431,h,2.495,.017,.014)
        base('oak',x,y,3.259,4.387,.84,.102)
        base('anod',x,y,3.361,4.289,.775,.059)
        for k in range(16):
            u=x+.25*(k-7.5)
            base('wood',u,y,3.403,.064,.701,.092+.421*(1.-abs((k-7.5)/8))**2)
def printer():
    proto('文印终端')
    base('graphite',0,.0,.006,.662,.599,.08)
    base('ivory',0,.0,.079,.704,.685,.635)
    for h in [.126,.319,.511]:
        base('linen',0,-.346,h,.67,.026,.17)
        base('joint',0,-.359,h+.086,.249,.032,.038)
    base('graphite',0,0,.712,.699,.64,.196)
    base('ivory',.221,0,.711,.262,.681,.224)
    for x in [-.222,-.117,-.022,.08]:
        base('paint',x,-.012,.734,.009,.505,.018)
    base('white',0,0,.912,.736,.699,.074)
    base('anod',-.037,0,.986,.614,.619,.053)
    base('ivory',-.01,.096,1.04,.547,.377,.107)
    base('paper',.034,-.003,1.151,.297,.213,.018)
    part('anod',.159,-.377,1.019,.296,.052,.219,0,-.449)
    part('display',.159,-.412,1.027,.262,.031,.165,0,-.449)
    base('signal',.314,-.402,.978,.013,.013,.02)

def stations():
    printer()
    from .soundroom import position
    position()
    group("21 馆舍/自助文印与朗读亭")
    for sign in [-1,1]:
        for k in range(2):
            cx=sign*(13.616+k*.983)
            put('文印终端',cx,90.621,G)
            solid(cx,90.621,G,.751,.784,1.25)
        base('teal',14.24*sign,91.02,G+2.417,3.766,.168,.44)
        label('自助文印   PRINT',14.24*sign,90.922,G+2.648,2.317,.241,0,0)
    # Public information panels. All graphics follow the geometry; no stock screenshots.
    group("22 馆舍/大厅楼层导览")
    for s in (-1,1):
        x=s*16.34
        y=16.247
        block('anod',x,y,.011,1.007,.588,.138)
        block('graphite',x,y,.128,.869,.249,1.967)
        base('teal',x,y-.127,.434,.802,.028,1.582)
        label('馆舍导览',x,y-.15,1.833,.518,.116,0,0)
        for i,title in enumerate(['新书阅览','综合服务','报刊阅览','外文图书','自修室']):
            z=.617+.229*i
            base('light',x,y-.147,z-.074,.681,.009,.005)
            label(str(i+1)+'F    '+title,x,y-.152,z,.571,.076,0,0)
        base('light',x,y-.139,.324,.113,.022,.019)
def run():
    wall();stations()
