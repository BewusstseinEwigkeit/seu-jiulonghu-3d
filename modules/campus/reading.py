"""Public reading areas. Sources: SEU Library floor drawings and June 2026 welcome guide.
The array describes filled cubbies, not a picture of the library.
"""
from .model import *

# 12 by 18 backlit oak cubbies. 1 and 2 are dark and red bindings.
DE=(
 '............',
 '............',
 '.......1....',
 '.11.1111111.',
 '.......1....',
 '111.1111111.',
 '.1..1.1.1.1.',
 '.1..1.1.1.1.',
 '.1..1111111.',
 '.1..........',
 '.1..1111111.',
 '.1..........',
 '.1.1.2.2.1.1',
 '.1.1.1.2.1.2',
 '.1.1.1...1..',
 '.1...11111..',
 '............',
 '............')
PITCH=1.018
PITCHZ=.489
def warm_shelves():
    rn=random.Random(1902)
    for j in range(5):
        proto("德字格"+str(j))
        base('maple',0,.152,.007,PITCH-.024,.034,.482)
        base('maple',0,-.049,.004,PITCH-.018,.405,.034)
        base('brasslip',0,-.252,.01,PITCH-.017,.008,.011)
        base('maple',0,.104,.054,PITCH-.043,.039,.382)
        base('cabinetlight',0,.073,.074,PITCH-.044,.031,.328)
        base('filament',0,-.201,.432,PITCH-.08,.051,.021)
        base('brasslip',0,-.249,.419,PITCH-.03,.027,.038)
        if j==0:continue
        x=-.472
        while x<.441:
            w=min(.472-x,rn.uniform(.033,.063))
            h=rn.uniform(.278,.368);depth=rn.uniform(.206,.261)
            back=.052+rn.uniform(-.015,.017)
            key=rn.choice(['oxblood','cinnabar','crimson','cinnabar']) if j==4 else rn.choice(['bistre','greybook','book7','bistre','mahogany','book9'])
            base(key,x+w/2,back-depth/2,.039,w-.002,depth,h)
            base('paper',x+w/2,back-depth/2+.004,.035+h,w-.011,depth-.018,.005)
            zz=.059
            base('brasslip',x+w/2,back-depth-.001,zz+h*.72,w-.006,.003,.006)
            label(str(rn.randint(0,27)),x+w/2,back-depth-.003,zz+.457*h,w*.893,h*.883,0,3)
            x+=w
    proto('共享屏')
    base('graphite',0,0,.069,1.681,.62,.064,r=.025)
    for s in [-1,1]:
        for t in [-1,1]:
            rod('rubber',(s*.664-.025,.24*t,.062),(s*.664+.025,.24*t,.062),.052,10)
        base('anod',s*.596,.0,.113,.056,.097,1.694)
        base('inox',s*.591,-.041,.117,.031,.023,.473)
    base('jet',0,-.026,.656,2.393,.142,1.382,r=.022)
    base('indigo',0,-.106,.711,2.29,.019,1.276)
    # Screen content drawn from a small plan of the library. Map panels on both sides.
    base('display',0,-.117,1.822,2.291,.012,.159)
    label('李文正图书馆   /   LI WENZHENG LIBRARY',0,-.126,1.897,1.593,.083,0,2)
    for j in range(2):
        x=(j-.5)*1.101
        base('teal',x,-.119,.781,.992,.011,.914)
        for s in (-1,1):
            base('display',x,-.129,1.194+s*.319,.686,.009,.134)
            base('display',x+s*.349,-.129,1.035,.195,.009,.334)
            base('cyan',x+s*.332,-.137,1.068,.137,.011,.269)
        base('display',x,-.133,1.068,.148,.012,.417)
        base('light',x+(.057 if j else -.318),-.146,1.171,.071,.008,.086)
        label('2F' if j else '1F',x-.393,-.142,1.597,.134,.092)
    base('signal',.994,-.117,.687,.029,.014,.009)

def bookwall():
    warm_shelves()
    group('22 馆舍/北厅 · 德字书墙')
    top=.046+18*PITCHZ
    y=67.453
    block('maple',0,y+.202,.0,12.309,.16,top+.128)
    solid(0,y,.009,12.379,.729,top)
    base('wood',0,y-.085,.001,12.387,.578,.055)
    for j in range(13):
        x=(j-6)*PITCH
        base('maple',x,y-.018,.018,.035,.501,top)
        base('brasslip',x,y-.271,.057,.012,.008,top-.066)
    base('maple',0,y-.032,top,12.379,.53,.098)
    for i,row in enumerate(reversed(DE)):
        for j,c in enumerate(row):
            n=0 if c=='.' else 4 if c=='2' else 1+(i+2*j)%3
            put('德字格'+str(n),(j-5.5)*PITCH,y,.052+i*PITCHZ)
    # Rear wall with floor directory and accessible passages to the north stair.
    base('travertine',0,y+.304,.002,12.268,.075,8.869)
    base('teal',0,y+.363,1.974,3.253,.039,.47)
    label('二层    2F     综合服务台',0,y+.393,2.212,2.539,.251,pi,0)
    for s in [-1,1]:
        x=5.013*s
        put('共享屏',x,65.736,.014,-s*.344,.913)
        solid(x,65.736,.014,2.19,.668,1.983,-s*.344)
        put('大厅盆树',s*6.836,66.314,.021,.766+s,1.073)
        solid(s*6.836,66.314,0,.536,.542,1.88)
        # The 3F galleries overlook a double-height reading hall.
        base('plaster',s*6.463,57.371,4.238,.271,20.079,.671)
        base('alu',s*6.467,57.371,4.193,.299,20.079,.042)
        base('tube',s*6.348,57.371,4.179,.053,20.051,.021)
        # full-width passages behind the wall on the upper and lower levels
        for a in (0,pi):
            base('teal',s*9.24,67.307,3.391,3.679,.126,.421)
            label('北门    1F      NORTH',s*9.24,67.307-.072*cos(a),3.608,2.78,.202,a,0)
    base('porcelain',0,58.363,.002,12.842,17.938,.012)
    group('20 室内照明/德字书墙 · 漫射吊顶')
    base('satin',0,58.728,8.89,12.967,17.837,.273)
    for i,y0 in enumerate(span(49.803,67.646,10)):
        base('diffuser',0,y0,8.854,12.89,1.755,.043)
        base('iron',0,y0-.881,8.811,12.871,.054,.082)
        for x in span(-6.38,6.38,8):
            column('graphite',x,y0-.838,8.768,.082,.091,12)
            column('tube',x,y0-.838,8.763,.061,.018,12)
    group('22 馆舍/北厅 · 两翼开架与闲读')
    for s in [-1,1]:
        for y0 in [51.514,54.463,57.412,60.361,63.31]:
            # suspended white pendants in the open dark grid to either side
            base('graphite',9.465*s,y0,4.283,5.94,2.935,.039)
            for x in [7.125,9.372,11.619]:
                base('satin',x*s,y0,4.202,.079,2.949,.087)
                base('cooltube',x*s,y0,4.181,.056,2.944,.021)
            base('satin',9.465*s,y0-1.433,4.221,5.938,.051,.068)
            for jj in [-1,1]:
                yy=y0+jj*.622
                put('弧壳椅'+str((int(y0)+jj+s*2)%3),s*9.833,yy,.017,-s*pi/2+jj*.097)
                solid(s*9.833,yy,0,1.032,1.129,1.087)
    # Suspended white panels return the glow beneath the light ceiling.
    for s in (-1,1):base('plaster',6.372*s,58.718,8.776,.135,17.726,.474)

def shells():
    for j,key in enumerate(['deepblue','crimson','bottlecloth']):
        proto('弧壳椅'+str(j))
        # double curved moulded shell over a tubular stainless base
        for s in [-1,1]:
            rod('inox',(.383*s,-.344,.022),(.337*s,.201,.461),.019,10)
            rod('inox',(.377*s,.358,.024),(.339*s,-.231,.434),.019,10)
            rod('inox',(.383*s,-.344,.026),(.377*s,.358,.026),.021,10)
        for side,mat in [(0,'ivory'),(1,key)]:
            v=[];f=[]
            for iv in range(13):
                t=(iv-6)/6
                for iu in range(17):
                    u=(iu-8)/8
                    ang=(t+.79)*1.221
                    y=sin(ang)*.541-.146-.436*(1.-(t+1)*.5)**2
                    z=.389+.054*t+.177*u*u+.539*max(0.,t+.218)**1.877*.49+.078*(t+1)
                    v.append((u*(.464-.041*t*t),y-side*.019,z+side*.023))
                    if iv and iu:
                        p=len(v)-1
                        f.append([p-18,p-17,p,p-1] if side else [p-1,p,p-17,p-18])
            faces(mat,v,f)
        base(key,0,-.077,.412,.773,.751,.119,r=.056)


def study_areas():
    # Numbering and access correspond to the west and east bands on floors 3 and 5.
    from .rooms import desk
    for j in [2,4]:
        z=Z[j]
        low,high,n=(29.974,68.556,9) if j==4 else (50.131,68.556,5)
        d=(high-low)/n
        wall=7.638 if j==4 else 8.187
        room=(12.349+wall)*.5
        group(str(21+j)+' 馆舍/IC 研修间与长廊')
        for s in [-1,1]:
            x=s*wall
            for k in range(n+1):
                y=low+k*d
                block('plaster',room*s,y,z,12.474-wall,.103,3.61)
                base('satin',x,y,z,.166,.076,3.596)
            for i,y in enumerate(span(low,high,n)):
                num=(501 if j==4 else 303)+i+(n if s>0 else 0)
                a=-s*pi/2
                b=1.137
                u=y+d*.5-b*.5-.297
                base('satin',x,y,z+3.083,.151,d,.158)
                base('plaster',x,y,z+3.239,.168,d,.378)
                # Sliding door open. A belt of blue manifestation film is printed at hand height.
                for lowY,highY in [(y-d/2+.032,u-b*.5),(u+b*.5,y+d/2-.031)]:
                    yy=(highY+lowY)/2;length=highY-lowY
                    base('satin',x,yy,z+.018,.152,length,.094)
                    base('optiglass',x,yy,z+.098,.022,length,3.013)
                    base('campusblue',x,yy,z+1.05,.034,length,.132)
                    solid(x,yy,z,.082,length,3.146)
                    if length>1.8:
                        for sh in [-.48,.481]:
                            label('东南大学图书馆',x-s*.021,yy+sh,z+1.121,.58,.066,a,0)
                        base('satin',x,yy,z,.041,.029,3.124)
                for q0 in [u+b*.5,u-b*.5]:
                    base('satin',x,q0,z,.144,.064,2.704)
                base('satin',x,u,z+2.694,.156,b,.065)
                base('optiglass',x,u,z+2.754,.028,b,.344)
                base('optiglass',x+s*.113,u-b+.021,z+.058,.021,b-.043,2.603)
                column('inox',x-s*.043,u-b*.5-.143,z+.851,.019,.744)
                base('jet',x-s*.09,u-b*.5-.03,z+1.357,.13,.119,.239)
                base('signal',x-s*.159,u-b*.5-.03,z+1.54,.021,.079,.017)
                base('ivory',x-s*.102,u-b*.5-.375,z+2.229,.053,.647,.316)
                label('IC '+str(num),x-s*.136,u-b*.5-.375,z+2.413,.477,.116,a,2)
                base('campusblue',x-s*.136,u-b*.5-.375,z+2.263,.011,.597,.046)
                base('lightblue',s*room,y,z+.002,12.396-wall,d-.074,.012)
                base('plaster',s*room,y,z+3.563,12.413-wall,d-.014,.184)
                for y1 in [y-.785,y+.735]:base('cooltube',s*room,y1,z+3.535,2.48,.087,.036)
                base('satin',s*room,y-d*.5+.073,z+.949,2.13,.05,1.064)
                base('ivory',s*room,y-d*.5+.105,z+.98,2.041,.021,1.013)
                desk(s*room,y-.13,z+.019,3 if (j==2 and i%2==0) else 0)
            # Dark open ceiling with suspended longitudinal and transverse LEDs.
            x0=6.101 if j==4 else 7.275
            a0=2.994 if j==4 else 1.652
            base('iron',x0*s,(low+high)/2,z+3.676,a0,high-low,.082)
            base('porcelain',x0*s,(low+high)/2,z+.001,a0,high-low,.012)
            for k in [-1,1]:
                base('satin',s*x0+k*.373*a0,(low+high)*.5,z+3.231,.109,high-low,.094)
                base('cooltube',s*x0+k*.373*a0,(low+high)*.5,z+3.207,.073,high-low,.024)
            for y in span(low,high,n*2):
                base('iron',s*x0,y,z+3.559,a0,.186,.123)
                base('satin',s*x0,y,z+3.271,a0,.095,.096)
                base('cooltube',s*x0,y,z+3.255,a0,.059,.025)
                for u0 in [-.428,.428]:column('satin',s*x0+u0,y,z+3.308,.014,.411,6)
    z=Z[4]
    group('25 馆舍/A500 自修室')
    for s in [-1,1]:
        block('plaster',s*4.542,49.217,z,.093,38.568,.535)
        base('ivory',s*4.542,49.217,z+.519,.183,38.581,.046)
        base('optiglass',s*4.542,49.217,z+.561,.027,38.569,2.64)
        solid(s*4.542,49.217,z,.093,38.568,3.206)
        for y in span(29.933,68.501,22):
            base('satin',s*4.542,y,z+.551,.067,.052,2.666)
            base('alu',s*4.542,y,z+3.168,.082,1.762,.076)
        for i,y in enumerate(span(31.039,67.512,11)):
            desk(2.751*s,y,z,[0,1,4][i%3],0)
        for y in [30.68,39.247,47.814,56.38,64.96]:
            put('大厅盆树',s*4.931,y,z+.014,1.787*y,.931)
            solid(s*4.931,y,z,.47,.472,1.214)
    for y in [29.917,68.529]:
        base('maple',0,y,z+2.853,9.173,.18,.567)
        base('teal',0,y,z+2.883,3.486,.22,.481)
        for a in [0,pi]:label('A500    自修室',0,y-.123*cos(a),z+3.126,2.48,.276,a)
        for s in [-1,1]:
            block('maple',s*1.805,y,z,.151,.229,2.897)
            block('optiglass',s*3.16,y,z,2.69,.052,2.855)
            base('campusblue',s*3.16,y,z+1.07,2.691,.065,.121)
    group('23 馆舍/报刊阅览区')
    for s in [-1,1]:
        for y in [73.02,77.768,82.341,87.127]:
            put('新书展架',s*1.906,y,Z[2]+.006,pi/2)
            solid(s*1.906,y,Z[2],1.005,2.296,1.429)
    base('teal',0,71.395,Z[2]+3.369,4.671,.176,.478)
    label('报刊阅览区',0,71.292,Z[2]+3.612,2.435,.301)

def first():
    z=G
    group('21 馆舍/A100 新书展示室')
    for y in (35.866,69.018):
        for s in [-1,1]:
            base('maple',s*5.822,y,z+2.955,11.665,.182,.476)
            base('teal',s*1.423,y,z+2.978,2.846,.216,.424)
            block('maple',s*2.878,y,z,.15,.195,3.398)
        for a in (0.,pi):label('A100    新书展示室',0,y-.117*cos(a),z+3.193,3.451,.27,a,0)
    for s in (-1,1):
        for y in [36.93,40.98,54.822,58.759,62.402,66.061]:
            put('新书展架',3.475*s,y,z+.009,pi*.5)
            solid(3.475*s,y,z,1.023,2.323,1.492)
        for y in [40.136,56.697,62.636]:
            put('阅览沙发',s*5.423,y,z+.008,s*pi*.5)
            solid(s*5.423,y,z,.941,2.116,.854)
    for x,y,text in [(-65.1,48.282,'B102    学术活动中心'),(65.1,48.28,'A102    提存书库')]:
        a=-pi/2 if x>0 else pi/2
        base('teal',x,y,z+3.477,4.221,.104,.596,a)
        label(text,x+.062*sin(a),y,z+3.762,3.64,.314,a,0)
    group('24 馆舍/B402 外文图书阅览室')
    base('teal',-64.631,48.28,13.348,5.46,.183,.584,pi/2)
    label('B402    外文图书阅览室',-64.524,48.28,13.64,4.817,.324,pi/2)
    from .rooms import stacks
    for x in [-89.615,-82.486,-74.633,-67.439]:
        for y in [39.445,41.512,55.033,57.142]:
            stacks(x,y,9.9,1)

