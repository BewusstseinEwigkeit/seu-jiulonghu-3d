"""OpenStreetMap-aligned surroundings. Terrain, roads, planting and buildings have independent meshes."""
from .model import *
from .envelope import C,T
from shapely.affinity import translate
from shapely.strtree import STRtree
from . import model as M
ways=json.loads((ROOT/'assets/九龙湖场地.json').read_text(encoding='utf8'))['ways']
def path(id):return LineString(ways[str(id)][4])
def area(id):return Polygon(ways[str(id)][4]).buffer(0)
def clip(x0,y0,x1,y1):return rect(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))
def around(x,y,r,a=0,b=2*pi,n=96):
    return pts(lambda t:(x+r*cos(t),y+r*sin(t)),a,b,n)
def band(points,w):return LineString(points).buffer(w*.5,cap_style='flat',join_style='round',quad_segs=4)
def carver(p,b):
    return p.difference(b)
def outline(shape,z=G+.155,h=.155,thick=.205,stone="curb"):
    paving(stone,shape.buffer(thick*.5,join_style=2).difference(shape.buffer(-thick*.5,join_style=2)),z,h)
def bed(shape,m='soil',h=.32,w=.239):
    paving(m,shape,G+h-.055,h+.176)
    outline(shape,G+h,h+.166,w)
def liquid(shape,z,mat='water'):
    for piece in polys(shape):
        world['water'].append([[[q(x),q(y)] for x,y in ring.coords] for ring in [piece.exterior,*piece.interiors]])
    paving(mat,shape,z)
    paving('soil',shape,z-1.665)
def line_items(name,p,t,gap,z=G,a=0,scale=1,noise=0,tree=False):
    n=max(1,round(dist(p,t)/gap))
    for k in span(0,1,n):
        x=p[0]*(1-k)+k*t[0]+rng.uniform(-noise,noise)
        y=p[1]*(1-k)+k*t[1]+rng.uniform(-noise,noise)
        if tree:plant(x,y,scale,z)
        else:put(name,x,y,z,a,scale)
def plant(x,y,scale=2.31,z=G-.014,near=None):
    if near is None:
        close=-65<y<142 and abs(x)<123
        near='园林木' if close or (abs(x)<180 and -109<y<165) else ('近郊林' if abs(x)<235 and -153<y<196 else '远林')
    scale*=rng.uniform(.869,1.135)
    k=rng.uniform(.846,1.174)
    put(near,x,y,z,rng.uniform(-pi,pi),scale*k*rng.uniform(.863,1.093),scale*k,scale*rng.uniform(.915,1.106))
    tree_pts.append(Point(x,y))
    if -175<x<177 and -142<y<175:solid(x,y,z,.156*scale,.156*scale,4.55*scale)
def hedge(p,t,z=G,height=.87,spacing=.706,second=False):
    n=max(1,round(dist(p,t)/spacing))
    for k in span(0,1,n):
        x=p[0]*(1-k)+k*t[0]+rng.uniform(-.143,.143)
        y=p[1]*(1-k)+k*t[1]+rng.uniform(-.143,.143)
        put('绿篱'+str(rng.choice([0,1,2,2])),x,y,z-.035,rng.uniform(0,2*pi),height*rng.uniform(1.02,1.38),height*rng.uniform(1.04,1.27),height*rng.uniform(.96,1.319))
        if second:put('枝条'+str(rng.randrange(4)),x,y,z-.049,rng.uniform(0,6.28),height*5.47,height*6.495,height*4.16)
def plant_lawn_line(x,y,u,v,n):
    for _ in range(n):
        put("叶丛"+str(min(2,rng.randrange(4))),rng.uniform(x,u),rng.uniform(y,v),G-.089,rng.random()*pi*2,rng.uniform(.69,1.34))
def leg(p,t,z,h=.35,w=.4):
    line("scarp",p,t,z-.19,w,h+.14)
    line("curb",p,t,z+h-.08,w+.046,.082)
def south():
    group("08 前广场/门前石材与两侧栽植")
    plate=rect(-81.634,-71.53,81.634,4.1).union(rect(-123.6,-98.62,123.6,-43.31))
    disk=Point(0,-83.816).buffer(30.314,96)
    plate=plate.union(disk)
    # Keep the small individual tiles at the foot of the stairs.
    mainface=plate.difference(rect(-20,-42,20,-28.43))
    paving("pave",mainface,G-.014,.29)
    paving("base",rect(-20,-42,20,-28.43),G-.116,.158)
    for s in [-1,1]:
        sc=clip(s*16.624,-24.472,s*50.684,-5.137)
        bed(sc,'soil',.786,.351)
        outline(sc,G+.853,.094,.438,'ash')
        solid(33.672*s,-14.804,G,34.187,19.394,.817)
        for x,y,k in [(21.4,-12.91,2.17),(17.54,-21.32,1.88),(30.44,-12.04,2.06),(39.4,-13.52,2.59),(46.45,-17.11,2.34)]:
            plant(x*s,y,k,G+.705,'乔木' if x<35 else '园林木')
        hedge((s*17.36,-5.65),(s*17.36,-23.988),G+.721,.968,.307,True)
        hedge((s*17.144,-23.735),(s*50.23,-23.735),G+.701,.938,.343,True)
        for j in range(67):
            x=rng.uniform(18.1,49.7)
            put('绿篱'+str(min(2,rng.randint(0,3))),x*s,rng.uniform(-22.89,-6.227),G+.716,
                rng.uniform(0,6.28),rng.uniform(.644,1.762))
        for j in range(23):
            x=s*(16.93+j*1.511)
            base('ash',x,-24.664,G-.022,1.501,.129,.777)
        for x in [22.62,33.06,43.47,54.21,65.53,76.43]:
            y=rng.uniform(-33.09,-31.57)
            bed(rect(x*s-1.463,y-1.44,x*s+1.463,y+1.44),'soil',.132,.28)
            plant(x*s,y,2.61,G+.058,"乔木" if x<34 else "园林木")
            put('林下枯叶',x*s+.726,y-1.181,G+.001,rng.random()*pi*2,.817)
            for k in range(4):
                put('枝条'+str(k),x*s+.568*math.cos(pi*k/2),y+.57*math.sin(pi*k/2),G+.066,k*.5,2.856)
        for y in [-27.,-42.37,-61.45,-76.81]:
            for u in [15.966,52.1,86.296]:
                if u>81 and y>-42:continue
                put("步道灯",s*u,y,G)
                solid(s*u,y,G,.41,.41,5)
        for y in [-27.43,-38.78,-47.08,-61.055,-72.556,-94.57]:
            line('darkpave',(s*16.444,y),(s*(78.322 if y>-43 else 119.131),y),G-.015,.272,.012)
        for x in [14.141,16.246,46.1,55.62,80.13,89.26,117.06]:
            line("darkpave",(s*x,-95.149),(s*x,-27.98 if x<79 else -46.43),G-.015,.237,.012)
        for x in span(16.8,58.51,14):put("短柱",x*s,-27.223,G-.014)
        for x in [16.94,26.35,37.718,49.382,61.474,73.858]:
            put("长凳",s*x,-25.59,G-.014)
            solid(s*x,-25.59,G,2.05,.608,.846)
        for x in [16.44,49.83,72.38]:put("双桶",s*x,-26.52,G)
        for x,y in [(18.062,-34.77),(29.624,-27.852),(37.64,-31.302),(21.183,-28.576),(46.69,-23.85)]:
            put('林下枯叶',s*x,y,G-.009,rng.random()*6.28,1.243)
        for x in [8.918,10.891]:
            for y in [-59.708,-45.583]:
                part('darkpave',s*x,y,G-.01,.156,14.107,.014)
    group("08 前广场/阶下轴线与月牙广场")
    for w0 in [20.025,21.19,24.06]:
        for p,t in edges(rect(-w0/2,-83.816-w0/2,w0/2,-83.816+w0/2)):
            line('darkpave',p,t,G-.014,.164,.024,.098)
    for r in [9.39,9.646,13.248,22.573,22.891,28.044]:
        paving('darkpave',band(around(0,-83.816,r),.168),G+.006)
    # Concentric seats follow the pool's inner edge.
    for i in range(6):
        radius=30.294+i*.463
        step=band(around(0,-83.816,radius,pi+.514,2*pi-.514,84),.487)
        paving("tread",step,G-.154*i,.937-.117*i)
    for s in [-1,1]:
        for x,width in [(31.586,26.174),(66.129,25.234),(101.756,25.998)]:
            for j,y in enumerate([-52.53,-65.17,-81.03,-90.79]):
                if x>90 and j==0:continue
                if x<40 and j>=2:width=16.99;center=36.74
                else:center=x
                depth=5.69 if j<=1 else 4.92
                field=rect(s*center-width/2,y-depth/2,s*center+width/2,y+depth/2)
                bed(field,'lawn',.206,.293)
                solid(s*center,y,G,width,depth,.215)
                if j in (0,2):
                    hedge((s*center-width/2+.341,y),(s*center+width/2-.341,y),G+.136,.876,.729)
                if j==1:
                    for tx in span(-width/2,width/2,5):plant(s*center+tx,y,1.324,G+.127)
                if j==3:
                    for k in [-1,1]:
                        line("hedge",(s*center-width/2+.391,y+k*1.61),(s*center+width/2-.391,y+k*1.61),G+.139,.678,.419)
    # Low border growth under the canopy.
    local=random.Random(2475)
    for s in (-1,1):
        for j in range(63):
            put('长春花' if j%3 else '长春花乙',s*local.uniform(17.115,32.563),local.uniform(-24.238,-23.991),G+.722,local.random()*6.28,local.uniform(1.47,2.181))
    for s in [-1,1]:
        for center,y,d in [(31.586,-52.53,5.69),(31.586,-65.17,5.69),(66.129,-52.53,5.69),(66.129,-65.17,5.69)]:
            for _ in range(93):put('叶丛'+str(local.randrange(3)),s*(center+local.uniform(-12.48,12.48)),y+local.uniform(-d*.465,d*.465),G+.146,local.random()*2*pi,local.uniform(.715,1.188))
    return plate
def pond():
    group('09 水岸与草坪/月牙湾')
    # Align the bend with the centre of the plaza and keep the surveyed west/east span.
    bay=rect(-197.15,-105.595,192.35,-98.235)
    point=Point(0,-83.816)
    bay=bay.union(point.buffer(49.643,96).intersection(rect(-53,-136,53,-104.952)))
    bay=bay.difference(point.buffer(32.691,96))
    crossings=[-155.63,-122.667,-89.813,-52.177,49.02,84.688,118.516,152.646]
    bridges=unary_union([rect(x-2.34,-107.724,x+2.34,-96.84) for x in crossings])
    bay=bay.difference(bridges)
    liquid(bay,G-.802)
    ring=bay.buffer(.153).difference(bay.buffer(-.157)).difference(point.buffer(33.34,96))
    paving('scarp',ring,G-.046,.96)
    paving('path',bridges,G-.027,.51)
    for x in crossings:
        for d in (-1,1):
            leg((x+d*2.266,-105.699),(x+d*2.266,-98.207),G,.334,.35)
    for u,v in [(-196.77,-28.72),(28.72,191.94)]:
        for i in range(3):
            y=-97.993-.419*i
            for each in polys(rect(u,y-.465,v,y).difference(bridges)):
                paving("tread",each,G-.151*i-.035,.934-.136*i)
    return bay,bridges
def lawn():
    group("09 水岸与草坪/扇形草坪和辐射步道")
    lawn=area(171397239)
    paving("lawn",lawn,G-.027,.234)
    routes=[path(936597192).buffer(2.61),path(633558642).buffer(2.128)]
    for a in [-.6283,-1.2566,-1.885,-2.51327]:
        routes.append(band([(r*cos(a)-2.1,-84.52+r*sin(a)) for r in [113.23,249.42]],5.31))
    walkways=unary_union(routes).intersection(lawn.buffer(3.74))
    paving('path',walkways,G+.017,.097)
    outline(walkways,G+.028,.096,.165,'curb')
    for i in range(47):
        a=pi+.126+i*(pi-.249)/46.
        x,y=-2.86+250.48*math.cos(a),-84.85+250.48*math.sin(a)
        plant(x,y,2.38,G-.053)
    return lawn,walkways


def waterfront():
    group('09 水岸与草坪/九龙湖与九曲桥')
    lake=area(332131128)
    liquid(lake,G-.547,'lake')
    outline(lake,G-.074,1.768,.674,'rock')
    bridge=path(630436309)
    deck=bridge.buffer(2.637,join_style=2)
    paving("joint",deck,G+.127,.344)
    world["bridges"]=[[[q(x),q(y)] for x,y in deck.exterior.coords]]
    for p,t in edges(deck):
        if dist(p,t)<7:continue
        n=round(dist(p,t)/2.471);a=atan2(t[1]-p[1],t[0]-p[0])
        for u in span(0,1,n):
            x=p[0]+u*(t[0]-p[0]);y=p[1]+u*(t[1]-p[1])
            put('栏杆',x,y,G+.107,a,dist(p,t)/n/2.5,1,1)
        fence(p,t,G,.108,1.166)
        line('ash',p,t,G-.266,.284,.497,.241)
    for d in span(0,bridge.length,19):
        p=bridge.interpolate(d);column('cement',p.x,p.y,G-3.21,.996,3.14,14)
    x0,y0=bridge.coords[0];x1,y1=bridge.coords[-1]
    for x,y in [(x0,y0),(x1,y1)]:base('path',x,y,G-.22,5.466,6.433,.351)
    group('09 水岸与草坪/亲水林荫道')
    bank=[(-144,-72),(-146,-59),(-144,-45),(-137,-33),(-132,-19),(-132,0),(-132,20),(-138,41),
          (-136,60),(-131,79),(-120,94),(-101,108),(-91,120),(-79,138)]
    border=LineString(bank).buffer(2.104,quad_segs=8)
    paving('joint',border,G+.006,.171)
    outline(border,G+.071,.151,.168,'curb')
    for j,(x,y) in enumerate(bank[1:-1]):
        if j%2==0:
            put("步道灯",x+2.47,y,G)
            put("长凳",x+2.827,y+2.257,G,pi/2)
    margin=lake.exterior
    for i in range(460):
        pt=margin.interpolate(rng.random()*margin.length)
        x,y=pt.x,pt.y
        if x < -298 or y>193 or y<-84 or deck.distance(pt)<2:continue
        for _ in range(3):
            put(['庭石','景石乙','景石丙','景石丁'][i%4],x+rng.uniform(-.45,.45),y+rng.uniform(-.44,.44),G-.644,rng.uniform(0,pi*2),rng.uniform(.598,1.899))
            put("地被2",x+rng.uniform(-.91,.91),y+rng.uniform(-.91,.91),G-.408,rng.random()*pi*2,rng.uniform(4.7,7.92))
    from .bank import shoreline
    shoreline(lake,bridge,bank)
    return lake,border,deck
def north():
    group("10 北园/树阵、景池与步行轴")
    plate=rect(-79.546,93.337,77.56,144.61).union(rect(-45.64,144.14,46.62,154.12))
    paving("path",plate,G-.02,.276)
    for s in [-1,1]:
        for y,d in [(102.77,3.37),(114.32,6.239),(123.88,4.772),(136.76,6.528)]:
            for x0,x1 in [(11.12,34.174),(42.11,70.28)]:
                field=clip(x0*s,y-d/2,x1*s,y+d/2)
                bed(field,'lawn',.246,.143)
                solid(s*(x0+x1)/2,y,G,x1-x0,d,.264)
                for x in span(x0,x1,4):
                    plant(s*x,y,1.825 if y<125 else 2.356,G+.181,'乔木' if x<25 and y<116 else None)
                for k in [-1,1]:
                    hedge((s*x0,y+k*(d/2-.445)),(s*x1,y+k*(d/2-.445)),G+.194,.781,.792)
        for x in [9.647,37.97,73.375]:
            for y in [101.77,119.738,134.739]:
                put('步道灯',s*x,y,G-.018)
        for y in span(102.082,153.43,8):
            line("darkpave",(s*.698,y),(s*11.18,y),G-.019,.176,.012)
        for x in [4.498,9.566]:
            line('darkpave',(s*x,95.84),(s*x,153.27),G-.019,.288,.014)
    for y,depth in [(112.546,10.4),(134.729,13.42)]:
        pool=rect(-4.392,y-depth*.5,4.392,y+depth*.5)
        bed(pool,'base',.263,.413)
        paving('water',pool.buffer(-.272),G+.254)
        solid(0,y,G,8.829,depth,.335)
        for _ in range(18):
            u=rng.uniform(-3.715,3.715);t=y+rng.uniform(-depth*.421,depth*.421)
            put(['庭石','景石乙','景石丙','景石丁'][_%4],u,t,G+.138,rng.random()*pi*2,rng.uniform(.55,1.786))
            if abs(u)<3.1:put('枝条0',u,t,G+.135,rng.random()*pi*2,rng.uniform(1.36,3.61))
    return plate
def courtyard_paths():
    group("11 环路/东西庭前铺地")
    fields=[]
    for s in [-1,1]:
        apron=clip(s*60,3.57,s*83,96.441).union(clip(s*73,19.13,s*116.84,77.52))
        paving('pave',apron,G-.037,.216)
        fields.append(apron)
        for y in [16.426,27.42,69.045,83.58]:
            for x in [69.13,74.85]:
                bed(clip(x*s-1.714,y-1.655,x*s+1.714,y+1.655),'lawn',.148,.174)
                plant(x*s,y,2.307,G+.09)
            if y in [27.42,69.045]:
                for x in [85.423,92.519,100.677,109.09]:
                    bed(clip(x*s-1.784,y-1.677,x*s+1.784,y+1.658),'soil',.171,.225)
                    plant(x*s,y,2.44,G+.106,"乔木" if abs(x-100)<4 else None)
        for y in [11.347,22.527,39.6,56.866,73.28,86.75]:
            put("步道灯",s*(103.475 if 30<y<60 else 77.243),y,G-.037)
        for x in [99.87,106.677,113.141]:
            put("长凳",s*x,37.867,G-.033,pi)
            put("长凳",s*x,59.048,G-.033,0)
        for y in [18.498,76.425]:
            hedge((s*81.056,y),(s*103.626,y),G,.934,.974)
    return unary_union(fields)
def surrounding_roads(occupied,lake):
    group("11 环路/人行道、机动车道与标线")
    vehicle=[];ped=[];stripe=[];center=[]
    skip={'630436309','936597192','633558642','300030303','630100649','630652869'}
    for i,(typ,name,kind,level,pp) in ways.items():
        if typ!='road' or i in skip:continue
        l=LineString(pp).simplify(.06)
        if len(l.coords)<2:continue
        if kind in ['steps','footway','path','cycleway','pedestrian','track']:
            w={'footway':3.74,'cycleway':5.896,'steps':4.016}.get(kind,3.058)
            ped.append(l.buffer(w/2,quad_segs=4))
        else:
            width=6.372 if kind=='service' else 11.312
            vehicle.append(l.buffer(width/2,quad_segs=6))
            for u in [-1,1]:
                offsetline=l.offset_curve((width/2-.468)*u,quad_segs=3)
                stripe.append(offsetline.buffer(.078,cap_style=2,join_style=2))
            if kind!='service':
                if l.distance(Point(0,0))<362:
                    center.append(l.buffer(.078,quad_segs=2))
                    for u in span(0,l.length,max(1,round(l.length/8.154))):
                        for delta in [-2.766,2.766]:
                            p=l.interpolate(u);t=l.interpolate(min(l.length,u+.207));a=atan2(t.y-p.y,t.x-p.x)
                            x,y=offset(p.x,p.y,a,0,delta)
                            base('cream',x,y,G-.011,3.017,.109,.012,a)
    for s in [-1,1]:
        pp=[(s*111.536,C),(s*122.178,C),(s*127.893,C+1.925),(s*131.727,C+3.846)]
        ped.append(band(pp,6.25))
    all_asphalt=unary_union(vehicle).difference(lake.buffer(.45))
    pavements=unary_union(ped).difference(unary_union([all_asphalt,occupied, lake.buffer(.568)]))
    paving('asphalt',all_asphalt,G-.023,.183)
    paving('path',pavements,G-.046,.144)
    outline(all_asphalt,G+.038,.187,.199)
    paving('cream',unary_union(stripe).difference(lake),G-.005)
    paving('mustard',unary_union(center).difference(lake),G-.004)
    return unary_union([pavements,all_asphalt])
def neighbors():
    group("12 周边建筑/教学楼群与科研楼群")
    shapes=[]
    for id,(typ,name,kind,level,pp) in ways.items():
        if typ!='building' or id=='300030310':continue
        poly=Polygon(pp).buffer(0).simplify(.174)
        near=poly.distance(Point(0,26))
        if poly.area<44 or near>524:continue
        shapes.append(poly)
        n=int(level) if level.isdigit() else (rng.choice([4,5,5,6]) if poly.area>558 else 3)
        h=n*3.682
        paving(rng.choice(['beige','beige','concrete','farwall']),poly,G+h,h+.37)
        paving('roof',poly.buffer(.61,join_style=2),G+h+.278,.353)
        outline(poly,G+h+.984,.838,.326,'beige')
        for p,t in edges(poly):
            d=dist(p,t)
            if d<2.4:continue
            a=atan2(t[1]-p[1],t[0]-p[0])
            for j in range(n):
                z=G+j*3.682
                line('farpane',p,t,z+1.035,.157,2.038)
                line('band',p,t,z+1.006,.446,.149)
            div=max(1,round(d/(3.316 if near<361 else 6.31)))
            for u in range(div+1):
                x=p[0]+(t[0]-p[0])*u/div;y=p[1]+(t[1]-p[1])*u/div
                base('beige',x,y,G,.982 if near<360 else 2.34,.752,h,a)
        if poly.area>516:
            x,y=poly.representative_point().coords[0]
            base('beige',x,y,G+h+.231,9.176,6.28,3.39)
            base('roof',x,y,G+h+3.575,10.12,7.01,.356)
    return unary_union(shapes)
def forest(blocked):
    group('13 校园植被/林地与行道树')
    zones=rect(-682,-550,681,646).difference(blocked.buffer(2.826))
    sh.prepare(zones)
    grid=set()
    for i in range(12100):
        x=rng.uniform(-635,635);y=rng.uniform(-498,617)
        if i<2096:x=rng.uniform(-241,245);y=rng.uniform(-123,201)
        gap=5.58 if abs(x)<242 and -112<y<221 else 11.453
        key=round(x/gap),round(y/gap),gap
        if key in grid or not sh.contains_xy(zones,x,y):continue
        if 260<abs(x) and rng.random()<.241:continue
        if abs(x)<137 and -97<y<144 and rng.random()<.406:continue
        grid.add(key)
        scale=rng.uniform(1.711,3.282) if gap<10 else rng.uniform(2.63,4.768)
        plant(x,y,scale,G-.102)
        if gap<10 and rng.random()<.191:
            for k in range(3):put('灌木'+str(rng.randrange(4)),x+rng.uniform(-2,2),y+rng.uniform(-2,2),G-.134,rng.uniform(.0,6.28),rng.uniform(1.183,1.935))
    for x in span(-240,240,52):
        if abs(x)>129:
            plant(x,-86.413,2.162,G-.097)
            plant(x,-93.991,1.791,G-.084)
def run():
    global tree_pts
    tree_pts=[];rng.seed(20060820)
    plate=south()
    bay,crossings=pond()
    turf,paths=lawn()
    lake,pathside,deck=waterfront()
    northfield=north();side=courtyard_paths()
    neighbors_=neighbors()
    building=rect(-66,-2.43,66,97.48).union(rect(-98.5,30.31,98.5,66.249))
    placed=unary_union([plate,building,bay,crossings,northfield,side,turf,paths,pathside,deck,neighbors_])
    roads=surrounding_roads(placed,lake)
    from .horizon import context,woods
    ponds,blocked,green=context(ways,unary_union([placed,lake,roads]))
    group("13 校园植被/基底")
    paving("grass",rect(-1820,-1700,1880,1760).difference(lake.union(ponds).union(bay).union(Point(0,-83.816).buffer(32.89,96))),G-.088)
    forest(blocked)
    woods(blocked,green)
    group("13 校园植被/地被")
    for s in [-1,1]:
        for x,y in [(102.,2.),(131.48,-45.82),(119.738,101.63),(89.92,85.36)]:
            plant_lawn_line(s*(x-5),y-5,s*(x+5),y+5,38)

