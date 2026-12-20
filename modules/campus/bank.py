"""Timber decking follows the path and bridge mitres. Marginal plants are full geometry."""
from .model import *
def planks(path,z,width):
    path=list(path)
    bend=[]
    for a,b in zip(path,path[1:]):
        d=dist(a,b);bend.append((-(b[1]-a[1])/d,(b[0]-a[0])/d))
    def side(j,s):
        n1=bend[max(0,j-1)];n2=bend[min(len(bend)-1,j)]
        k=width*s/(2*(1+n1[0]*n2[0]+n1[1]*n2[1]))
        return tuple(p+(a+b)*k for p,a,b in zip(path[j],n1,n2))
    for i,(p,t) in enumerate(zip(path,path[1:])):
        a=side(i,-1);b=side(i,+1);c=side(i+1,-1);d=side(i+1,+1)
        n=round(dist(p,t)/.193)
        def pt(p0,p1,j):
            return tuple(x+(y-x)*(j/n) for x,y in zip(p0,p1))
        v=[];f=[];uv=[]
        for j in range(n):
            e=pt(a,c,j+.022);g=pt(b,d,j+.022);u=pt(a,c,j+.977);u1=pt(b,d,j+.977)
            size=len(v)
            for hh in [z-.027,z]:
                v+=[(*q0,hh) for q0 in [e,u,u1,g]]
                uv.extend([[0,0],[0,1],[1,1],[1,0]])
            for k in range(4):f.append([size+k,size+(k+1)%4,size+4+(k+1)%4,size+4+k])
            f.append([size+4,size+5,size+6,size+7])
        faces('plank',v,f,uv)
def masters():
    r=random.Random(211)
    for k in range(3):
        proto('芦苇'+str(k))
        for leaf,mat in enumerate(('leaf3','sage','leaf4','reed','leaf2')):
            v=[];f=[]
            for j in range(17):
                h=r.uniform(.412,1.499)
                w=r.uniform(.009,.022)
                a=r.uniform(0,pi*2)
                sx=r.uniform(-.326,.326);sy=r.uniform(-.363,.363)
                d=r.uniform(.1,.679);bend=r.uniform(.28,1.496)
                p0=len(v)
                for level in range(5):
                    x=level/4
                    for s in [-1,1]:
                        v.append((*offset(sx,sy,a,d*x*x,w*s*(1-.967*x*x)),h*(x-bend*.653*x*x*x)))
                    if level:
                        p=p0+level*2;f.append([p-2,p-1,p+1,p])
            faces(mat,v,f)
        for _ in range(5):
            x=r.uniform(-.23,.23);y=r.uniform(-.23,.23);h=r.uniform(.812,1.269)
            u=x+r.uniform(-.17,.17);v=y+r.uniform(-.211,.211)
            rod('pine',(x,y,0),(u,v,h),.006,5)
            rod('bark',(u,v,h-.082),(2*u-x,2*v-y,h+.13),.019,7)
    proto('浮叶')
    for i in range(18):
        x,y=r.uniform(-1.1,1.1),r.uniform(-.699,.699)
        a=r.uniform(-pi,pi);rad=r.uniform(.081,.261);z=r.uniform(.006,.026)
        v=[(x,y,z)]+[(x+rad*cos(b),y+rad*sin(b)*.907,z+r.uniform(.001,.016)) for b in span(a,a+6.1,17)]
        faces('aquatic'+str(i%3),v,[[0,j,j+1] for j in range(1,17)])
        if i%7==0:
            for j in range(3):
                v=[(x,y,z+.009)]
                for b in span(.6*j,2*pi+.6*j,21):
                    rr=(.063-.011*j)*(1-.207*cos(b*7))
                    v.append((x+cos(b)*rr,y+sin(b)*rr,z+.031+.013*j+.015*sin(7*b)))
                faces('lotus' if j<2 else 'flower',v,[[0,k,k%21+1] for k in range(1,22)])
    proto('灯柱')
    column('graphite',0,0,0,.117,.735,12)
    column('bulb',0,0,.718,.109,.171,12)
    column('alu',0,0,.885,.123,.046,12)
    for a in span(0,2*pi,4):column('anod',.107*cos(a),.107*sin(a),.71,.01,.187,6)

def shoreline(lake,bridge,trail):
    masters()
    group('09 水岸与草坪/木栈桥与湖堤')
    planks(bridge.coords,G+.151,5.036)
    planks(trail,G+.029,4.034)
    r=random.Random(1971)
    for j,z in enumerate(bridge.coords):
        if j in (0,len(bridge.coords)-1):
            for s in (-1,1):
                put('步道灯',z[0]+s*2.351,z[1],G+.143,0,.817)
                solid(z[0]+s*2.351,z[1],G,.41,.41,4.1)
    for d in range(7,round(bridge.length)-5,12):
        p=bridge.interpolate(d);o=bridge.interpolate(d+.081)
        a=atan2(o.y-p.y,o.x-p.x)
        if min(dist(p.coords[0],d0) for d0 in bridge.coords)<2.971:continue
        for s in [-1,1]:
            x,y=offset(p.x,p.y,a,0,s*2.361)
            put('灯柱',x,y,G+.15,0,.77)
            solid(x,y,G+.14,.2,.2,.72)
    line=lake.exterior
    for d in range(0,round(line.length),3):
        p=line.interpolate(d)
        if not (-282<p.x<-84 and -98<p.y<174) or bridge.distance(p)<4.2:continue
        if r.random()<.318:continue
        for _ in range(r.randint(3,7)):
            pt=line.interpolate(d+r.uniform(.165,2.891))
            x=pt.x+r.uniform(-1.1,1.1);y=pt.y+r.uniform(-1.1,1.1)
            if lake.contains(Point(x,y)):
                put('芦苇'+str(r.randrange(3)),x,y,G-.839,6.28*r.random(),r.uniform(.884,1.68))
                if r.random()<.219:put('浮叶',x,y,G-.546,r.random()*pi,r.uniform(.526,1.25))
    for s in [-1,1]:
        for n in range(5):
            put('浮叶',s*r.uniform(20.6,32.375),r.uniform(53.09,54.19),G+.162,r.uniform(0,pi),.835)
    for y in (112.546,134.729):
        for i in range(7):
            put('芦苇'+str(i%3),r.uniform(-3.3,3.3),y+r.uniform(-3.67,3.67),G+.124,r.random()*pi,r.uniform(.5,1.11))
            put('浮叶',r.uniform(-2.86,2.86),y+r.uniform(-3.31,3.31),G+.255,6.28*r.random(),r.uniform(.633,.966))
