"""Shared metre model. The same structural parts drive Blender, WebGL and navigation."""
from collections import defaultdict
from math import atan2, hypot, sqrt, sin, cos, pi, dist, ceil
from pathlib import Path
import random, json, math
import shapely as sh
from shapely.geometry import Polygon, LineString, box as rect, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[2]
Z=(-5.56,0.,4.91,9.90,14.88,19.85)
G=Z[0]
T=96.56
rng=random.Random(110606)
def new_batch():
    return dict(parts=[],surface=[],puts=[],signs=[])
def reset():
    global batch
    world.clear()
    world.update(groups={},lib={},collision=[],nav=[],water=[],info={},views=[])
    rng.seed(110606)
    group("校区")
world={}
def group(name):
    global batch
    batch=world["groups"].setdefault(name,new_batch())
def proto(name):
    global batch
    if name in world["lib"]:raise KeyError(name)
    batch=world["lib"][name]=new_batch()
def q(x):return round(float(x),5)
def part(m,x,y,z,w,d,h,yaw=0,rx=0,ry=0,shape=0,r=0):
    if min(w,d,h)<=0:raise ValueError((m,x,y,z,w,d,h))
    a=[m,q(x),q(y),q(z),q(w),q(d),q(h)]
    if yaw or rx or ry or shape or r:a+=[q(yaw),q(rx),q(ry),shape,q(r)]
    batch['parts'].append(a)
    return a
def base(m,x,y,z,w,d,h,a=0,r=0):
    return part(m,x,y,z+h*.5,w,d,h,a,r=r)
def extent(m,x0,x1,y0,y1,z,h,r=0):
    return base(m,(x0+x1)/2,(y0+y1)/2,z,abs(x1-x0),abs(y1-y0),h,r=r)
def column(m,x,y,z,r,h,n=12):
    part(m,x,y,z+h/2,2*r,2*r,h,shape=n)
def rod(m,p,t,r,n=8):
    x,y,z=[b-a for a,b in zip(p,t)]
    h=dist(p,t)
    if h<1e-5:return
    part(m,*[(b+a)/2 for a,b in zip(p,t)],2*r,2*r,h,atan2(y,x),0,atan2(hypot(x,y),z),n)
def offset(x,y,a,b=0,c=0):
    return x+cos(a)*b-sin(a)*c,y+sin(a)*b+cos(a)*c
def line(m,p,t,z,w,h,extra=0,r=0):
    x,y=p;u,v=t
    return base(m,(x+u)/2,(y+v)/2,z,dist(p,t)+extra,w,h,atan2(v-y,u-x),r)
def put(name,x,y,z,a=0,sx=1,sy=None,sz=None):
    sy=sx if sy is None else sy
    sz=sx if sz is None else sz
    batch['puts'].append([name,*map(q,(x,y,z,a,sx,sy,sz))])
def solid(x,y,z,w,d,h,a=0):
    if min(w,d,h)<=0:raise ValueError((x,y,z,w,d,h))
    world['collision'].append(list(map(q,(x,y,z,w,d,h,a))))
def block(m,x,y,z,w,d,h,a=0,r=0):
    base(m,x,y,z,w,d,h,a,r)
    solid(x,y,z,w,d,h,a)
def fence(p,t,z,w,h):
    x,y=p;u,v=t
    solid((x+u)/2,(y+v)/2,z,dist(p,t),w,h,atan2(v-y,u-x))
def walk(x0,x1,y0,y1,z0,z1=None,axis=1):
    # z is linearly interpolated on ramps and flights, including landings on either end.
    if z1 is None:z1=z0
    if (axis==1 and y0>y1) or (axis==0 and x0>x1):z0,z1=z1,z0
    world['nav'].append([*map(q,(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),z0,z1)),axis])
def label(text,x,y,z,w,h,a=0,style=0,tilt=0):
    # front faces local -Y
    batch['signs'].append([text,*map(q,(x,y,z,w,h,a,tilt)),style])
def span(lo,hi,n):
    for j in range(n):yield lo+(hi-lo)*(j+.5)/n
def pts(axis,lo,hi,n):
    return [axis(lo+(hi-lo)*i/n) for i in range(n+1)]
def faces(mat,v,f,uv=None):
    res=[mat,[[q(c) for c in a] for a in v],f]
    if uv is not None:res.append(uv)
    batch['surface'].append(res)
def oval(m,x,y,z,a,b,h,n=12,rings=7):
    """Closed ellipsoid with shared poles, for small curved fittings."""
    v=[(x,y,z-h)];f=[]
    for j in range(1,rings):
        p=pi*(j/rings-.5)
        for i in range(n):
            angle=2*pi*i/n
            v.append((x+a*cos(angle)*cos(p),y+b*sin(angle)*cos(p),z+h*sin(p)))
    top=len(v);v.append((x,y,z+h))
    for i in range(n):
        k=(i+1)%n
        f.extend([[0,1+k,1+i],[top,top-n+i,top-n+k]])
        for j in range(rings-2):
            lo=1+j*n
            f.append([lo+i,lo+k,lo+n+k,lo+n+i])
    faces(m,v,f)
def polys(shape):
    if shape.is_empty:return
    if shape.geom_type=='Polygon':
        if shape.area>1e-7:yield orient(shape,sign=1.)
    elif hasattr(shape,'geoms'):
        for g in shape.geoms:yield from polys(g)
def paving(m,shape,z,h=0,vert=None):
    v=[];f=[]
    def pt(p,b):
        if vert:return vert(*p,b)
        return (*p,z+b)
    for poly in polys(shape):
        ind={}
        def add(p,b=0):
            if (p,b) not in ind:
                ind[p,b]=len(v);v.append(pt(p,b))
            return ind[p,b]
        for tri in sh.constrained_delaunay_triangles(poly).geoms:
            p=list(orient(tri,sign=1.).exterior.coords)[:3]
            f.append([add(a) for a in p])
            if h:f.append([add(a,-h) for a in p[::-1]])
        if h:
            for ring in [poly.exterior,*poly.interiors]:
                a=list(ring.coords)
                for p,t in zip(a,a[1:]):f.append([add(p,-h),add(t,-h),add(t),add(p)])
    if f:faces(m,v,f)
def edges(shape):
    for poly in polys(shape):
        for ring in [poly.exterior,*poly.interiors]:
            a=list(ring.coords)
            for p,t in zip(a,a[1:]):
                if dist(p,t)>.01:yield p,t
def view(title,p,t,fov=58,mode=1):
    world['views'].append([title,list(p),list(t),fov,mode])
reset()

