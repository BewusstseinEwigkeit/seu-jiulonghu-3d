"""Metre-based building parts. Master meshes contain real bevels, once per size."""
import bpy as b, bmesh, random, math, os
from pathlib import Path
from mathutils import Vector, Euler
from math import sin, cos, pi
D=b.data
M={}
masters={}
groups={}
rnd=random.Random(19920606)
def reset():
    global S,current
    S=b.context.scene
    S.unit_settings.system="METRIC"
    S.unit_settings.length_unit="METERS"
    current=S.collection
    M.clear();masters.clear();groups.clear()
    rnd.seed(19920606)
def group(key):
    global current
    parent=S.collection
    for part in key.split("/"):
        k=(parent.name,part)
        if k not in groups:
            groups[k]=D.collections.new(part);parent.children.link(groups[k])
        parent=groups[k]
    current=parent
    return current
def instance(name,data,pos=(0,0,0),mat=None,rot=None,color=None):
    obj=D.objects.new(name,data);current.objects.link(obj)
    obj.location=pos
    if mat:
        mat=M[mat] if isinstance(mat,str) else mat
        if not data.materials:data.materials.append(mat)
        if data.materials[0]!=mat:
            slot=obj.material_slots[0];slot.link="OBJECT";slot.material=mat
    if rot:
        if len(rot)==4:obj.rotation_mode="QUATERNION";obj.rotation_quaternion=rot
        else:obj.rotation_euler=rot
    if color is not None:obj.color=tuple(color)+(1,) if len(color)==3 else color
    return obj
def finish(bm,name,bevel=0,segments=2):
    if bevel:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=segments,affect="EDGES",profile=.5,
                        clamp_overlap=True)
    bm.normal_update()
    me=D.meshes.new(name)
    bm.to_mesh(me);bm.free();me.update()
    return me
def box(name,mat,x,y,z,w,d,h,r=0,rot=None,col=None,seg=2):
    w,d,h,r=map(lambda a:round(a,5),(w,d,h,r))
    if min(w,d,h)<=0:raise ValueError(f"单元尺寸须为正 {name} {w,d,h}")
    r=min(r,min(w,d,h)*.46)
    key=("B",w,d,h,r,seg)
    if key not in masters:
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        bmesh.ops.scale(bm,vec=(w,d,h),verts=list(bm.verts))
        masters[key]=finish(bm,name+" • 共用",r,seg)
    return instance(name,masters[key],(x,y,z),mat,rot,col)
def cylinder(name,mat,x,y,z,r,h,n=24,r2=None,rot=None):
    key=("C",round(r,5),round(h,5),n,r2)
    if key not in masters:
        bm=bmesh.new()
        bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
        for f in bm.faces:
            if len(f.verts)==4:f.smooth=True
        masters[key]=finish(bm,name+" • 圆管")
    return instance(name,masters[key],(x,y,z),mat,rot)
def rod(name,mat,p,q,r,n=16):
    p=Vector(p);q=Vector(q);vec=q-p
    return cylinder(name,mat,*((p+q)*.5),r,vec.length,n,rot=vec.to_track_quat("Z","Y"))
def sheet(name,mat,verts,faces,smooth=False):
    me=D.meshes.new(name)
    me.from_pydata(verts,[],faces);me.update()
    if smooth:
        for face in me.polygons:face.use_smooth=True
    me.materials.append(M[mat])
    return me
def lathe(name,mat,x,y,z,profile,n=48):
    key=("L",mat,tuple(profile),n)
    if key not in masters:
        v=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),h) for r,h in profile for i in range(n)]
        f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
        masters[key]=sheet(name,mat,v,f,True)
    return instance(name,masters[key],(x,y,z))
def centers(start,end,n):
    for i in range(n):yield start+(i+.5)*(end-start)/n
def grid(name,mat,left,right,front,back,z,nx,ny,depth=.056,gap=.006,r=.002):
    for x in centers(left,right,nx):
        for y in centers(front,back,ny):
            box(name,mat,x,y,z-depth*.5,(right-left)/nx-gap,(back-front)/ny-gap,depth,r,seg=1)
def wall(name,mat,left,right,y,low,high,nx,nz,depth=.09,gap=.009,r=.003):
    for x in centers(left,right,nx):
        for z in centers(low,high,nz):
            box(name,mat,x,y+depth*.5,z,(right-left)/nx-gap,depth,(high-low)/nz-gap,r,seg=1)
def lamp(name,loc,aim,watts,kelvin_color,sz,sy=None):
    lt=D.lights.new(name,"AREA");lt.energy=watts;lt.color=kelvin_color;lt.size=sz
    if sy:lt.shape="RECTANGLE";lt.size_y=sy
    obj=instance(name,lt,loc,rot=(Vector(aim)-Vector(loc)).to_track_quat("-Z","Y"))
    obj.visible_transmission=False;obj.visible_glossy=False;obj.visible_camera=False
    return obj
