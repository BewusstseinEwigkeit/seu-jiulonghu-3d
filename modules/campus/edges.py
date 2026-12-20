"""Shared, welded roundovers on reusable objects. Coarse levels retain the simple box."""
from math import cos,sin,sqrt
def soften(p,steps):
    _,x,y,z,w,d,h,az,rx,ry,_,radius=p
    radius=min(radius,.484*min(w,d,h))
    half=[length*.5-radius for length in (w,d,h)]
    v=[];f=[];norm=[];index={}
    grid=[(1 if i>=0 else -1,i/steps) for i in range(-steps,0)]
    grid+=[(-1,0)]+[(1,i/steps) for i in range(0,steps+1)]
    def rotate(i,j,k):
        j,k=j*cos(rx)-k*sin(rx),k*cos(rx)+j*sin(rx)
        i,k=i*cos(ry)+k*sin(ry),k*cos(ry)-i*sin(ry)
        i,j=i*cos(az)-j*sin(az),j*cos(az)+i*sin(az)
        return i,j,k
    def at(key):
        key=tuple(key)
        if key not in index:
            index[key]=len(v)
            l=sqrt(sum(grid[j][1]**2 for j in key))
            n=[grid[j][1]/l for j in key]
            local=[grid[j][0]*half[t]+n[t]*radius for t,j in enumerate(key)]
            v.append([round(a+b,6) for a,b in zip(rotate(*local),(x,y,z))])
            norm.append([round(a,5) for a in rotate(*n)])
        return index[key]
    last=len(grid)-1
    for face in range(3):
        for end in (0,last):
            for a in range(last):
                for b in range(last):
                    quad=[]
                    for i,j in [(a,b),(a+1,b),(a+1,b+1),(a,b+1)]:
                        key=[0]*3
                        key[face]=end;key[(face+1)%3]=i;key[(face+2)%3]=j
                        quad.append(at(key))
                    f.append(quad if end else quad[::-1])
    return v,f,norm
def furniture(world):
    for name,group in world['lib'].items():
        section=name.startswith('斜面展柜')
        for j,p in enumerate(group['parts']):
            if len(p)<12 or p[10] or p[11]<(.00195 if section else .008):continue
            steps=3 if p[11]>.043 else 2 if p[11]>.018 else 1
            group.setdefault('round',{})[j]=soften(p,steps)

