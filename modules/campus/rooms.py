"""Interpretive room layouts. Publicly listed functions and identifiers follow SEU's floor guide."""
from .model import *
from . import furnish
from .envelope import C, L, curtain
rooms=[
    ['B101    中文图书阅览室（4）','A101    中文图书阅览室（3）','B107    自修室','资源发展部'],
    ['B201    数字学术中心（2）','A201    数字学术中心（1）','B206    中文图书阅览室（2）','A208    中文图书阅览室（1）'],
    ['B301    大套书阅览室','A301    艺术图书阅览室','B306    密集书库（1）','A308    密集书库（2）'],
    ['A401    工业技术图书','A401    工业技术图书','B 区    藏书','A 区    藏书'],
    ['B502    特藏阅览室','A504    饭牛草堂','馆藏室','馆藏室']]
def ceiling(j):
    z=Z[j+1]-.457
    group("20 室内照明/"+str(j+1)+"F 灯槽与吊顶")
    def lum(x,y,w=2.329,a=0):
        base("alu",x,y,z,w,.214,.066,a)
        base("tube",x,y,z-.012,w-.09,.164,.018,a)
    for s in [-1,1]:
        for y in (7.4,14.88,20.875,T-7.4,T-14.88,T-20.875):
            for x in span(16.81,60,9):
                if j==1 and s<0 and y<23 and x<44.63:continue
                lum(x*s,y)
            base('linen',s*38.546,y+1.177,z+.019,45.119,.071,.056)
        for y in span(25.54,71.121,8):
            for x in [48.764,54.176,59.74]:lum(s*x,y)
        if j<=3:
            for x in span(64.,94.,6):
                for y in [35.59,42.2,48.21,54.12,60.37]:
                    if s>0 and j in [2,3]:continue
                    if s<0 and (j==2 and x>65 or j==1 and y<47):continue
                    lum(s*x,y)
        for y in span(24.48,72.12,12):
            if not (j==1 and 50<y<65.311):lum(s*9.477,y,1.851,pi*.5)
        for y in (6.2,9.41,12.288,22.94,74.114,80.14,87.52,91.2):
            if j==1 and y<13.2:continue
            for x in [4.824,9.43]:
                if 13.1<y<21.61 and x>6.878:continue
                lum(s*x,y,1.545)
    if j==0:
        for y in span(4.76,69.36,19):
            for x in (-1.836,1.836):lum(x,y,1.785)
def separator(x,y,z,a,length,h,caption,wide=3.261):
    # glazed partitions with a permanently open sliding pair
    b=wide/2
    for d in [-1,1]:
        p=offset(x,y,a,b*d,0)
        t=offset(x,y,a,length*.5*d,0)
        line("anod",p,t,z,.14,.132)
        line("plate",p,t,z+.124,.032,2.713)
        line("screen",p,t,z+1.046,.036,.116)
        line("oak",p,t,z+2.784,.131,.157)
        line("linen",p,t,z+2.921,.148,h-2.925)
        count=max(1,round(dist(p,t)/1.923))
        for u in range(count+1):
            x0=p[0]+(t[0]-p[0])*u/count
            y0=p[1]+(t[1]-p[1])*u/count
            base("anod",x0,y0,z,.055,.103,2.861,a)
        fence(p,t,z,.151,h)
        base("oak",*p,z,.14,.197,2.857,a)
        x0,y0=offset(x,y,a,d*(b+.576),.122)
        base('door',x0,y0,z+.055,1.056,.034,2.663,a)
        xx,yy=offset(x,y,a,d*(b+.123),.186)
        column("inox",xx,yy,z+.767,.018,.872)
    base("oak",x,y,z+2.814,wide,.184,h-2.829,a)
    base("teal",x,y,z+2.839,wide-.094,.257,.538,a)
    for d in [0,pi]:
        label(caption,*offset(x,y,a+d,0,-.137),z+3.116,wide-.469,.289,a+d,0)
def desk(x,y,z,kind=None,a=0):
    if kind is None:kind=rng.choice([0,0,1,1,4])
    put("书桌"+str(kind),x,y,z,a)
    solid(x,y,z,2.206,2.119,1.336,a)
def stacks(x,y,z,n=2,a=0):
    for k in range(n):
        u,v=offset(x,y,a,(k-(n-1)*.5)*2.695)
        put("密架"+str(rng.randrange(4)),u,v,z,a)
    solid(x,y,z,n*2.702,.624,2.14,a)
def windowside(j,s,front):
    z=Z[j];h=Z[j+1]-z
    def yy(y):return y if front else T-y
    n=0 if s<0 else 1
    desc=rooms[j][n+int(not front)*2]
    group("2"+str(j+1)+" 馆舍/"+desc)
    if j==4 and s>0 and front:
        from .brushroom import run
        run();return
    if j==4 and s<0 and front:
        separator(-17.37,18.372,z,-pi*.5,10.412,h,desc,3.413)
        from .rare import special
        special();return
    if j==1 and front and s>0:
        from .studio_room import study
        study()
        group('22 馆舍/'+desc)
        # The glass frontage continues past the red display room's open entry.
        separator(17.37,17.181,z,pi*.5,12.943,h,desc,3.72)
    elif j==1 and front and s<0:
        separator(-17.37,11.69,z,-pi*.5,15.84,h,desc,3.34)
    else:
        separator(s*17.37,yy(13.688),z,s*pi*.5,19.923,h,desc,3.72)
    if j==1 and not front and s>0:
        from .studio_room import open_stacks
        open_stacks();return
    if j==4 and not front and s<0:
        for i,u in enumerate([23.52,32.344,41.168,49.992]):
            separator(s*u,yy(13.717),z,0,8.791,h,'研讨区')
            block('linen',s*(u+4.31),yy(8.674),z,.154,9.925,h)
            put('洽谈桌',s*u,yy(8.965),z,0,1.25)
            solid(s*u,yy(8.965),z,2.79,2.79,1.13)
            base('graphite',s*(u+4.16),yy(8.957),z+1.068,.104,2.15,1.222)
            base('display',s*(u+4.085),yy(8.957),z+1.168,.06,1.937,1.027)
        for x in [22,27.5,33.1,38.65,44.2,49.75,55.3]:desk(s*x,yy(19.076),z,2)
        return
    tables=j in (0,1,2,4) and front or j==4
    if j==1 and front:
        for x in [20.357,24.346,28.369,32.357,36.346,40.369,44.357,48.346,52.369]:
            for y in [7.43,16.634]:
                if s>0 and x<27 and y<11:continue
                desk(s*x,yy(y),z,3 if y<19 else 1)
        for x in [22.121,30.537,38.953,47.369]:
            if s>0 and x<27:continue
            stacks(s*x,yy(11.037),z)
        return
    for x in [20.68,24.119,27.563,31.065,34.563,38.063,41.552,45.048,48.551,52.05]:
        desk(s*x,yy(6.827),z,2 if j==4 else rng.choice([0,1,4]))
    if tables:
        for x in [20.63,28.962,37.27,45.62,54.345]:
            for v in [10.646,17.465,21.011]:
                if j==0 and v>15:
                    put("洽谈桌",x*s,yy(v),z,0,.986)
                    solid(x*s,yy(v),z,2.429,2.429,1.118)
                elif v>20 or j==2 and v>16:
                    stacks(s*x,yy(v),z,2)
                else:desk(s*x,yy(v),z)
        for x in [24.91,33.27,41.379,49.858]:
            desk(s*x,yy(17.437),z,2)
    else:
        for x in [20.69,29.12,37.55,45.98,54.41]:
            for v in [10.37,12.766,17.354,19.718,22.136]:stacks(s*x,yy(v),z,2)
        for x in [20.226,37.469,54.483]:
            put("苏铁",s*x,yy(8.708),z,0,.637)
    for y in [13.05,20.56]:put("盆栽",s*59.85,yy(y),z,0,.838)
def eastwest(j,s):
    z=Z[j];h=Z[j+1]-z
    side='A 区' if s>0 else 'B 区'
    group('2'+str(j+1)+' 馆舍/'+side+'侧廊')
    for y in [28.158,32.522,36.716,40.907,55.653,59.844,64.038,68.402]:
        desk(54.235*s,y,z,2 if j==0 else None,pi/2)
    for y in [25.923,29.587,33.984,38.321,42.681,T-42.681,T-38.321,T-33.984,T-29.587,T-25.923]:
        if j<2:
            put("阅览沙发",s*46.873,y,z,pi*.5*s,.935)
            solid(s*46.873,y,z,1.039,2,.903)
        else:stacks(s*46.973,y,z,1,pi/2)
    for y in [27.23,35.68,44.14,T-44.14,T-35.68,T-27.23]:
        put('盆栽',s*60.741,y,z,rng.random()*pi*2,.766)
    if j>3:return
    if j==1 and s<0:
        from .museum import exhibition
        exhibition();return
    if j==1 and s>0:
        from . import council
        council.run();return
    if j==2 and s<0:
        from . import learning
        learning.run()
    elif s>0 and j in [2,3]:
        if j==2:
            from . import auditorium
            auditorium.run()
        return
    else:
        for y in (36.58,43.06,53.5,59.98):
            for x in [65.485,72.438,82.29,89.716]:
                if j==0 or j==3 or j==1 and s>0:desk(s*x,y,z,1 if j<3 else 4)
                else:stacks(s*x,y,z,2)
def lobby():
    group("22 馆舍/二层服务大厅")
    for s in [-1,1]:
        for i in range(4):
            x=s*(.826+i*1.264)
            put("门禁",x,7.18,.0)
            solid(x,7.18,0,.263,1.172,1.16)
        for x in [6.226,10.89]:put("苏铁",x*s,5.224,0,pi,.86)
        for x in [7.464,8.677,9.89]:
            put("借还机",s*x,7.613,.0,pi)
            solid(x*s,7.613,0,.708,.716,1.669)
        for p in [-1,1]:
            x=s*(11.733 if p<0 else 7.287)
            block("ash",x,9.812,0,.736,.766,8.325)
            base('base',x,9.812,0,.79,.841,.299)
        for x in [14.971,16.076]:put('寄存柜',s*x,5.912,.0,pi/2*s)
        for y in (31.774,):
            x=s*4.858
            block("oak",x,y,0,2.446,3.977,.94)
            base("ivory",x,y,.916,2.646,4.111,.086,r=.023)
            base("anod",x,y,1.003,.059,.288,.399)
            base("graphite",x,y,1.217,.087,.613,.331)
            base("display",x-s*.055,y,1.239,.011,.558,.284)
            for v in span(-1.92,1.92,20):
                base("beech",x-s*1.247,y+v,.136,.076,.094,.774)
            for u in [-1,1]:base('bronze',x-s*1.23,y+u*1.952,.021,.108,.096,.906)
        for y in [28.24,35.21,40.76]:
            put("阅览沙发",s*10.031,y,0,-pi/2*s,.96)
            solid(s*10.031,y,0,1.,2.,1.)
            base('oak',s*8.706,y,.037,.621,1.462,.327,r=.017)
            base('ivory',s*8.706,y,.348,.733,1.536,.056,r=.021)
            solid(s*8.706,y,0,.68,1.473,.47)
        for y in [26.7,44.871]:put("盆栽",s*5.381,y,0,rng.random()*2*pi,.878)
        for y in [24.79,39.44,71.726]:
            put("借还机",s*4.463,y,0,-s*pi*.5)
            solid(4.463*s,y,0,.686,.741,1.68)
    # Exhibition vitrines in the central hall leave an open north-south route.
    for s in [-1,1]:
        for x in [3.786]:
            for y in [42.431]:
                block('walnut',s*x,y,0,1.45,3.998,.777)
                base('plate',s*x,y,.762,1.471,3.998,.72)
                for u in span(-1.813,1.813,6):
                    part('paper',s*x,y+u,.871,.441,.331,.036,-.076)
                    part('oak',s*x,y+u,.855,.492,.368,.033)
                for u in [-1.99,1.99]:
                    base('bronze',s*x,y+u,.762,1.475,.044,.761)
    group("21 馆舍/北门与新书区")
    for s in [-1,1]:
        for x in [.884,2.27,3.608,4.949]:
            put("门禁",s*x,89.2,G,pi)
            solid(s*x,89.2,G,.196,1.161,1.17)
        for x in span(6.9,16.,5):put("寄存柜",s*x,91.52,G)
        solid(11.45*s,91.52,G,9.14,.684,2)
        for y in (32.31,40.787,56.461,64.091):
            desk(8.715*s,y,G,2,pi/2)
        for y in (8.124,24.07,33.381,63.776,86.852):put("苏铁",s*4.348,y,G,pi,.917)
        for y in [6.58,10.84,18.781,23.262]:
            stacks(s*3.548,y,G,1)
        for y in [74.87,81.304]:put("阅览沙发",s*11.677,y,G,-pi*.5*s)
    base('teal',0,86.55,G+3.44,12.7,.152,.73)
    label("一层    北门    NORTH ENTRANCE",0,86.46,G+3.809,9.037,.384,0,1)
    label("综合服务台    上二层   2F",0,86.644,G+3.809,8.132,.391,pi,0)
    for j,z in enumerate(Z[2:5],2):
        group('2'+str(j+1)+' 馆舍/中庭回廊')
        for s in [-1,1]:
            for y in [30.267,38.532,57.516,62.874]:
                if j==4 or (j==2 and y>50):continue
                put("阅览沙发",s*11.23,y,z,-pi*.5*s)
                solid(s*11.23,y,z,.971,2.04,.87)
            for y in [26.83,44.72,51.842,69.63]:
                if j==4 and 29<y<68 or j==2 and 50<y<68:continue
                put('盆栽',s*10.871,y,z,rng.random()*6.28,.744)
            for y in [74.286,80.736,88.576]:
                desk(s*5.093,y,z,1 if j!=4 else 4)
                desk(s*11.241,y,z,2)
            if j==4:
                for k in (0,1):
                    desk(s*3.634,15.621+6.184*k,z,1)
def run():
    furnish.run()
    for j in range(5):
        rng.seed(9902+j)
        ceiling(j)
        for s in [-1,1]:
            windowside(j,s,True);windowside(j,s,False)
            eastwest(j,s)
    lobby()
    from . import hall
    hall.run()
    from . import museum
    museum.planter();museum.passage();museum.foyer()
    from . import reading
    reading.shells();reading.bookwall();reading.study_areas();reading.first()
    view('数字学术中心',(26.977,9.277,1.642),(34.18,5.12,1.53),64,0)
    view('书库',(-26.48,81.846,6.517),(-35.41,85.217,6.465),65,0)
    view('学习中心',(-84.34,48.397,6.54),(-74.072,42.71,6.598),64,0)
    view('润良报告厅',(87.718,48.326,11.543),(68.879,48.28,6.756),52,0)
    view('五层连廊',(5.97,42.524,16.523),(6.278,64.17,16.518),62,0)

