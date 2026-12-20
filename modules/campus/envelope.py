"""Perimeter curtain walls, tower caps, north portico and two library annexes.
A facade is drawn left-to-right as seen from outside, local +Y is the interior.
"""
from .model import *
C=T/2
L=32.08;H=T-L
F=61.95
def curtain(p,t,z,top,panes=None,kind="upper",door=False,blinds=False,rail=False,sill=True):
    d=dist(p,t);a=atan2(t[1]-p[1],t[0]-p[0])
    n=panes or max(1,round(d/1.36))
    u=d/n
    def slab(m,along,into,z,w,d,h):
        return base(m,*offset(*p,a,along,into),z,w,d,h,a)
    lo=z+(.4 if sill else .072)
    if sill:
        slab('ash',d/2,-.095,z-.28,d,.508,.69)
        slab('alu',d/2,-.135,z+.402,d,.624,.059)
        slab('anod',d/2,-.286,z-.316,d,.179,.051)
    else:slab('alu',d/2,0,z,d,.197,.076)
    trans=top-.59
    gate=2.69 if door else 0
    za=z+gate if door else lo
    slab(kind,d/2,0,za,d-.037,.029,top-za-.071)
    if door:
        slab('inox',d/2,0,z+gate-.186,d,.28,.195)
        for k in [-1,1]:
            slab('inox',d/2+k*(d/2-.076),0,z,.133,.26,gate)
            slab('plate',d/2+k*d*.348,.073,z+.06,d*.278,.032,gate-.23)
            for r in [.218,.49]:slab('inox',d/2+k*d*r,.067,z,.043,.068,gate-.18)
            for h in [.09,1.12,2.414]:slab('cream',d/2+k*d*.348,.052,z+h,d*.26,.054,.065)
            fence(offset(*p,a,d/2+k*d*.208),offset(*p,a,d/2+k*d*.5),z,.16,gate)
    else:fence(p,t,z,.155,top-z)
    for j in range(n+1):
        slab('anod',u*j,0,za,.074,.182,top-za)
        slab('alu',u*j,-.1,za,.053,.03,top-za)
    for h in [trans,top-.094]+([] if door else [lo+.486]):
        slab('anod',d/2,-.026,h,d,.157,.072)
    if blinds:
        for j in range(n):
            if rng.random()<.51:
                drop=rng.uniform(.43,min(3.36,top-za-.26))
                if z==0 and p[1]>92.93 and 30<(p[0]+t[0])/2<46:drop=min(.76,drop)
                slab(rng.choice(['screen','linen','linen']),u*(j+.5),.326,top-drop-.135,u-.067,.034,drop)
                slab('alu',u*(j+.5),.326,top-drop-.135,u-.06,.043,.048)
    if rail:
        for k in range(3):slab('inox',d/2,-.459,z+.79+k*.198,d,.041,.04)
        for j in range(n+1):slab('alu',u*j,-.433,z+.36,.035,.063,.94)
def cornice(p,t,z=19.85,over=3.53,lattice=True):
    a=atan2(t[1]-p[1],t[0]-p[0]);d=dist(p,t)
    def putb(m,x,y,b,w,v,h):
        base(m,*offset(*p,a,x,y),z+b,w,v,h,a)
    putb('ash',d/2,over/2+.281,-.06,d,over+.54,.578)
    putb('anod',d/2,.132,-.104,d,.100,.055)
    putb('alu',d/2,.196,.493,d,.312,.086)
    if lattice:
        n=round(d/1.34)
        for x in span(0,d,n):putb('ash',x,.36,.544,.333,.54,1.117)
        putb('ash',d/2,.36,1.51,d,.608,.323)
        putb('alu',d/2,.36,1.833,d,.665,.072)
def pier(x,y,a,z=G,t=19.86):
    for u in [-.96,.96]:
        p=offset(x,y,a,u)
        block('ash',*p,z,1.483,3.97,t-z,a,.018)
        base('base',*p,z,1.524,4.02,.464,a)
        base('alu',*offset(*p,a,0,-1.988),z+.484,1.459,.025,.043,a)
    base("cement",*offset(x,y,a,0,.26),z,.146,3.72,t-z,a)
    base("ash",*offset(x,y,a,0,-1.59),t-2.235,.151,3.65,2.235,a)
    base("alu",*offset(x,y,a,0,-3.418),t-2.235,.159,.022,2.241,a)
def suspended(p,a,low=2.88):
    x,y=p
    base("ash",x,y,low,2.006,3.216,17.63-low,a,.017)
    base("paint",x,y,low-.04,2.042,3.242,.087,a)
    base("alu",x,y,17.592,2.065,3.255,.089,a)
    for m,y0,w,d,h in [('ash',-1.69,1.19,.16,1.182),('anod',-1.793,1.036,.062,1.036),('mirror',-1.846,.96,.049,.96)]:
        base(m,*offset(x,y,a,0,y0),15.827-h*.5,w,d,h,a)
def tower(x,y,small=False):
    w=9.27 if not small else 5.83;d=10.32 if not small else 6.28
    top=26.47 if not small else 15.91
    # Main corners are enclosed service cores. Bands and glazing continue around the returns.
    block("ash",x,y,G,w,d,top-G,0,.025)
    base("base",x,y,G,w+.16,d+.16,.558)
    for a in (0,pi*.5,pi,-pi*.5):
        width,deep=(d,w) if abs(cos(a))<.1 else (w,d)
        def p(m,b,f,z,w0,d0,h):base(m,*offset(x,y,a,b,-deep/2-f),z,w0,d0,h,a)
        if abs(cos(a))>.99 and not small:
            for s in (-1,1):
                p('joint',s*.743,.049,G+.39,.947,.114,top-G-.49)
                p('darkpane',s*.743,.117,G+.4,.696,.08,top-G-.884)
                for z in Z:p('anod',s*.743,.193,z+.41,.846,.088,.173)
                for dx in [-.37,.37]:p('alu',s*.743+dx,.173,G+.359,.039,.04,top-G-.69)
        elif abs(cos(a))<.1:
            p('anod',0,.061,G+.48,width*.27,.111,top-G-.69)
            for z in span(G+.515,top-.311,round((top-G)/1.22)):
                p('darkpane',0,.121,z-.566,width*.25,.048,1.112)
            p('alu',0,.17,G+.56,.063,.056,top-G-.86)
        for s in [-1,1]:
            p('ash',s*(width/2-.343),.059,G+.499,.659,.214,top-G-.412)
            p('cement',s*(width/2-.70),.012,G+.49,.058,.035,top-G-.49)
    for m,b,e,h in [('base',-.386,.15,.27),('ash',-.165,1.4,.427),('ash',.241,2.19,.516),
                     ('alu',.749,2.31,.091),('roof',.833,1.984,.066)]:
        base(m,x,y,top+b,w+e,d+e,h,0,.017)
    for a in [0,pi/2,pi,3*pi/2]:
        u,v=(w,d) if abs(cos(a))>.5 else (d,w)
        base('ash',*offset(x,y,a,0,-v/2-.747),top+.896,u+1.76,.26,.6,a)
        base('alu',*offset(x,y,a,0,-v/2-.747),top+1.495,u+1.81,.321,.068,a)
def corners():
    group("02 北面与东西立面/四角竖向交通核")
    for s in [-1,1]:
        for y in [3.945,T-3.945]:tower(s*60.656,y)
def north():
    group('02 北面与东西立面/北门石柱')
    y=T-3.44
    cornice((56.1,T+2.15),(-56.1,T+2.15),over=8.61)
    for s in [-1,1]:
        for i in range(7):
            x=s*(6.65+8.25*i)
            pier(x,T-1.995,pi)
        for i in range(6):
            x=s*(10.775+i*8.25)
            suspended((x,T-2.53),pi,2.87)
            for j,z in enumerate(Z[:-1]):
                if j==0 and i>=1:
                    block('ash',x,y+.86,G,8.27,1.99,-G)
                    base('base',x,y+1.869,G,8.26,.13,.496)
                    base('ash',x,y+1.9,-.15,8.28,.593,.24)
                    base('anod',x,y+1.97,G+1.64,2.592,.23,2.395)
                    base('darkpane',x,y+2.09,G+1.74,2.444,.055,2.154)
                    for dx in (-.414,.414):base('inox',x+dx,y+2.15,G+1.674,.047,.076,2.25)
                else:curtain((x+4.125,y),(x-4.125,y),z,Z[j+1],7,blinds=j>0,rail=j>0)
    group('02 北面与东西立面/一层北门')
    for j,z in enumerate(Z[:-1]):
        curtain((6.65,y),(-6.65,y),z,Z[j+1],10,'plate' if j<2 else "upper",door=j==0,sill=j!=0)
    base("ash",0,y+.8,-.5,13.37,3.35,.942)
    base("ash",0,y+.89,4.33,13.37,3.38,.718)
    base("ash",0,y+1.4,5.05,6.09,1.51,11.23)
    base("alu",0,y+1.4,16.28,6.215,1.56,.107)
    base("anod",0,y+.642,-2.685,9.46,.24,.81)
    label("李文正图书馆    ·    北门",0,y+.775,-2.288,6.89,.546,pi,1)
    for x in span(-6.2,6.2,6):
        part("tube",x,y+1.48,-.545,1.24,.197,.057)
def sides():
    group('02 北面与东西立面/侧山墙与高窗')
    for s in [-1,1]:
        a=s*pi*.5
        for lo,hi in [(8.856,L),(H,T-8.856)]:
            n=3;u=(hi-lo)/n
            for y in span(lo,hi,n):
                p,t=((s*F,y-s*u/2),(s*F,y+s*u/2))
                for j,z in enumerate(Z[:-1]):
                    curtain(p,t,z,Z[j+1],7,blinds=True,rail=True)
                suspended((s*62.69,y),a,2.78)
            for i in range(n+1):
                y=lo+u*i
                if i==0 and lo<10 or i==n and hi>T-10:continue
                pier(s*63.37,y,a)
        for j in range(4,5):
            for y in span(L,H,4):
                curtain((s*F,y-s*(H-L)/8),(s*F,y+s*(H-L)/8),Z[j],Z[j+1],6,blinds=True)
        cornice((s*67.14,C-s*(C-8.86)),(s*67.14,C+s*(C-8.86)),over=7.77)
        base("ash",s*63.48,C,14.524,3.13,H-L,.759)
        base('alu',s*63.66,C,19.454,4.03,H-L,.446)
        for y in span(L,H,5):
            base('ash',s*63.32,y,10.08,2.823,.846,9.78)
            base('base',s*64.747,y,10.15,.056,.155,9.653)
    corners();north()


def stairs_annex(s):
    group("03 东西配楼/外阶与遮檐")
    for i in range(37):
        x=98.45+.356*i
        z=-(i+1)*(5.56/38)
        base('scarp',s*x,C,G-.109,.36,8.858,z-G+.091)
        base('tread',s*x,C,z-.056,.393,8.938,.056,0,.009)
        base('joint',s*(x+.196),C,z-.059,.021,8.96,.008)
    base("ash",s*97.09,C,G-.047,2.367,8.912,5.607)
    walk(s*95.9,s*98.26,C-4.45,C+4.45,0)
    walk(s*98.26,s*111.66,C-4.45,C+4.45,0,G,0)
    for k in (-1,1):
        y=C+k*4.638
        v=[(s*x,y+t,z) for t in [-.236,.236] for x,z in [(96,G-.1),(111.75,G-.1),(111.75,G+.96),(98.26,.96),(96,.96)]]
        f=[[0,1,2,3,4],[9,8,7,6,5]]+[[j,j+5,(j+1)%5+5,(j+1)%5] for j in range(5)]
        faces('scarp',v,f if s>0 else [l[::-1] for l in f])
        solid(s*103.838,y,G,15.76,.473,6.58)
        rod("inox",(s*98.26,y,1),(s*111.75,y,G+1),.059,14)
        base('ash',s*97.12,y,.936,2.32,.542,.088)
    base("ash",s*96.922,C,4.26,3.395,10.78,.516)
    base("alu",s*96.922,C,4.764,3.476,10.887,.093)
def annexes():
    for s in (-1,1):
        group('03 东西配楼/'+('东配楼' if s>0 else '西配楼'))
        a=s*pi*.5
        for k in [-1,1]:
            tower(s*94.221,C+k*(C-L-1.792),True)
            y=C+k*(C-L)
            for x in span(62,91.334,4):
                for j in range(4):
                    if j<2 or x<74:
                        curtain(((x+k*s*3.668)*s,y),((x-k*s*3.668)*s,y),Z[j],Z[j+1],5,blinds=True,rail=j>0)
                    else:
                        base('ash',s*x,y,Z[j],7.348,.519,Z[j+1]-Z[j])
                        for u in [-1.794,1.794]:
                            base("anod",s*(x+u),y+k*.28,Z[j]+.98,2.659,.248,2.82)
                            base("darkpane",s*(x+u),y+k*.42,Z[j]+1.079,2.514,.07,2.61)
                            base("alu",s*(x+u),y+k*.47,Z[j]+1.032,.067,.088,2.76)
                        solid(s*x,y,Z[j],7.342,.53,Z[j+1]-Z[j])
            for j in range(5):
                x=s*(62+j*7.33)
                base("ash",x,y+k*.459,G,.951,1.684,Z[4]-G)
                solid(x,y+k*.459,G,.962,1.71,Z[4]-G)
            cornice((s*(77+16*s*k),y+k*2.),(s*(77-16*s*k),y+k*2.),Z[4],over=2.06,lattice=False)
            x=s*95.897
            for u in [9.378]:
                yy=C+k*u
                block("ash",x,yy,G,.89,6.837,Z[4]-G)
                for e in [-1,1]:
                    base("anod",x+s*.453,yy+e*.957,5.577,.079,.935,3.746)
                    base("darkpane",x+s*.509,yy+e*.957,5.653,.064,.768,3.567)
                    base("alu",x+s*.56,yy+e*.957,5.673,.025,.055,3.55)
            for y1 in [C+k*6.28,C+k*3.745]:
                block('ash',s*96.226,y1,G,1.586,1.162,Z[4]-G)
        for j in range(4):
            if j==0:
                block('ash',s*95.88,C,G,.64,13.335,5.56)
                continue
            curtain((s*95.893,C-6.122*s),(s*95.893,C+6.122*s),Z[j],Z[j+1],10,'plate' if j==1 else 'upper',door=j==1,sill=j>1)
        base('ash',s*96.527,C,13.998,1.813,H-L,.964)
        cornice((s*98.376,C-17.941*s),(s*98.376,C+17.941*s),Z[4],over=4.25)
        for k in (-1,1):
            for j in range(4):
                z=Z[j]
                curtain((s*F,C+k*10.3-s*5.94),(s*F,C+k*10.3+s*5.94),z,Z[j+1],7,'plate',blinds=False)
        for j in range(4):
            curtain((s*F,C-4.36*s),(s*F,C+4.36*s),Z[j],Z[j+1],6,'door',True,False,False,False)
        stairs_annex(s)
def court_outline(s):
    arc=pts(lambda a:(s*(44.618-4.92*math.cos(a)),C+16.29*math.sin(a)),-pi/2,pi/2,18)
    loop=[(s*12.56,23.79),(s*44.618,23.79),*arc,(s*44.618,T-23.79),(s*12.56,T-23.79)]
    return orient(Polygon(loop))
def courtyards():
    for s in (-1,1):
        group('04 双庭院/'+('东庭弧墙' if s>0 else '西庭弧墙'))
        poly=court_outline(s)
        # Interior of the loop is outside the building, hence clockwise facade order.
        for p,t in edges(poly):
            d=dist(p,t)
            div=round(d/7.99) if d>7.99 else 1
            if d>40:div=5
            points=pts(lambda u:(p[0]+(t[0]-p[0])*u,p[1]+(t[1]-p[1])*u),0,1,div)
            for k,(l,r) in enumerate(zip(points,points[1:])):
                spine=d>40
                for j in range(5):
                    if j==1 and s<0 and abs(l[1]-23.79)<.01 and abs(r[1]-23.79)<.01:continue
                    gate=j==0 and (spine and k==2 or 29<d<35 and k==1)
                    if d<6.5 and j>0:
                        a=atan2(l[1]-r[1],l[0]-r[0])
                        line('ash',l,r,Z[j],.475,Z[j+1]-Z[j],.116)
                        fence(l,r,Z[j],.46,Z[j+1]-Z[j])
                        line('joint',l,r,Z[j]+.215,.5,.078,.023)
                        if d>1.9:
                            for x in (0.,):
                                x0,y0=offset((l[0]+r[0])/2,(l[1]+r[1])/2,a,x,-.254)
                                base("darkpane",x0,y0,Z[j]+1.208,1.25,.076,2.757,a)
                                base("alu",x0,y0,Z[j]+1.238,.046,.12,2.685,a)
                    else:
                        curtain(r,l,Z[j],Z[j+1],None,'plate' if spine else 'upper',gate,not spine and d>15,False,not gate)
                if d>=6.5:
                    block("ash",*l,G,.708,.784,19.91-G)
                line('ash',l,r,19.655,.764,1.044,.268)
                line('alu',l,r,20.699,.777,.096,.285)
        group('04 双庭院/雨水花园')
        paving('court',poly,G-.011,.175)
        for a,y,r in [(21.16,33.3,3.74),(33.35,40.1,3.1),(29.71,61.46,5.36)]:
            x=s*a
            bed=Point(x,y).buffer(r,quad_segs=14)
            paving("ash",bed,G+.418,.48)
            paving("soil",bed.buffer(-.286),G+.445,.058)
            solid(x,y,G,1.485*r,1.485*r,.416)
            put("乔木",x,y,G+.427,rng.uniform(0,6.28),r*.538)
            solid(x,y,G,.52,.52,8)
            for b in span(0,2*pi,round(9*r)):
                put("庭灌",x+cos(b)*(r-.656),y+sin(b)*(r-.656),G+.416,rng.uniform(0,pi*2),rng.uniform(.47,.85))
        water=rect(min(19*s,34*s),49.9,max(19*s,34*s),55.651)
        paving("base",water,G+.129,.177)
        paving("water",water.buffer(-.268),G+.161)
        solid(s*26.5,52.776,G,15.,5.75,.52)
        for x in span(21.,33.,8):
            base('scarp',s*x,51.62,G+.105,1.26,1.094,.109)
        for j in range(25):
            u=j*2*math.pi/25
            put('长春花乙',s*21.16+3.017*math.cos(u),33.3+3.017*math.sin(u),G+.428,u,1.927)
        for y in [28.32,44.9,57.76,68.34]:
            for x in [18,36]:
                put("长凳",s*x,y,G-.004,s*pi*.5)
                solid(s*x,y,G,.61,2,.92)

