"""Run the original south portico builders on a portable geometry adapter."""
from .model import *
from types import SimpleNamespace,ModuleType
from importlib.util import spec_from_file_location,module_from_spec
import sys

def load_portico():
    mod=ModuleType('_native')
    kit=ModuleType('_native.kit')
    kit.rnd=random.Random(19920606)
    kit.group=lambda s:group('01 南入口/'+s.split('/')[-1])
    kit.centers=span
    kit.pi=pi
    kit.Path=Path
    kit.rod=lambda n,m,p,t,r,nv=12:rod(m,p,t,r,min(nv,12))
    kit.cylinder=lambda n,m,x,y,z,r,h,*a:column(m,x,y,z-h/2,r,h)
    def box(n,m,x,y,z,w,d,h,r=0,rot=None,col=None,seg=2):
        if n in ('室内远墙','层间楼板','屋顶阴影','台基','侧边体量','广场垫层','远景草坪'):return
        if n in ('平移门','门片边框','门片不锈钢边','防撞贴','绿色导引') and y>3.64:
            x+=math.copysign(1.65,x)
        if n=='阅览区条灯':return
        rx,ry,a=rot or (0,0,0)
        part(m,x,y,z,w,d,h,a,rx,ry,r=r)
    kit.box=box
    def wall(n,m,l,r,y,z,t,nx,nz,depth=.09,gap=.009,radius=.003):
        for x in span(l,r,nx):
            for u in span(z,t,nz):box(n,m,x,y+depth/2,u,(r-l)/nx-gap,depth,(t-z)/nz-gap,radius)
    def grid(n,m,l,r,u,v,z,nx,ny,depth=.056,gap=.006,radius=.002):
        for x in span(l,r,nx):
            for y in span(u,v,ny):box(n,m,x,y,z-depth/2,(r-l)/nx-gap,(v-u)/ny-gap,depth,radius)
    kit.grid=grid;kit.wall=wall
    mod.kit=kit;mod.__path__=[]
    sys.modules['_native']=mod;sys.modules['_native.kit']=kit
    for key in ('skin','lobby','stairs'):
        spec=spec_from_file_location('_native.'+key,ROOT/'modules'/'portico'/(key+'.py'))
        child=module_from_spec(spec);spec.loader.exec_module(child)
        setattr(mod,key,child)
    return mod

def sign():
    group("01 南入口/黑金砂与镀金题字")
    part('black',0,2.499,7.365,8.248,.178,1.806,r=.026)
    for x in (-4.097,4.097):part('anod',x,2.446,7.373,.046,.124,1.812)
    for z in (6.457,8.267):part('bronze',0,2.459,z,8.23,.116,.025)
    for x in span(-4.1,4.1,5):part('anod',x,2.942,7.877,.116,.87,.897)
    contours=json.loads((ROOT/'assets'/'门额轮廓.json').read_text(encoding='utf8'))
    outline=Polygon()
    for c in contours:
        outline=outline.symmetric_difference(Polygon([(x*.01707,y*.0175) for x,y in c]).buffer(0))
    paving('gold',outline,0,.044,lambda x,y,b:(x,2.346-b,7.361+y))

def run():
    src=load_portico()
    src.skin.skin(6);src.skin.canopy()
    src.stairs.stairs(6)
    src.lobby.curtain(-4.93,4.93,5,3.633,True)
    for s in [-1,1]:
        src.lobby.curtain(*sorted([8.365*s,13.187*s]),3,3.633)
    sign()
    group("01 南入口/石材平台与梯侧")
    base("cement",0,-2.35,-5.77,28.5,11.89,5.68)
    walk(-14.2,14.2,-8.3,5.68,0)
    z=0;y=-8.30
    for i,(count,landing) in enumerate(src.stairs.flights):
        d=count*.354;h=count*.139
        w=10.825 if i<2 else 16.34
        walk(-w,w,y+.33,y+.33-d,z,z-h)
        y-=d;z-=h
        if landing:
            ww=10.825 if i==0 else 16.34
            walk(-ww,ww,y+.33,y+.33-landing,z)
            y-=landing
    for s in (-1,1):
        for i in range(1,7):
            solid(s*(6.65+8.25*i),2,G,3.43,4.,25.48)
        solid(s*6.65,2,0,3.43,4,19.9)
        solid(s*7.8,3.627,0,12.3,.15,8.39)
        solid(s*35.525,3.44,G,42.27,.15,25.53)
        solid(s*7.3,3.4,8.34,14.6,.23,11.54)
        solid(s*13.826,-4.11,0,.657,8.42,2.1)
        solid(s*12.69,-10.84,G,3.71,5.71,7.0)
        solid(s*13.65,-17.72,G,5.56,8.023,4.76)
        solid(s*14.24,-2.3,G,.16,12,5.58)
        base("cement",s*12.674,-10.767,-5.585,3.675,5.734,5.41)
        for z in span(G,1.351,7):part("wall",s*14.452,-10.739,z,.19,5.708,.981,r=.007)
        for x in span(10.848,14.54,3):
            for z in span(G,1.351,7):part("scarp",s*x,-13.661,z,1.222,.114,.981,r=.006)
        part("ash",s*12.68,-10.715,1.376,3.756,5.922,.072,r=.007)
        base('scarp',s*12.68,-10.735,-.199,3.679,5.724,1.54)
        part("cement",s*13.631,-17.733,-3.182,5.436,7.909,4.574)
        for x in span(10.831,16.34,5):
            for z in span(-4.172,-.856,3):part("scarp",s*x,-21.684,z,1.092,.089,1.095,r=.005)
        for y in span(-21.72,-13.72,7):
            for z in span(G,-.868,4):part("ash",s*16.336,y,z,.134,1.134,1.164,r=.005)
        part("ash",s*13.631,-17.708,-.846,5.529,8.042,.081,r=.006)
        for y in (-4.8,.25,3.10):
            x=s*(12.39 if y<0 else 4.28 if y<1 else 9.38)
            put('苏铁',x,y,0,rng.random()*pi*2,.88 if y<0 else 1)
            solid(x,y,0,.72,.72,1.3)
    solid(0,3.65,G,29,.2,5.56)
    base("scarp",0,3.567,G,28.57,.207,5.46)
    base("paint",0,6.4,8.27,26.75,6.28,.352)
    for x in span(-12.3,12.3,9):
        for yy in [4.9,7.3]:part('tube',x,yy,8.242,1.26,.14,.042)
    block("wall",0,3.66,8.294,26.74,.31,1.5)

