"""B201 glazed reading room, 2F south gallery and B204 exhibition, based on SEU's 2024 VR tour.
The display art is a separate UV-mapped layer, independent of the shell and the camera.
"""
from .model import *
from .garden import lathe

def tile(i):
    a=i%3/3+.003;b=1-(i//3+1)/3+.003
    c=a+1/3-.006;d=b+1/3-.006
    return [[a,b],[c,b],[c,d],[a,d]]

def art(i,x,y,z,w,h,a=0,wall='fresco',back=True):
    # The print faces -local Y. Thin shadow gap and back board are modelled separately.
    if back:
        base('backboard',*offset(x,y,a,0,.036),z-.5*h,w+.01,.067,h+.01,a)
        base('oak',*offset(x,y,a,0,.006),z-.5*h,w,.009,h,a)
    v=[(*offset(x,y,a,u),z+t) for u,t in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]
    uv=tile(i)
    if wall=='scroll':
        # Select a region of the correct aspect from a 4:1 mural. No stretched faces.
        factor=min(.49,.121*(w/h));c=.5
        b=1-(i+1)*.25+.0034;t=b+.2432
        uv=[[c-factor,b],[c+factor,b],[c+factor,t],[c-factor,t]]
    elif wall=='fresco':
        # Vertical frieze. Keep the figures in natural proportions.
        cx=sum(u for u,_ in uv)/4;cy=sum(v0 for _,v0 in uv)/4
        uv=[[cx+(u-cx)*min(1,w/h),cy+(v0-cy)*min(1,h/w)] for u,v0 in uv]
    faces(wall,v,[[0,1,2,3]],uv)
def roundel(x,y,z,r,a=0,i=4):
    l,t=tile(i)[0]
    u0,v0=l+.163,t+.163
    v=[(x,y,z)];uv=[(u0,v0)]
    for j in range(48):
        co,si=cos(2*pi*j/48),sin(2*pi*j/48)
        v.append((*offset(x,y,a,r*co),z+r*si))
        uv.append([u0+.156*co,v0+.156*si])
    faces('fresco',v,[[0,j,j%48+1] for j in range(1,49)],uv)
def planter():
    for k in range(3):
        rnd=random.Random(3248+k)
        proto('龙血树'+str(k))
        base('potgrey',0,0,.012,.357,.357,.036)
        lathe('potgrey',[(.122,.038),(.148,.051),(.19,.297),(.202,.318),(.207,.354),(.182,.361),(.172,.315)],18)
        column('soil',0,0,.316,.184,.016,18)
        for ix in range(5):
            v=[];f=[]
            for _ in range(34):
                a=rnd.random()*2*pi;h=rnd.uniform(.429,.921)
                d=rnd.uniform(.175,.593)
                z0=rnd.uniform(.339,.487)
                drop=rnd.uniform(.14,.98)
                sw=rnd.uniform(.011,.027)
                p=len(v)
                for j in range(13):
                    t=j/12
                    u=d*(.041+.962*sin(t*1.697)**1.237)+.027*cos(t*2*pi)
                    z=z0+h*(1-(1-t)**2.43)-drop*(t**2)*.796
                    for side in (-1,0,1):
                        w=sw*side*(.237+.763*sin(pi*t)**.53) if j!=12 else side*.0008
                        v.append((*offset(0,0,a,u+abs(w)*.166,w),max(.038,z-abs(w)*.476)))
                    if j:
                        a0=p+3*j-3
                        for t0 in (a0,a0+1):f.append([t0,t0+1,t0+4,t0+3])
            faces(['olive','darkleaf','leaf4','olive','leaf3'][ix],v,f)
    proto('大厅盆树')
    lathe('potgrey',[(.001,.019),(.247,.021),(.238,.038),(.206,.053),(.22,.53),(.222,.579),(.191,.582)],24)
    column('soil',0,0,.534,.189,.027,24)
    rn=random.Random(12153)
    rod('bark',(0,0,.56),(-.021,-.018,1.457),.046)
    for j in range(19):
        a=j*2.3999
        z=1.103+.028*j
        end=(*offset(0,0,a,rn.uniform(.146,.355)),z+rn.uniform(.389,.749))
        rod('bark',(0,0,min(1.445,z)),end,.008)
        v=[];f=[]
        for _ in range(23):
            az=rn.uniform(0,2*pi)
            h=rn.uniform(-.176,.241);d=rn.uniform(.098,.239)
            l=rn.uniform(.091,.187);m=len(v)
            for u,b,h0 in [(0,0,0),(.46,-.302,.148),(.488,0,.219),(.51,.281,.14),(1,0,-.26)]:
                v.append((*offset(*end[:2],az,d+l*u,b*l),end[2]+h+l*h0))
            f.extend([[m+t for t in q0] for q0 in [(0,1,2),(0,2,3),(1,4,2),(2,4,3)]])
        faces(['olive','leaf','darkleaf','leaf3'][j%4],v,f)

def court_glazing():
    group('04 双庭院/西庭二层走廊外窗')
    x0=-44.618;x1=-12.56;y=23.79
    block('travertine',(x0+x1)/2,y-.04,-.041,x1-x0,.48,1.252)
    base('ivory',(x0+x1)/2,y-.096,1.188,x1-x0,.624,.055)
    base('warm',(x0+x1)/2,y,3.391,x1-x0,.429,1.17)
    for i,x in enumerate(span(x0,x1,8)):
        w=(x1-x0)/8
        for a in [-1,1]:
            base('travertine',x+a*(w/2-.225),y,1.167,.456,.511,2.277)
        base('optiglass',x,y-.038,1.236,w-.859,.023,2.132)
        for j in range(5):
            u=x+(w-.886)*(j/4-.5)
            base('anod',u,y-.039,1.228,.06,.136,2.162)
            base('alu',u,y-.119,1.264,.031,.018,2.119)
            if j in [0,3]:
                x0a=u+.373
                for h in [1.275,1.841]:base('anod',x0a,y-.122,h,.722,.097,.036)
                for v in [-.343,.343]:base('anod',x0a+v,y-.122,1.276,.035,.096,.591)
                base('inox',x0a,y-.209,1.307,.144,.031,.022)
        for z in (1.209,1.873,3.305):
            base('anod',x,y-.047,z,w-.838,.154,.082)
    solid((x0+x1)/2,y,1.195,x1-x0,.22,3.478)

def passage():
    group("22 馆舍/西廊 · 西庭窗与铝合金内窗")
    left=-44.63;right=-17.346
    cx=(left+right)*.5;u=right-left
    y=19.615;high=3.453
    base('plaster',cx,21.696,high,u+.074,4.21,.185)
    base('porcelain',cx,21.546,.002,u,4.023,.006)
    for k in [-1,1]:base('inlay',cx,21.535+k*1.938,.008,u,.031,.0017)
    base('travertine',cx,y,.0,u,.264,.286)
    base('ivory',cx,y+.025,.278,u,.384,.045)
    base('optiglass',cx,y,.326,u,.021,3.15)
    solid(cx,y,.0,u,.191,4.126)
    for z in [.317,1.633,2.891,3.296]:
        base('satin',cx,y+.009,z,u,.171,.083)
        base('anod',cx,y+.107,z+.031,u,.014,.017)
    n=25
    bay=u/n
    for j in range(n+1):
        x=left+bay*j
        base('satin',x,y+.003,.323,.067,.147,3.102)
        base('anod',x,y+.081,.332,.018,.012,3.102)
        if j%3==0 and j<n:
            for k in [-1,1]:base('satin',x+bay*.5+k*(bay*.5-.066),y+.058,1.734,.043,.086,1.119)
            for z in [1.722,2.833]:base('satin',x+bay*.5,y+.059,z,bay-.118,.087,.041)
    for j,x in enumerate([-43.272,-39.644,-35.582,-31.519,-27.699,-23.434,-19.24]):
        put('龙血树'+str(j%3),x,22.919,.009,j*1.678,[.883,1.021,1.085,.958][j%4])
        solid(x,22.919,0,.477,.477,.89)
    for x in [-39.231,-24.713]:
        base('anod',x,23.268,.261,.411,.04,.179)
        label('←   出口',x,23.245,.353,.338,.102,0,0)
    for x in span(left,right,5):
        base('plaster',x-2.662,21.622,3.296,.237,4.088,.179)
        for y0 in [20.138,23.18]:
            column('warm',x,y0,3.433,.112,.019,16)
            column('tube',x,y0,3.424,.088,.012,16)
    group('26 特展/二层西廊 · 藻井纹样与橱窗画幅')
    for j in range(n):
        if j%3==1:continue
        x=left+bay*(j+.5)
        idx=[2,0,8,3,6,7,0,2,5,1,8,6][j%12]
        art(idx,x,y+.043,1.021,bay-.114,1.201,pi,'print',False)
        art(idx,x,y-.053,1.021,bay-.114,1.201,0,'print',False)
    for j,x in enumerate(span(left,right,5)):
        w=3.613
        base('backboard',x,21.672,3.373,w,w,.059)
        for k in [-1,1]:
            base('silk',x+k*(w/2-.055),21.672,3.367,.111,w,.023)
            base('silk',x,21.672+k*(w/2-.055),3.367,w-.206,.115,.023)
        d=w*.47
        faces('coffer',[(x-d,21.672-d,3.366),(x-d,21.672+d,3.366),(x+d,21.672+d,3.366),(x+d,21.672-d,3.366)],[[0,1,2,3]],tile(4))
    group("22 馆舍/B201 天花格栅")
    base('iron',-31.,11.47,3.966,27.17,16.106,.189)
    for x in span(-44.22,-17.99,36):
        base('vent',x,11.479,3.827,.041,15.931,.173)
    for x in span(-44.234,-17.974,11):
        base('satin',x,11.477,3.757,.178,15.928,.093)
        base('cooltube',x,11.477,3.732,.128,15.86,.028)
    # A real opening at the end of the hall, with a 2.1 m clear width.
    x=left-.012
    for yc,d in [(20.327,1.41),(23.452,.576)]:
        block('travertine',x,yc,0,.271,d,3.536)
    for y0 in [21.025,23.157]:base('anod',x,y0,0,.345,.092,2.636)
    base('travertine',x,22.083,2.654,.283,2.231,.828)
    base('anod',x,22.083,2.586,.344,2.244,.099)
    block('walnut',x-.708,20.98,.016,1.42,.068,2.56)
    label('B204    展览中心',x+.157,22.093,2.932,1.845,.213,pi*.5,2)

def fixtures():
    proto('防盗天线')
    base('spun',0,0,.012,.174,.828,.181,r=.008)
    base('anod',0,0,.174,.169,.778,.021,r=.006)
    base('satin',0,0,.189,.125,.722,.138,r=.009)
    base('display',-.091,0,.053,.009,.093,.054)
    def strip(p,t,w,d,mat):
        y,z=p;u,v=t
        part(mat,0,(y+u)*.5,(z+v)*.5,w,hypot(v-z,u-y)+.012,d,0,atan2(v-z,u-y))
    loop=[(-.33,.317),(-.33,1.603),(-.173,1.747),(.172,1.747),(.33,1.603),(.33,.317),(-.33,.317)]
    for i in range(6):strip(loop[i],loop[i+1],.086,.052,'spun')
    for j in range(2):
        z=.365+.572*j
        strip((-.321,z+.634),(.321,z),.057,.051,'satin')
    for s in [-1,1]:
        base('alu',0,.33*s,.335,.063,.018,1.241)
        base('mirror',0,.345*s,.414,.018,.014,1.119)
    base('signal',0,.017,1.772,.071,.207,.009)
    proto('手绘导览屏')
    base('satin',0,0,.016,.667,1.311,.054,r=.017)
    base('ivory',0,.0,.057,.397,1.044,.728)
    for s in [-1,1]:
        base('paint',0,.517*s,.126,.248,.016,.68)
    # Diagonal display, normal directed toward approaching readers.
    t=-.637
    def pix(m,x,y,z,w,d,h):
        part(m,x*cos(t)+z*sin(t),y,1.021+z*cos(t)-x*sin(t),w,d,h,0,0,t)
    pix('jet',0,0,.0,1.132,1.468,.084)
    pix('plate',0,0,.047,1.062,1.39,.008)
    pix('display',0,0,.041,1.056,1.382,.007)
    for y in [-.493,0,.493]:
        for x in [-.21,.033,.222]:
            pix('teal' if y==0 else 'anod',x,y,.052,.146,.36,.008)
    pix('cyan',.397,0,.052,.045,1.272,.008)
    proto('吸顶灯')
    column('linen',0,0,-.013,.097,.014,18)
    column('vent',0,0,-.014,.079,.011,18)
    column('tube',0,0,-.016,.072,.011,18)
    proto('方形风口')
    base('white',0,0,-.019,.542,.542,.021)
    for j in range(4):
        l=.454-j*.091
        base('vent',0,0,-.024-j*.008,l,l,.012)
        base('paint',0,0,-.028-j*.008,l-.024,l-.024,.009)
    proto('半球机')
    column('ivory',0,0,-.044,.083,.049,16)
    lathe('jet',[(.003,-.126),(.037,-.114),(.061,-.095),(.075,-.062),(.073,-.043)],16)
    proto('新书展架')
    base('walnut',0,0,0,2.262,.975,.139,r=.016)
    for s in [-1,1]:
        for j in range(4):
            y=(.403-.091*j)*s;z=.137+j*.284
            base('wood',0,y,z,2.22,.151,.061)
            base('oak',0,y+.074*s,z,2.216,.029,.086)
            for k in range(9):
                x=(k-4)*.24
                part('book'+str((k*5+3*j+s+13)%12),x,y,z+.15,.189,.044,.254,0,.219*s)
                part('paper',x,y,z+.161,.166,.046,.181,0,.219*s)
                part('book'+str((k*5+3*j+s+13)%12),x,y,z+.128,.166,.048,.093,0,.219*s)
        for x in [-1.128,1.128]:part('walnut',x,.249*s,.62,.059,.361,1.198,0,s*.284)
    base('wood',0,0,.106,2.18,.19,1.217)
    base('walnut',0,0,1.309,2.309,.32,.077)
    for s in [-1,1]:base('alu',0,.148*s,1.347,2.226,.03,.009)

def foyer():
    fixtures()
    group('22 馆舍/南门横厅 · 白石与筒灯')
    # 3F edge leaves a double-height entrance until y=10.82.
    base('porcelain',0,11.947,.006,33.787,2.302,.009)
    base('porcelain',0,16.22,.006,13.608,6.231,.009)
    for s in [-1,1]:
        base('travertine',s*14.61,15.3,.006,5.489,4.396,.009)
    base('inlay',0,10.812,.014,33.772,.052,.002)
    base('inlay',0,13.074,.014,33.772,.033,.002)
    for x,d0,d1 in [(0.,10.822,13.112),(0.,13.101,21.629)]:
        wid=34.49 if d0<11 else 13.726
        base('plaster',x,(d0+d1)*.5,3.684,wid,d1-d0,.399)
        if d0<11:base('plaster',x,d0+.098,4.069,wid,.198,.471)
        for s in [-1,1]:base('anod',x+s*wid*.496,(d0+d1)*.5,3.68,.021,d1-d0,.014)
    for i,x in enumerate(span(-16.4,16.4,14)):
        for y in (11.122,12.772):
            for u in (-.273,.273):put('吸顶灯',x+u,y,3.684)
        if i%4==0:put('方形风口',x-.61,11.996,3.684)
        if i%4==1:put('半球机',x+.623,12.428,3.684)
        if i%3==2:
            column('linen',x,11.991,3.644,.064,.046,12)
            column('vent',x,11.991,3.643,.042,.024,12)
    for s in [-1,1]:
        for x in [1.62,4.87]:
            for y in [13.867,16.711,19.481]:
                put('吸顶灯',s*x,y,3.684)
        for y in [14.252,17.782,20.018]:
            base('anod',s*6.636,y,3.651,.153,2.063,.039)
            base('cooltube',s*6.636,y,3.645,.108,2.018,.011)
        for x in [7.287,11.733]:
            base('travertine',s*x,9.817,.005,.899,1.415,8.313)
            solid(s*x,9.817,0,.899,1.415,4.476)
            for zz in [.21,1.069,1.939,2.824,3.684]:
                base('inlay',s*x,9.819,zz,.902,1.421,.007)
        block('travertine',s*11.818,14.203,0,.639,1.618,3.984)
        base('inlay',s*11.818,14.203,.008,.648,1.625,.128)
        put('大厅盆树',s*12.276,13.404,.014,s+.21,1.128)
        solid(s*12.276,13.404,0,.496,.511,1.779)
        put('大厅盆树',s*15.798,10.587,.0,s+1.36,.925)
        solid(s*15.798,10.587,0,.479,.479,1.737)
        x=s*13.209
        y=11.866
        base('jade',x,y,3.208,.071,.493,.202)
        base('black',x,y,3.398,.08,.538,.057)
        column('alu',x,y,3.441,.012,.268)
        for a in [-pi/2,pi/2]:
            label('出口   EXIT',x+.039*sin(a),y,3.311,.41,.108,a)
        for i in range(4):
            x=s*(.826+i*1.264)
            put('防盗天线',x,9.084,.012)
            solid(x,9.084,0,.179,.816,1.767)
        x=s*5.56
        block('walnut',x,9.07,.021,1.108,.778,.861)
        base('wood',x,9.07,.862,1.283,.88,.089,r=.016)
        base('anod',x,9.087,.963,.376,.192,.058)
        base('anod',x,9.08,1.001,.096,.058,.264)
        base('graphite',x,9.094,1.112,.505,.074,.284)
        base('display',x,9.135,1.139,.451,.015,.232)
    base('slatefloor',0,8.081,.001,11.608,2.914,.009)
    put('手绘导览屏',-3.228,14.141,.016)
    solid(-3.228,14.141,0,1.011,1.431,1.379)
    put('新书展架',-5.499,16.868,.014,pi/2)
    solid(-5.499,16.868,0,.985,2.342,1.422)
    # A wall-mounted digital directory at the stair return. Decoration charts, no live data.
    x=6.364;y=17.516
    block('travertine',x,y,.004,.271,6.972,3.702)
    base('graphite',x-.176,y,.921,.118,5.331,1.989)
    x-=.244
    base('indigo',x,y,.979,.029,5.204,1.864)
    label('东南大学图书馆      ｜      馆舍导览',x-.026,y,2.643,2.73,.18,-pi/2,0)
    for j,txt in enumerate(['特藏','外文图书','报刊阅览','综合服务','新书阅览']):
        z=2.368-j*.26
        label(str(5-j)+' F     '+txt,x-.026,y+1.484,z,.92,.113,-pi/2,0)
        base('cyan',x-.024,y-.412,z-.108,.009,2.713,.008)
        for k in range(2):
            base(['cyan','display'][k],x-.03,y-.669+1.37*k,z-.048,.019,1.038-j*.093,.094)
    for j in range(13):
        yy=y-2.388+j*.081
        base('cyan',x-.022,yy,1.237,.007,.039,.34+.465*(.5+.5*sin(j*3.764)))
    for u in [-1.846,0,1.846]:
        put('龙血树1',x-.433,y+u,.018,1.16*u,.616)
        solid(x-.433,y+u,0,.311,.311,.76)


def exhibition():
    # The west annex is kept traversable from the west staircase across the 2F landing.
    group('22 馆舍/B204 展览中心 · 墙板与裸顶')
    label('B204    展览中心',-61.712,48.28,3.219,3.924,.384,pi*.5,2)
    base('slatefloor',-78.239,39.856,.003,31.703,13.816,.009)
    base('iron',-78.239,39.856,4.36,31.703,13.816,.034)
    # Structural steel, exposed supply/return ducts, supply diffusers, fire sprinkler runs.
    for j,x in enumerate(span(-93.912,-62.41,13)):
        for z in [4.016,4.265]:
            base('iron',x,39.866,z,.162,13.799,.026)
        base('iron',x,39.866,4.025,.025,13.8,.254)
        if j%3==1:
            base('graphite',x+.596,39.866,3.986,.692,13.761,.307)
            for y in span(33.331,46.398,8):
                base('iron',x+.596,y,3.981,.717,.039,.316)
                base('joint',x+.596,y-.518,3.97,.612,.613,.031)
                for i in range(9):base('iron',x+.596,y-.783+i*.068,3.961,.576,.027,.022)
        if j%3!=1:
            rod('graphite',(x+.346,33.,4.13),(x+.346,46.62,4.13),.053)
            for y in (34.553,38.182,42.813,45.628):
                column('joint',x+.346,y,3.844,.021,.287)
                column('alu',x+.346,y,3.836,.041,.019)
    for j,y in enumerate([34.119,36.748,40.468,44.735,46.292]):
        base('graphite',-78.24,y,3.884,31.426,.099,.144)
        rod('iron',(-93.784,y+.276,3.889),(-62.701,y+.276,3.889),.044)
        for x in span(-93.819,-62.424,17):column('iron',x,y,3.833,.012,.509,6)
    # The central columns are retained. Dark cladding and plinths mask joints in the flats.
    for x in [-70,-79,-88]:
        base('graphite',x,39.42,.012,.697,.703,4.346)
        base('iron',x,39.42,.014,.72,.724,.126)
    # Fresco spotlights are specified once, shared with the native renderer.
    def panel(x,y,a,w,mat='panel',pitch=1.214,spot=True):
        d=w/max(1,round(w/pitch))
        block(mat,*offset(x,y,a,0,.079),.009,w,.157,3.476,a)
        for h,H in [(.017,.072),(2.925,.023),(3.441,.066)]:
            base('iron',x,y,h,w,.194,H,a)
        for j in range(1+round(w/pitch)):
            base('iron',*offset(x,y,a,-w/2+j*d),.014,.023,.189,3.442,a)
        if not spot:return
        xx,yy=offset(x,y,a,0,-1.12)
        base('iron',xx,yy,3.698,w,.06,.098,a)
        for b in span(-w/2,w/2,max(1,round(w/2.068))):
            p=offset(x,y,a,b,-1.12)
            column('iron',*p,3.561,.021,.467)
            o=(*p,3.583);t=(*offset(x,y,a,b,-.948),3.299)
            rod('iron',o,t,.081,12)
            rod('bulb',t,(*offset(x,y,a,b,-.941),3.289),.064,12)
            world.setdefault('spots',[]).append([[q(n) for n in (*offset(x,y,a,b,-.914),3.251)],[q(n) for n in (*offset(x,y,a,b,-.065),1.623)]])
    panel(-77.162,33.396,pi,27.697)
    panel(-91.049,35.275,pi*.5,3.755,'parchment')
    panel(-92.134,37.153,pi,2.163,'parchment',1.2,False)
    panel(-93.239,41.424,pi*.5,8.586,'parchment')
    panel(-63.313,39.522,-pi*.5,12.261)
    panel(-80.361,45.672,0,19.641)
    panel(-67.651,45.672,0,3.319,'parchment')
    panel(-85.216,36.654,-pi*.5,6.47)
    panel(-85.357,36.654,pi*.5,6.47,'parchment',1.32,False)
    panel(-75.563,42.293,pi*.5,6.711,'parchment')
    panel(-75.688,42.293,-pi*.5,6.711)
    # Rear of partitions, lintel and directional plaque above the door.
    for x,w in [(-80.361,19.641),(-67.651,3.319)]:
        base('travertine',x,45.853,.012,w,.044,3.497)
        base('backboard',x,45.869,.022,w,.043,.083)
    base('iron',-69.91,45.768,3.467,7.487,.41,.156)
    label('展览中心    EXHIBITION',-71.762,45.888,2.162,2.243,.218,pi,2)
    for x in [-91.629,-69.914,-64.799]:
        base('jade',x,45.403,3.279,.553,.079,.194)
        label('安全出口',x,45.352,3.377,.448,.107)
        column('anod',x,45.4,3.413,.018,.838)
    group('26 特展/千年莫高 · 展画与序厅')
    # Moveable prints. Empty slots, a folded fan-shaped panel and vertical hanging scrolls.
    for x,w,h,i in [(-89.547,1.932,2.03,2),(-87.393,1.268,2.057,7),(-82.937,3.451,1.987,3),(-78.533,3.521,1.912,6),(-74.351,3.597,2.104,8),(-69.832,4.469,1.792,2),(-65.681,2.678,1.665,1)]:
        art({3:0,6:1,8:2,2:3}.get(i,i) if w>3 else i,x,33.497,1.773,w,h,pi,'scroll' if w>3 else 'fresco')
    for y,w,h,i in [(37.865,.618,2.17,7),(41.116,5.377,1.947,3),(44.487,.719,2.306,5)]:
        art(i if w<3 else 0,-93.119,y,1.715,w,h,pi/2,'scroll' if w>3 else 'fresco')
    art(1,-90.932,35.36,1.756,1.957,2.015,pi/2)
    for y,w,h,i in [(35.239,1.748,2.011,5),(37.771,1.771,2.123,0),(40.233,.824,2.204,7),(43.261,3.578,1.85,1)]:
        art(i,-63.427,y,1.699,w,h,-pi/2,'scroll' if w>3 else 'fresco')
    art(3,-85.468,36.631,1.767,4.933,2.221,pi/2,'scroll')
    art(1,-85.103,36.626,1.658,5.43,2.115,-pi/2,'scroll')
    art(2,-75.451,42.232,1.627,5.15,2.236,pi/2,'scroll')
    art(3,-75.811,42.244,1.644,5.263,2.184,-pi/2,'scroll')
    art(0,-72.741,45.555,1.624,3.783,1.864,0,'scroll')
    art(7,-67.622,45.553,1.54,1.499,2.1)
    # Eight roundels on the long vermilion wall with applied brass lettering.
    x=-82.687;y=45.537
    base('brocade',x,y+.064,.012,14.97,.101,3.424)
    base('seal',x,y+.01,.481,14.91,.035,2.826)
    base('bronze',x,y-.029,3.158,14.91,.014,.021)
    base('bronze',x,y-.031,.512,14.91,.017,.013)
    label('千年莫高',x-6.174,y-.052,2.326,1.755,.449,0,1)
    label('万里丝路',x-6.172,y-.054,1.771,1.734,.452,0,1)
    label('敦煌艺术展',x-6.176,y-.05,1.179,1.163,.18,0,0)
    for j,title in enumerate(['飞天','藻井','山水','乐舞','供养人','莲花','经变','纹样']):
        b=x-4.488+1.475*j
        roundel(b,y-.036,1.859,.421,i=[2,4,7,8,5,1,3,0][j])
        label(title,b,y-.049,1.147,len(title)*.183,.177,0,1)
        base('bronze',b,y-.029,.967,.638,.011,.009)
    for x in [-77.64,-88.686,-65.185]:
        put('大厅盆树',x,46.524,.013,2.73*x,.937)
        solid(x,46.524,.011,.528,.528,1.787)
    for y in (38.648,40.758):
        put('阅览沙发',-90.109,y,.009,-pi*.5)
        solid(-90.109,y,.013,.961,2.082,.846)
    for x in [-80.619,-71.949]:
        put('阅览沙发',x,37.122,.009,pi,.965)
        solid(x,37.122,.013,1.979,.927,.872)
    # Move the geological collection to the other half of the annex.
    group('22 馆舍/B204 岩石与矿物陈列')
    base('linen',-78.3,61.688,.011,26.708,.176,3.754)
    label("地质陈列",-78.3,61.572,2.002,3.312,.72,0,2)
    for y in (52.622,56.736,59.765):
        for x in (-66.23,-73.386,-82.278,-90.966):
            base('walnut',x,y,.014,2.331,1.299,.782)
            base('ivory',x,y,.776,2.377,1.331,.074)
            base('optiglass',x,y,.848,2.351,1.364,.857)
            for s in (-1,1):
                for k in (-1,1):base('bronze',x+k*1.181,y+s*.681,.781,.024,.024,.924)
                base('alu',x,y+s*.681,1.69,2.369,.024,.03)
            put('庭石',x,y,.874,x*y*.01,.8+.152*sin(x*y))
            solid(x,y,0,2.35,1.364,1.723)

