"""Full three-dimensional Cycas revoluta, waxed fronds, young spear leaves, clay pots and litter."""
from .kit import *
from . import material as m
def leaf_shader(key,name,col,trans):
    sh=m.shade(name,key,col,.371)
    m.feed(sh.inputs["IOR"],1.413)
    m.feed(sh.inputs["Coat Weight"],.147)
    v=m.node("NewGeometry").outputs["Position"]
    n=m.noise(v,29,4,.65)
    wet=m.remap(n,.22,.78,.231,.479)
    m.feed(sh.inputs["Roughness"],wet)
    shade=m.remap(n,.21,.81,.517,1.42)
    tone=m.vec("SCALE",col,shade)
    m.feed(sh.inputs["Base Color"],tone)
    m.bump(n,.00041,.29)
    x=m.node("BsdfTranslucent")
    m.feed(x.inputs[0],m.vec("SCALE",tone,1.44))
    mix=m.node("MixShader")
    m.feed(mix.inputs[0],trans);m.feed(mix.inputs[1],sh.outputs[0]);m.feed(mix.inputs[2],x.outputs[0])
    m.feed(m.out.inputs[0],mix.outputs[0]);m.layout()
def catalogue():
    m.shade("鎏釉灰陶","pot",(.193,.142,.077),.381,.21)
    co=m.node("TexCoord").outputs["Generated"]
    n=m.noise(m.vec("MULTIPLY",co,(1,1,28)),4,5)
    m.feed(m.bs.inputs[0],m.mix((.061,.038,.014,1),(.387,.316,.179,1),n));m.bump(n,.0025,.74)
    m.layout()
    m.shade("腐殖表土","soil",(.032,.021,.012),.82)
    m.bump(m.noise(m.node("TexCoord").outputs["Object"],148,3),.013,.8);m.layout()
    for j,col in enumerate([(.016,.044,.008),(.021,.067,.011),(.033,.083,.016),(.056,.112,.026),(.109,.155,.031),
                            (.212,.201,.039),(.293,.121,.021),(.354,.277,.051),(.137,.058,.016)]):
        leaf_shader("leaf"+str(j),"叶色 · %02d"%(j+1),col,.171 if j<5 else .28)
    m.shade("苏铁叶柄","stem",(.106,.109,.019),.49)
    m.shade("苏铁茎干","bark",(.071,.038,.017),.79)
def cycad_model(seed):
    r=random.Random(seed)
    v=[];f=[];matid=[]
    def add(face,k):
        f.append(face);matid.append(k)
    # Rings of persistent leaf scars form the trunk.
    for j in range(14):
        for i in range(19):
            a=(i+j*.381)*2*pi/19
            depth=.147+.025*sin(j/5)+r.uniform(-.008,.008)
            for u,z,w in [(0,j*.047,1),(.154,j*.047+.043,1.16),(.32,j*.047,1),(.156,j*.047+.103,.893)]:
                v.append((depth*w*cos(a+u),depth*w*sin(a+u),z))
            t=len(v);add((t-4,t-3,t-2),6);add((t-2,t-3,t-1),6)
    up=Vector((0,0,1))
    for j in range(43):
        angle=j*2.39996+r.uniform(-.075,.075)
        row=j/42
        d=Vector((cos(angle),sin(angle),0))
        cross=Vector((-sin(angle),cos(angle),0))
        ln=r.uniform(1.06,1.54)*(1-row*.47)
        rise=.565+row*.54+r.uniform(-.162,.122)
        drop=.947*(1-row)**.9+r.uniform(-.064,.068)
        tilt=r.uniform(-.18,.176)
        start=up*(.461+row*.19)
        tone=r.choices([0,1,2,3],[4,5,4,1])[0] if j<28 else r.choice([1,2,3,4])
        def at(t):
            return start+d*(.086+t*ln)+up*(t*rise*1.81-drop*t**2.44-rise*.645*t**2)+cross*(tilt*t**1.81)
        # Arching, tapered axis.
        for i in range(21):
            t=i/20;mid=at(t)
            for h in range(5):
                a=2*pi*h/5
                v.append(tuple(mid+(.015-.013*t)*(cos(a)*cross+sin(a)*up)))
                if i:
                    a0=len(v)-1-h;b0=a0+(h+1)%5
                    add((a0-5+h,b0-5,b0,a0+h),5)
        for side in [-1,1]:
            count=int(42+13*ln)
            for i in range(count):
                t=.125+.865*(i+r.uniform(.09,.66))/count
                pos=at(t)
                length=(.126+.199*sin(t*pi)**.67)*r.uniform(.85,1.085)*(1-.36*row)
                wd=.0118*r.uniform(.694,1.214)*(1.12-.36*row)
                drift=side*cross*length*(.698-.293*t)+d*length*(.44+.417*t)
                arc=length*(.075+row*.419+r.uniform(-.26,.27))
                sway=length*r.uniform(.075,.41)
                edge=(d-cross*side*.67).normalized()*wd
                off=len(v)
                for k in range(4):
                    t1=k/3
                    q=pos+drift*t1+up*(t1*arc-sway*t1*t1+.02*sin(pi*t1))
                    size=[.205,1,.815,.068][k]
                    v.extend(map(tuple,[q-edge*size,q+up*(.0035*size),q+edge*size]))
                    if k:
                        a0=off+k*3
                        for l in (0,1):
                            a=a0+l;add((a-3,a-2,a+1,a),tone)
    mesh=sheet("苏铁 • 螺旋羽状复叶","leaf0",v,f,True)
    for k in ["leaf1","leaf2","leaf3","leaf4","stem","bark"]:mesh.materials.append(M[k])
    import numpy as np
    mesh.polygons.foreach_set("material_index",np.array(matid,dtype=np.int32))
    return mesh
def cycad():
    group("06 门前绿化/陶盆苏铁")
    models=[cycad_model(i) for i in [1371,7319]]
    profile=[(.261,0),(.283,.008),(.29,.023),(.296,.061),(.306,.082),(.316,.097),
             (.382,.431),(.405,.518),(.409,.526),(.418,.536),(.415,.541),(.418,.56),
             (.441,.569),(.45,.579),(.45,.627),(.444,.639),(.393,.641),(.387,.631),(.384,.612),(.378,.54)]
    for s in [-1,1]:
        for i,(x,y,k) in enumerate([(4.481,1.0,.851),(6.315,-1.324,1.081)]):
            ob=lathe("束腰陶盆","pot",s*x,y,0,profile,72);ob.scale=(k,k,k)
            for h,w in [(.11,.319),(.493,.406),(.59,.452)]:
                cylinder("铜色圈边","bronze",s*x,y,h*k,w*k,.016*k,72)
            cylinder("盆土","soil",s*x,y,.562*k,.394*k,.034*k,48)
            crown=instance("苏铁",models[i],(s*x,y,.57*k),rot=(0,0,rnd.random()*6.28))
            crown.scale=(k,k,k*rnd.uniform(.9,1.05))
def leaf_models():
    leaves=[]
    for i in range(5):
        verts=[];faces=[]
        for j in range(12):
            t=j/11
            w=.034*max(.029,sin(t*pi)**.732)
            bend=.017*(t*1.37-.63)**2
            verts.extend([(.161*t,w,bend+.0035+.0045*sin(t*8.4+i)),(.161*t,.002,bend+.0005),
                          (.161*t,-w*1.04,bend+.0045+.0066*cos(t*7.5+i))])
            if j:
                for k in range(2):
                    a=3*j+k
                    faces.append((a-3,a,a+1,a-2))
        lo=min(a[2] for a in verts)
        m=sheet("香樟落叶","leaf"+str(4+i),[(x,y,z-lo)for x,y,z in verts],faces,True)
        leaves.append(m)
    return leaves
def litter():
    from .stairs import flights,top,rise,step,W
    group("06 门前绿化/零星落叶")
    models=leaf_models()
    r=random.Random(377)
    def fallen(x,y,z):
        ob=instance("干叶",r.choice(models),(x,y,z+.001),rot=(0,0,r.uniform(-pi,pi)))
        k=r.uniform(.38,.91)
        ob.scale=(k,k*r.uniform(.521,.859),k)
    edge=top;h=0
    for f,(count,landing) in enumerate(flights):
        for j in range(count):
            for k in range(r.choices([0,1,2,3],[.24,.368,.227,.165])[0]):
                x=r.choice([-1,1])*(W-.14-(r.random()**3)*9.9)
                fallen(x,-edge+r.uniform(.12,.207),h)
            edge+=step;h-=rise
        if landing:
            for i in range(16):
                x=r.choice([-1,1])*(W-.24-10*r.random()**2.91)
                fallen(x,-edge-r.uniform(.04,landing-.18),h)
        edge+=landing
    for i in range(14):fallen(r.uniform(-10,10),r.uniform(-8,-.5),0)
def build():
    catalogue();cycad();litter()
