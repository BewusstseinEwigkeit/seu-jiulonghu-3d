"""Full-scale bicycles, planting and roof services. Reused geometry in object space."""
from .model import *
from . import model as M

def hoop(m,x,y,z,r,width,n=36,k=6,arc=(0,2*pi),flat=False):
    """Bent round tube, in the wheel plane or the horizontal plane."""
    v=[];f=[]
    for j in range(n+(arc[1]-arc[0]<2*pi-.001)):
        t=arc[0]+(arc[1]-arc[0])*j/n
        for i in range(k):
            a=i*2*pi/k;d=r+width*cos(a);b=width*sin(a)
            v.append((x+d*cos(t),y+d*sin(t),z+b) if flat else (x+d*cos(t),y+b,z+d*sin(t)))
    for j in range(n):
        s=j*k;o=(s+k)%len(v)
        for i in range(k):
            f0=[s+i,s+(i+1)%k,o+(i+1)%k,o+i]
            f.append(f0[::-1] if flat else f0)
    faces(m,v,f)
def cable(mat,points,r=.0035,n=6):
    for a,b in zip(points,points[1:]):rod(mat,a,b,r,n)

def bike(idx):
    c=['sunpaint','lagoon','snowpaint','oxblood'][idx]
    proto('单车'+str(idx))
    h=.327;L=.521;hub=(.0,0,.308);saddle=(-.121,0,.803+.015*idx)
    for side in (-1,1):
        x=L*side
        hoop('rubber',x,0,h,.307,.0196,42,8)
        hoop('alo',x,0,h,.29,.0105,42,6)
        hoop('graphite',x,0,h,.277,.0046,38,5)
        rod('alu',(x,-.077,h),(x,.077,h),.023,10)
        for j in range(24):
            t=2*pi*j/24+.114*idx
            rod('inox',(x,.037*(-1)**j,h),(x+.282*cos(t),0,h+.282*sin(t)),.0017,4)
        for sign in [-1,1]:
            pt=(x,sign*.062,h)
            if side<0:
                rod(c,pt,hub,.012)
                rod(c,pt,(-.097,sign*.025,.681),.011)
                rod('alo',pt,(-.592,sign*.073,.706),.006,5)
            else:
                cable(c,[pt,(.466,.052*sign,.411),(.394,.027*sign,.643)],.016,8)
            rod('alu',pt,(x+side*.307,sign*.027,.498),.005,5)
        hoop('anod' if idx==3 else c,x,0,h,.349,.0186,22,6,(.234,2.882))
        hoop('alu',x,.002,h,.367,.0037,21,5,(.234,2.882))
    rod(c,hub,(-.104,0,.718),.023,10)
    rod('inox',(-.104,0,.718),saddle,.014)
    cable(c,[(-.035,0,.4),(.047,0,.417),(.366,0,.689)],.033,10)
    if idx in (1,3):rod(c,(-.097,0,.673),(.378,0,.754),.018,9)
    rod(c,(.398,0,.633),(.344,0,.847),.027,9)
    rod('alo',(.344,0,.847),(.327,0,.966),.015)
    rod('anod',(.327,0,.966),(.397,0,1),.016)
    rod('graphite',(.396,-.131,1),(.396,.131,1),.014)
    for s in (-1,1):
        pt=(.319,s*.182,1.028)
        rod('graphite',(.396,s*.131,1),pt,.014)
        rod('rubber',pt,(.257,s*.284,1.029),.0175,10)
        rod('alu',(.356,s*.177,1.022),(.296,s*.254,.993),.006)
        cable('rubber',[(.342,s*.183,1),(.457,.135*s,.936),(.47,.11*s,.814),(.378,s*.029,.71)])
        rod('alu',(-.777,.069*s,.708),(-.348,.069*s,.708),.009)
        rod('anod',(-.348,.069*s,.708),(-.102,.019*s,.682),.007)
    for x in span(-.782,-.346,7):rod('alu',(x,-.073,.708),(x,.073,.708),.006)
    base('hot',-.761,0,.638,.041,.101,.054)
    z=saddle[2]
    for x,w,d in [(-.18,.141,.197),(-.105,.119,.117),(-.04,.108,.061)]:
        part('rubber',x,0,z+.029,w,d,.062,0,0,0,12)
    hoop('graphite',0,-.069,.308,.093,.013,24)
    rod('graphite',(0,-.111,.308),(0,.111,.308),.022)
    for sign in (-1,1):
        a=.876+idx*.98
        p=(.149*cos(a)*sign,.081*sign,.308+.149*sin(a)*sign)
        rod('alo',(0,.081*sign,.308),p,.012)
        base('rubber',p[0],.136*sign,p[2]-.012,.094,.139,.026)
        base('mustard',p[0]+.048,.136*sign,p[2]-.007,.005,.104,.014)
        rod('graphite',(0,-.063,.308+sign*.087),(-.521,-.063,.327+sign*.041),.005)
    rod('anod',(-.29,.032,.32),(-.367,.185,.004),.009)
    base('graphite',-.361,.18,.002,.092,.056,.011)
    base('void',-.391,0,.531,.105,.078,.139)
    if idx!=3:
        base('graphite',.591,0,.705,.246,.306,.029)
        for sign in (-1,1):
            rod('anod',(.396,.165*sign,.926),(.736,.165*sign,.926),.009)
            rod('anod',(.565+.171*sign,-.165,.926),(.565+.171*sign,.165,.926),.009)
            for i in span(-1,1,10):
                rod('graphite',(.59+.121*i,.148*sign,.727),(.566+.17*i,.165*sign,.926),.0029,4)
                rod('graphite',(.59+.121*sign,.148*i,.727),(.566+.17*sign,.165*i,.926),.0029,4)
            rod('anod',(.398,.029*sign,.714),(.643,.106*sign,.707),.009)
        base(c,.734,0,.769,.017,.122,.096)
        base('cream',.744,0,.797,.005,.094,.015)

def parking():
    for i in range(4):bike(i)
    rnd=random.Random(42038)
    group('10 北园/自行车停放区')
    for s in [-1,1]:
        for x,y,n,edge in [(s*54.14,106.216,23,.02),(s*103.57,31.72,10,.037),(s*103.14,64.97,9,.037)]:
            z=G-edge+.002
            for k in [-1,1]:
                base('cream',x,y+k*1.078,z,n*.771,.057,.003)
                base('cream',x+k*n*.3825,y,z,.063,2.175,.003)
            for j in range(n):
                if rnd.random()<.174:continue
                a=pi*.5+rnd.uniform(-.192,.213)
                if rnd.random()<.302:a+=pi
                u=x+.767*(j-.5*(n-1))+rnd.uniform(-.044,.044)
                v=y+rnd.uniform(-.172,.208);size=rnd.uniform(.93,1.071)
                put('单车'+str(rnd.choices([0,1,2,3],[4,3,2,2])[0]),u,v,z,a,size)
                solid(u,v,z,1.66,.386,1.033,a)

def beds():
    rnd=random.Random(1902)
    group('13 校园植被/庭荫下层')
    for s in [-1,1]:
        for x,y,r,z in [(21.16,33.3,3.74,.441),(33.35,40.1,3.1,.441),(29.71,61.46,5.36,.441)]:
            for j in range(round(r*17)):
                d=rnd.uniform(.41,r-.566);a=rnd.uniform(0,2*pi)
                bx=s*x+d*cos(a);by=y+d*sin(a)
                put('花丛'+str(rnd.randrange(3)) if j%3 else '地被'+str(rnd.randrange(4)),bx,by,G+z-.022,
                    rnd.random()*2*pi,rnd.uniform(1.183,2.498))
            for j in range(round(r*6)):
                a=j*2*pi/round(r*6)
                put('绿篱'+str(j%3),s*x+(r-1.075)*cos(a),y+(r-1.075)*sin(a),G+z-.037,a,rnd.uniform(.725,1.318))
        for y in [102.77,114.32,123.88,136.76]:
            for x in [15.52,21.43,27.02,32.485,46.27,55.55,65.07]:
                for k in range(9):
                    put('地被'+str(k%4) if k%2 else '花丛'+str(k%3),s*x+rnd.uniform(-1.29,1.29),y+rnd.uniform(-1.168,1.168),
                        G+.177,rnd.random()*2*pi,rnd.uniform(1.35,2.43))
        for k in range(87):
            put('地被'+str(k%4),s*rnd.uniform(17.015,47.77),rnd.uniform(-24.11,-22.97),G+.713,rnd.random()*2*pi,rnd.uniform(1.51,3.03))

def equipment():
    # Air-handler bodies, rotors and protective guards are now a single shared master.
    group("07 屋顶/管道与风帽")
    for k in range(2):
        x=-42.142+.412*k
        rod('alu',(x,74.638,20.841),(x,91.164,20.841),.139)
        for y in [74.848,77.615,80.335,82.923,85.604,88.286,90.959]:
            base('cement',x,y,20.412,.44,.243,.295)
            rod('anod',(x,y-.039,20.841),(x,y+.039,20.841),.154)
    for u in (-1,1):
        for x,y in [(u*9.9,35.757),(u*9.9,38.585),(u*50.991,34.277),(u*50.991,62.517)]:
            base('ash',x,y,20.371,1.368,1.831,.571)
            for i in range(8):base('anod',x,y,20.943+.049*i,1.417,1.86,.023)
            base('alu',x,y,21.343,1.462,1.926,.106)
    for x in [-65.02,65.02]:
        for y in [8.611,87.949]:
            column('inox',x,y,20.376,.075,1.552,12)
            column('alu',x,y,21.91,.026,1.733,8)
            for i in [-1,1]:
                rod('inox',(x,y,21.76),(x,y+1.571*i,20.478),.018)

def run():
    parking();beds();equipment()
