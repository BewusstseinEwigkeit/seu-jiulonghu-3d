"""Rebated timber, cotton rag bevels, silk-bound mounts and physical track heads at A504."""
from .model import *
from .scholar import rectuv

def ring(at,u,v,width,height,profile):
    """An ordered cross-section swept around four true 45-degree mitres."""
    def corners(depth,t):
        a,b=width*.5-depth,height*.5-depth
        if a<=0 or b<=0:raise ValueError('装裱尺寸越界')
        return [at(u+s*a,v+j*b,t) for s,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    prior=None
    for inset,z,mat in profile:
        current=corners(inset,z)
        if prior:
            # Separate strips let a long-grain side meet the sawn end of the rail.
            if isinstance(mat,tuple):
                for d in range(2):
                    faces(mat[d],prior+current,[[i,(i+1)%4,4+(i+1)%4,4+i] for i in (d,d+2)])
            else:
                faces(mat,prior+current,[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)])
        prior=current
def paper(at,u,v,w,h,t,idx,vertical=False,cabinet=False):
    """Single mapped core and a continuous narrow undulating border, never a decal."""
    if vertical:
        key='inkpaper';r=(idx/6+.004,.016,(idx+1)/6-.004,.988)
    elif idx>=28:
        key='figures';i=idx-28
        a=i%2/2+.004;b=1-i//2/2-.004
        r=(a,b-.492,a+.492,b)
    elif idx>=12:
        key='leaves';i=idx-12
        a=i%4/4+.004;b=1-i//4/4-.004
        r=(a,b-.242,a+.242,b)
    else:
        key='album';a=idx%4/4+.0031;b=1-idx//4/3-.0042
        r=(a,b-.325,a+.244,b)
    def uv(x,y):
        a,b,c,d=r
        return [round(a+(c-a)*(x/w+.5),7),round(b+(d-b)*(y/h+.5),7)]
    X,Y=.5*w,.5*h
    margin=.009 if cabinet else .006
    def pos(x,y):
        wave=max(0.,1-min(X-abs(x),Y-abs(y))/margin)
        f=sin(x*91+y*127+idx*4.8)*.186+sin(y*34.-x*16.5+idx)*.221
        nib=wave*(.00013*sin(y*377+x*261+idx)+.00007*sin(x*541-y*453))
        curl=.00052+.0007*(.5+f)
        if cabinet:
            curl+=.00049+.00171*max(0.,(abs(x)*1.5-y)/(.441))**3
        return at(u+x+nib,v+y+nib,t+wave*curl)
    def corners(k):
        return [(a*(X-k),b*(Y-k)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    inner=corners(margin);edge=corners(0.)
    faces(key,[pos(*p) for p in inner],[[0,1,2,3]],[uv(*p) for p in inner])
    # A slightly lifted deckle casts a real contact shadow on the textile.
    for j in range(4):
        def sample(c,t):
            a,b=c[j],c[(j+1)%4]
            return tuple(p+(q-p)*t for p,q in zip(a,b))
        verts=[];coords=[];polys=[];sides=[]
        count=17 if cabinet else (21 if j%2 else 14)
        for k in range(count+1):
            a=sample(inner,k/count);b=sample(edge,k/count)
            verts.extend([pos(*a),pos(*b)])
            coords.extend([uv(*a),uv(*b)])
            sides.extend([pos(*b),at(u+b[0],v+b[1],t-.00017)])
            if k:polys.append([2*k-2,2*k-1,2*k+1,2*k])
        faces(key,verts,polys,coords)
        faces('leafedge',sides,polys)
def surround(at,x,y,z,w,h,index,vertical):
    # Distance normal to the wall grows towards the viewer.
    a=lambda u,v,t:(*at(u,-t),z+v)
    m='ramie' if index[0]%5 else 'shantung'
    wood=('blackpear','pearstile')
    ring(a,0,0,w,h,[(.002,.012,None),(.0001,.014,wood),(.0001,.071,wood),
          (.0013,.0736,wood),(.0034,.0746,wood),(.0071,.0746,wood),(.0081,.0734,'socket'),
          (.0093,.0734,'warmfret'),(.0103,.074,wood),(.0157,.074,wood),(.0174,.0729,wood),
          (.0221,.0682,wood),(.023,.066,'cncgroove'),(.0233,.0641,'warmfret'),
          (.0233,.0501,'socket'),(.0251,.049,'blackpear')])
    ring(a,0,0,w-.046,h-.046,[(.0,.046,None),(.0,.048,'binding'),(.0049,.048,'warmfret'),(.006,.047,'cutmat')])
    n=len(index)
    cell=(w-.063)/n
    for j,idx in enumerate(index):
        cx=cell*(j-(n-1)*.5)
        side=min(cell-.138,h-.246)
        W,H=(min(.568,w-.197),1.873) if vertical else (side,side)
        if n>1:W=H=min(cell-.054,h-.293)
        if idx%3==1 and not vertical:W-=.024;H-=.014
        dz=.012 if not vertical else .041
        # Dark piping surrounds an ecru inner mat. The bevel is cut towards the paper.
        ring(a,cx,dz,W+.047,H+.047,[(0.,.0393,None),(.0005,.0436,'binding'),
            (.002,.0436,'binding'),(.0036,.0436,'fret'),(.0045,.0436,'binding'),
            (.0148,.0436,'damask' if idx%3 else m),(.0156,.0436,'warmfret'),
            (.0198,.0436,'ramie'),(.0226,.0412,'cutmat'),(.023,.0407,'leafedge')])
        paper(a,cx,dz,W+.0034,H+.0034,.04022,idx,vertical)
def lamp(at,z,x,y,aim):
    def P(u,b,t):return (*at(u,b),z+t)
    base('powdercoat',*at(0,-.565),z+3.115,.067,.083,.044,aim,r=.002)
    column('socket',*at(0,-.565),z+3.081,.017,.042,16)
    column('aluminiumbody',*at(0,-.565),z+3.089,.018,.008,16)
    p=P(0,-.562,3.053);q=P(0,-.506,2.952)
    def sample(t):return tuple(a+(b-a)*t for a,b in zip(p,q))
    for j in (-1,1):
        rod('powdercoat',P(.037*j,-.565,3.101),P(.048*j,-.541,3.007),.0059)
        rod('socket',P(.044*j,-.541,3.007),P(.052*j,-.541,3.007),.0097,12)
        rod('aluminiumbody',P(.052*j,-.541,3.007),P(.053*j,-.541,3.007),.0046)
    for material,t0,t1,r in [('powdercoat',-.105,.003,.041),('socket',.0,.036,.0415),
         ('powdercoat',.036,.792,.044),('aluminiumbody',.792,.812,.0432),
         ('powdercoat',.812,.97,.045),('socket',.97,.998,.043),('reflector',.998,1.015,.037),
         ('washer',1.015,1.027,.032),('lightoptic',1.027,1.034,.0268)]:
        rod(material,sample(t0),sample(t1),r,20)
    for j in range(3):
        rod('aluminiumbody',sample(.081+j*.062),sample(.103+j*.062),.0445,20)
    return sample(1.082)

def cabinet_mount(x,s,key,title):
    # Tangent, up-slope, normal. The board sits on the fabric rather than in the glass.
    c=cos(.256);a=sin(.256)
    def M(u,v,t):
        return x-s*u,s*(.37-v*c+t*a),.8528+v*a+t*c
    yaw=0 if s<0 else pi
    part('binding',*M(0,0,.00165),.417,.487,.0042,yaw,.256)
    cloth=('damask','shantung','ramie','damask','ramie')[key%5]
    part(cloth,*M(0,0,.00515),.416,.486,.0033,yaw,.256)
    part('cutmat',*M(0,.011,.00721),.366,.366,.001,yaw,.256)
    ring(M,0.,0.,.4155,.4855,[(0.,.0032,None),(.0004,.0068,'binding'),(.0048,.00695,cloth),
        (.0064,.00695,'warmfret'),(.0072,.00695,'ramie'),(.0086,.00695,cloth)])
    ring(M,0.,.011,.387,.387,[(0.,.0066,None),(.0008,.0071,'binding'),(.0016,.0074,'binding'),
         (.0032,.0074,'fret'),(.0039,.0074,'binding'),(.0091,.0074,cloth),(.0115,.0074,'cutmat'),
         (.0125,.00726,'leafedge')])
    paper(M,0,.011,.348,.348,.00798,key,cabinet=True)
    # The paper pull and twin ties are visible from either long side.
    for u in (-.182,.182):
        part('folded',*M(u,.231,.0073),.009,.026,.0011,yaw,.256)
    part('ribbon',*M(.136,-.225,.00738),.009,.038,.00083,yaw,.256)
    # A folded museum card in a small channel with the actual title set on the front slope.
    part('blackpear',*M(0,-.236,.0122),.133,.037,.0098,yaw,.256,r=.0015)
    part('bronze',*M(0,-.25,.015),.135,.005,.005,yaw,.256)
    part('card',*M(0,-.234,.01755),.13,.046,.00152,yaw,.256)
    label(title,*M(0,-.2267,.01859),.01218*len(title),.01196,yaw,2,-pi/2+.256)
    label('纸本设色' if key not in (0,3,10,12,15,22,27) else '纸本水墨',*M(0,-.2424,.01855),.0249,.00565,yaw,2,-pi/2+.256)
    part('warmfret',*M(0,-.2357,.0185),.057,.00058,.00023,yaw,.256)


def soil():
    """A shared saucer and weathered potting mix sit on the original scanned pot."""
    proto('展室盆托')
    column('earthenware',0,0,.0002,.216,.0128,40)
    verts=[];fs=[]
    for j,(r,z) in enumerate(((.201,.0002),(.223,.009),(.239,.049),(.237,.054),(.229,.054),(.224,.053),(.211,.014))):
        for i in range(48):
            a=i*2*pi/48
            verts.append((cos(a)*r,sin(a)*r,z))
            if j:
                u=(j-1)*48+i;v=(j-1)*48+(i+1)%48
                fs.append([u,v,v+48,u+48])
    faces('earthenware',verts,fs)
    gen=random.Random(6334)
    # The mix slopes down to the rim. All rocks and bark use this same height function.
    def surface(x,y):
        r=min(1.,hypot(x,y)/.26)
        return (.442+.011*(1.-r*r)+.003*cos(34*x)*sin(31.*y)+.0027*sin(53.*x+37.*y)
               +.0021*cos(79*y-.37)*sin(102*x+.9)+.0017*cos(178*x-139*y))
    v=[(0,0,surface(0,0))];f=[];sides=89
    for i in range(1,18):
        r0=.259*i/17
        for j in range(sides):
            a=2*pi*(j+.244*sin(i*7.872))/sides
            r=r0+gen.uniform(-.0028,.0028)
            x=r*cos(a);y=r*sin(a)
            v.append((x,y,surface(x,y)+gen.uniform(-.0022,.0022)))
            q=1+(i-1)*sides;u=q+j;t=q+(j+1)%sides
            if i==1:f.append([0,u,t])
            else:f.extend([[u-sides,u,t],[u-sides,t,t-sides]])
    faces('humus',v,f)
    # Broken red clay, mineral chips, fibrous bark and a few small pale granules.
    for n in range(797):
        a=gen.random()*2*pi;r=.252*sqrt(gen.random())
        x=r*cos(a);y=r*sin(a)
        z=surface(x,y)-.00048
        width=gen.uniform(.0028,.0098)*(1.92 if n%17==0 else 1.)
        h=width*gen.uniform(.43,.96)
        pick=gen.random()
        mat='perlite' if pick>.941 else 'earthenware' if pick>.867 else 'drycrumb' if pick>.382 else 'humus'
        if pick>.941:width*=.53;h*=.58
        if n%5 and n%11:
            oval(mat,x,y,z,width,width*.87,h,5,3)
        else:
            part(mat,x,y,z,width*2.43,width*1.38,h*1.74,a,gen.uniform(-.54,.54),gen.uniform(-.63,.63),5)
    for n in range(41):
        d=gen.uniform(.061,.214);a=gen.random()*2*pi
        x=d*cos(a);y=d*sin(a)
        theta=a+gen.uniform(-1.4,1.4);w=gen.uniform(.024,.064)
        mat='mulch' if n%3 else 'earthenware'
        for j in range(5):
            q=(j*.20-.5)*w
            u,v=offset(x,y,theta,q,sin(j*.86)*.0035)
            part(mat,u,v,surface(u,v)+.00147,w*.243,.0031,.0018,theta+.191*cos(j),j*.14,sin(j*.86)*.153)


def facet_glass(s):
    """A closed float-glass panel with polished arrises and clipped corners.
    The rim and the two broad faces share vertices, including at the rebates."""
    c=cos(.593);b=sin(.593)
    v=[];side=[]
    for inset,z in ((.00073,-.004),(.0,-.00327),(.0,.00288),(.00112,.004)):
        u=1.2359-inset;w=.314-inset
        for x,t in ((-u,-w),(u,-w),(u,w),(-u,w)):
            v.append((x,s*(.401+t*c+z*b),.998-t*b+z*c))
    for j in range(3):
        for i in range(4):
            u=4*j+i;w=4*j+(i+1)%4
            side.append([u,w,w+4,u+4])
    f=[[3,2,1,0],[12,13,14,15]]+side
    faces('museumglass',v,f if s>0 else [l[::-1] for l in f])

def diffuser(x,y,z):
    # Linear return air assembly with opposed vanes and slits into the rear casing.
    base('powdercoat',x,y,z-.023,1.194,.256,.041)
    base('socket',x,y,z-.027,1.146,.211,.006)
    for j in range(14):
        part('aluminiumbody',x,y+.014*(j-6.5),z-.032,1.135,.0046,.016,0,.44 if j<7 else -.44)
    for i in (-1.,-.5,0,.5,1.):
        base('powdercoat',x+i*.571,y,z-.041,.011,.218,.026)
    for u in (-1,1):
        base('powdercoat',x,y+.109*u,z-.039,1.154,.011,.026)
        for side in [-1,1]:
            screw_x=x+side*.556
            column('anod',screw_x,y+u*.116,z-.024,.0044,.0032,12)



def cut_off_lamp(x,y,z,wide=False,on=True):
    """Recessed luminaire, single visible source. z is the finished soffit."""
    n=36
    r=.078 if wide else .060
    def ring(r0,h0,r1,h1,key):
        v=[];f=[]
        for j in range(n):
            a=2*pi*j/n
            for b,t in ((r0,h0),(r1,h1)):
                v.append([x+b*r*cos(a),y+b*r*sin(a),z+t*r])
            u=2*j;w=(u+2)%(2*n)
            f.append([u,u+1,w+1,w])
        faces(key,v,f)
    # A rolled painted bezel, two concentric black anti-glare steps and
    # an aluminised reflector protect the diffuser at high viewing angles.
    collar=.802 if wide else .731
    ring(1.,.009,1.,-.289,'powdercoat')
    ring(1.,-.289,.976,-.313,'aluminiumbody')
    ring(.976,-.313,collar,-.313,'powdercoat')
    ring(collar,-.313,collar-.021,-.301,'socket')
    ring(collar-.021,-.301,collar-.041,-.244,'washer')
    ring(collar-.041,-.244,collar-.059,-.244,'socket')
    ring(collar-.059,-.244,collar-.071,-.219,'washer')
    inner=.606 if wide else .524
    ring(collar-.071,-.219,inner,-.088,'reflector')
    ring(inner,-.088,inner-.011,-.074,'socket')
    v=[[x,y,z-.099*r]];uv=[[.5,.5]];f=[]
    for j in range(n):
        a=2*pi*j/n;u=cos(a);b=sin(a)
        v.append([x+(inner-.011)*r*u,y+(inner-.011)*r*b,z-.074*r])
        uv.append([.5+.5*u,.5+.5*b])
        f.append([0,(j+1)%n+1,j+1])
    faces(('spilldisc' if wide else 'irisdisc') if on else 'warm',v,f,uv)

def strip_lens(s):
    """Convex opal diffuser under a continuous aluminium lip, in local coordinates."""
    v=[];f=[];uv=[]
    profile=[(.1209,1.1361),(.1237,1.1357),(.1248,1.1341),(.1251,1.1324),
             (.1252,1.1283),(.1249,1.1252),(.1242,1.1239),(.1228,1.1231),(.1209,1.1231)]
    for i,(y,z) in enumerate(profile):
        for j in (-1,1):
            v.append([1.2145*j,s*y,z])
            uv.append([.5+.5*j,(z-1.123)/.0132])
        if i:
            a=i*2
            quad=[a-2,a-1,a+1,a]
            f.append(quad if s>0 else quad[::-1])
    faces('shelfled',v,f,uv)
    for j in (-1,1):
        base('aluminiumbody',j*1.218,s*.1183,1.1215,.007,.017,.016,r=.0008)
        base('washer',j*1.206,s*.1259,1.1222,.016,.0015,.0013)
    base('socket',0,s*.1232,1.1212,2.437,.006,.00154)
    base('satin',0,s*.1266,1.1361,2.462,.0048,.00145)

