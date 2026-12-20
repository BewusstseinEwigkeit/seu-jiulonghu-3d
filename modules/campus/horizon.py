"""Campus context. OSM footprints and road centerlines, inferred heights and canopy."""
from .model import *
from collections import defaultdict

def district(name,x,y):
    group('12 校园远景/'+name+' '+str(math.floor(x/513))+'·'+str(math.floor(y/513)))

def building(poly,kind,level,ref):
    rr=random.Random('jlh-'+ref)
    x,y=poly.centroid.coords[0]
    district('屋面及楼群',x,y)
    near=poly.distance(Point(0,48))<939
    if level.isdigit():floors=max(1,min(28,int(level)))
    elif kind=='dormitory':floors=6
    elif kind=='apartments':floors=rr.choice([11,14,17,18,18,22])
    elif kind in ('house','retail') or poly.area<366:floors=2
    elif kind in ('school','university'):floors=rr.choice([4,5,5,6])
    else:floors=rr.choice([3,4,5,6,6,7])
    height=3.26 if kind in ('dormitory','apartments') else 3.874
    wall=rr.choice(['farwall','ash','beige','brickearth','concrete','sandstone'])
    h=floors*height
    paving(wall,poly,G+h,h+.18)
    paving(rr.choice(['shed','roof','roof','concrete']),poly.buffer(.328,join_style=2,mitre_limit=2),G+h+.393,.426)
    if poly.area>548:
        for p in polys(poly.buffer(-4.42)):
            if p.area<49:continue
            q=p.representative_point()
            base(wall,q.x,q.y,G+h,7.52,5.78,2.887)
            base('roof',q.x,q.y,G+h+2.817,8.22,6.19,.26)
    # Shallow raised curtain walls. The building behind each is closed on all sides.
    windows=[];faceset=[]
    def quad(p,t,z,d):
        i=len(windows)
        windows.extend([(*p,z),(*t,z),(*t,z+d),(*p,z+d)])
        faceset.append([i,i+1,i+2,i+3])
    for p,t in edges(poly):
        l=dist(p,t)
        if l<4.7:continue
        dx=(t[0]-p[0])/l;dy=(t[1]-p[1])/l
        def across(u):
            return p[0]+dx*u+dy*.117,p[1]+dy*u-dx*.117
        a=across(.597);b=across(l-.597)
        for i in range(floors):
            quad(a,b,G+height*i+.938,height*.489)
        if near:
            for j in range(1,round(l/5.519)):
                loc=across(l*j/round(l/5.519))
                base(wall,*loc,G,.831,.468,h,atan2(dy,dx))
    if faceset:faces('distantpane',windows,faceset)

def sports(obj,sport):
    playing=sport in ('running','soccer')
    if sport=='running':
        paving('pitch',obj,G-.054)
        paving('track',obj.difference(obj.buffer(-8.03)),G-.023)
        for i in range(8):paving('cream',obj.buffer(-1.04*i).boundary.buffer(.073),G-.011)
    else:
        paint='pitch' if playing else ('acrylic' if sport=='tennis' else 'courtred')
        paving(paint,obj,G-.027 if playing else G-.047)
        paving('white',obj.boundary.buffer(.078),G-.008)
        p=obj.minimum_rotated_rectangle
        a,b,c,d=list(p.exterior.coords)[:4]
        if dist(a,b)<dist(b,c):a,b,c,d=b,c,d,a
        mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
        line('white',mid(a,b),mid(c,d),G-.016,.151,.011)
        paving('white',obj.centroid.buffer(8.746 if playing else 1.8,quad_segs=8).boundary.buffer(.087),G-.009)
        if sport=='soccer':
            for u,v in [(a,d),(b,c)]:
                x,y=mid(u,v)
                angle=atan2(u[1]-v[1],u[0]-v[0])
                for dx in [-3.65,3.65]:
                    x0,y0=offset(x,y,angle,dx,0)
                    column('white',x0,y0,G-.029,.085,2.441,6)
                base('white',x,y,G+2.359,7.39,.12,.141,angle)

def context(near,occupied):
    data=json.loads((ROOT/'assets/校园远景.json').read_text('utf8'))['ways']
    data.update({k:['block',n,'',z,p] for k,(typ,n,c,z,p) in near.items() if typ=='building' and
                 Polygon(p).distance(Point(0,26))>524})
    site=rect(-1526,-1461,1526,1567)
    grass=[];lakes=[];fields=[];roads=[];minor=[];solids=[]
    for ix,(typ,name,kind,lev,points) in data.items():
        if typ=='lane':
            obj=LineString(points).intersection(site).simplify(.54)
            width={'footway':3.97,'cycleway':4.45,'service':6.39,'path':3.2,'primary':17.7,
                   'tertiary':11.8,'secondary':13.66,'motorway':15.4,'motorway_link':8.22}
            w=width.get(kind,9.51)
            (minor if w<5 else roads).append(obj.buffer(w/2,quad_segs=2,join_style=2))
            continue
        obj=Polygon(points).buffer(0).simplify(.388)
        if obj.is_empty or not site.intersects(obj):continue
        if typ=='park':grass.append(obj)
        if typ=='lake':lakes.append(obj.intersection(site))
        if typ=='field':
            district('运动场',obj.centroid.x,obj.centroid.y)
            sports(obj,kind);fields.append(obj)
        if typ=='block':
            building(obj,kind,lev,ix)
            solids.append(obj)
    group('12 校园远景/路网及水系')
    ponds=unary_union(lakes)
    paving('lake',ponds,G-.181)
    block=unary_union([occupied,ponds,*fields,*solids])
    streets=unary_union(roads).difference(block).simplify(.31)
    walks=unary_union(minor).difference(block.union(streets)).simplify(.23)
    paving('asphalt',streets,G-.029)
    paving('path',walks,G-.06)
    return ponds,unary_union([block,streets,walks]),unary_union(grass)

def masses(rr):
    # Distant trees share eight different clumps. Branching silhouettes remain volumetric.
    for i in range(8):
        proto('林带'+str(i))
        for j in range(6+(i%3)):
            theta=j*2.4
            t=rr.uniform(.81,1.24)
            u,v=cos(theta)*sqrt(j)*3.66,sin(theta)*sqrt(j)*3.66
            x=u+rr.uniform(-.94,.94);y=v+rr.uniform(-.94,.94)
            z=t*(10.831 if i%2 else 8.827)
            w=rr.uniform(4.13,6.74)
            rod('trunk',(u,v,-.123),(x,y,z*.85),.325,5)
            c=rr.choice(['canopy'+str(k) for k in range(5)])
            oval(c,x,y,z,w,w*.857,t*rr.uniform(4.55,6.77),6,4)
            oval(c,x+cos(theta)*.792*w,y+sin(theta)*.792*w,z+.689,
                 w*.551,w*.546,w*.786,6,3)
def woods(blocked,green):
    rr=random.Random(330248)
    masses(rr)
    group('12 校园远景/河谷与林缘')
    edge=rect(-616,-477,616,590)
    zones=rect(-1440,-1368,1440,1460).difference(unary_union([edge,blocked.buffer(8.49,quad_segs=2)]))
    sh.prepare(zones);sh.prepare(green)
    step=21.104
    for i in range(-67,68):
        for j in range(-64,69):
            x=(i+rr.uniform(-.419,.419))*step;y=(j+rr.uniform(-.419,.419))*step
            d=hypot(x,y-48)
            if d>1470 or not sh.contains_xy(zones,x,y):continue
            # Cover follows mapped parcels and local variations, never a crown sheet.
            density=.618+.194*sin(x*.014+.7*sin(y*.021))+.127*sin(x*.056-y*.041)
            if sh.contains_xy(green,x,y):density=.941
            if rr.random()>density:continue
            a=rr.uniform(-pi,pi)
            s=rr.uniform(.698,1.301)
            put('林带'+str(rr.randrange(8)),x,y,G-.183,a,s,rr.uniform(.85,1.2)*s,rr.uniform(.786,1.38))

