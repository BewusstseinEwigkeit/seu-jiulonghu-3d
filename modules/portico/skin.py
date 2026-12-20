"""Independent bays, dry-hung cladding, spandrels, glazing and freestanding brise-soleil."""
from .kit import *
def columns(side,n):
    x=side*(6.65+8.25*n)
    # Exposed paired blades with a thin centre fin, stone joints aligned to the floor grid.
    group("01 柱廊与檐口/成对翼柱")
    for k in [-1,1]:
        a=x+.965*k
        z0=0 if n==0 else -5.45
        box("翼柱芯","cement",a,1.995,(19.85+z0)/2,1.451,3.94,19.85-z0,.012)
        for layer in range(-5 if n else 0,20):
            zz=.9925*(layer+.5)
            box("花岗岩挂板","ash",a,1.99,zz,1.498,3.98,.9815,.005,seg=1)
        box("角柱脚","base",a,1.967,z0+.148,1.527,4.06,.296,.006)
        if n:box("临地勒脚","base",a,1.967,z0-.147,1.527,4.06,.297,.006)
    box("中缝龙骨","wall",x,2.26,9.93,.139,3.83,19.86,.006)
    box("上端分隔肋","ash",x,.46,18.73,.153,3.65,2.24,.006)
    box("滴水金属线","alu",x,-1.365,18.73,.16,.026,2.243,.002)
def glass_bay(x,w,low,high,y,floors):
    group("02 幕墙与阅览区/中空蓝灰玻璃")
    span=(high-low)/floors
    part=w/(10 if w>10 else 8)
    for i in range(floors):
        z=low+span*i
        box("阅览玻璃","upper",x,y,z+span/2,w,.041,span-.038,.002,rot=(0,0,rnd.uniform(-.0018,.0018)))
        for zz,hh in [(z+.08,.105),(z+.66,.056),(z+span-.64,.065)]:
            box("横向压条","anod",x,y-.04,zz,w,.109,hh,.003,seg=1)
        box("层间楼板","cement",x,y+5.1,z,w+.014,10,.385,.012)
        box("楼层幕墙槛","ash",x,y-.536,z+.038,w,1.17,.858,.011)
        for a in centers(x-w/2,x+w/2,round(w/1.1)):
            slab=w/round(w/1.1)
            box("层间挂板","ash",a,y-1.149,z+.038,slab-.009,.074,.844,.008)
        box("压顶泛水","alu",x,y-1.044,z+.493,w,.342,.048,.003)
        box("下挂铝边","anod",x,y-1.038,z-.403,w,.188,.055,.003)
        for a in centers(x-w/2,x+w/2,3):
            if rnd.random()<.6:
                h=rnd.uniform(.56,3.36)
                box("卷帘 • 亚麻","screen",a,y+.498,z+span-.43-h/2,w/3-.079,.023,h)
                box("帘坠","alu",a,y+.491,z+span-.43-h,w/3-.075,.026,.031)
            if rnd.random()<.55:box("阅览区条灯","tube",a,y+2.8,z+span-.47,1.17,.077,.044)
        for k in [0,1,2]:
            box("护栏横管","inox",x,y-.56,z+.865+k*.301,w,.041,.032)
        for a in centers(x-w/2,x+w/2,5):box("护栏立柱","anod",a,y-.53,z+1.01,.044,.044,1.24)
    for j in range(round(w/part)+1):
        a=x-w/2+part*j
        box("钢龙骨","anod",a,y-.045,(high+low)/2,.067,.176,high-low,.004,seg=1)
        box("竖框左边盖","alu",a+.024,y-.138,(high+low)/2,.014,.024,high-low)
    box("室内远墙","cement",x,y+9.76,(low+high)/2,w,.32,high-low)
def outer_bay(side,n):
    x=side*(10.775+8.25*n)
    glass_bay(x,8.25,9.47 if n==0 else -5.45,19.85,2.78 if n==0 else 3.44,2 if n==0 else 5)
    group("01 柱廊与檐口/悬挑石柱")
    bottom=8.33 if n==0 else 2.84
    # The narrow middle pier between glass slots terminates above ground at a plunging soffit.
    box("悬挂箱柱芯","cement",x,2.59,(bottom+17.585)/2,1.934,3.24,17.585-bottom)
    count=10 if n==0 else 16
    for z in centers(bottom,17.585,count):
        box("主柱纵板","ash",x,2.5,z,2.02,3.24,(17.585-bottom)/count-.01,.005,seg=1)
    box("箱柱底面","paint",x,2.506,bottom,2.05,3.265,.082,.004)
    box("柱顶不锈钢包边","alu",x,2.5,17.613,2.06,3.261,.085,.006)
    emblem(x,.878,15.84,.946)
def emblem(x,y,z,k):
    group("01 柱廊与檐口/方形嵌饰")
    box("石材套方","ash",x,y-.074,z,k*1.246,.156,k*1.26,.012)
    box("内嵌阴缝","anod",x,y-.157,z,k*1.071,.031,k*1.071,.008)
    box("银色嵌框","inox",x,y-.175,z,k*1.045,.049,k*1.045,.009)
    box("镜银方片","mirror",x,y-.212,z,k*.945,.034,k*.95,.009,rot=(-.022,0,0))
def skin(n):
    for side in (-1,1):
        for i in range(n+1):columns(side,i)
        for i in range(n):outer_bay(side,i)
    glass_bay(0,13.3,9.47,19.85,2.39,2)
    group("01 柱廊与檐口/中轴顶屏")
    box("中心实体","cement",0,2.117,13.62,5.22,2.51,8.04,.012)
    wall("中屏干挂","ash",-2.64,2.64,.731,9.57,17.61,3,8,.131,.009)
    for sign in [-1,1]:
        for z in centers(9.57,17.61,8):
            box("中屏侧挂","ash",sign*2.601,2.51,z,.081,3.314,.994,.004)
    box("窗顶垂板","wall",0,3.41,18.98,13.3,.725,1.74)
    emblem(0,.736,15.8,1.217)
    group("01 柱廊与檐口/宽挑檐和顶层格孔")
    span=2*(6.65+n*8.25+1.84)
    box("挑檐现浇芯","cement",0,4.68,20.08,span,13.3,.41,.018)
    box("顶层灰板","base",0,6,20.37,span,15.57,.19,.023)
    for x in centers(-span/2,span/2,round(span/1.38)):
        dx=span/round(span/1.38)-.009
        box("挑檐底板","wall",x,1.046,19.82,dx,6.33,.084,.003,seg=1)
        box("檐口面板","ash",x,-2.086,20.039,dx,.224,.536,.005,seg=1)
    box("檐下滴水槽","anod",0,-2.074,19.77,span,.045,.021)
    box("顶缘压缝","alu",0,-2.149,20.328,span,.19,.111,.014)
    for x in centers(-span/2,span/2,round(span/1.33)):
        box("顶栏格墩","ash",x,-1.873,20.913,.331,.518,1.125,.011)
    box("顶部石梁","ash",0,-1.858,21.499,span,.582,.328,.011)
    box("屋面金属压盖","alu",0,-1.858,21.699,span,.63,.077,.009)
    box("屋顶阴影","void",0,10.1,14.595,span,.391,10.25)
def canopy():
    group("03 三跨雨棚/外包铝板与承挑梁")
    # Front tie beam joins all three bays. Two full-depth skylights remain open.
    box("前缘芯材","anod",0,-5.844,8.965,25.976,.392,1.18,.006)
    wall("封边铝板","paint",-13,13,-6.14,8.349,9.598,21,1,.146,.01,.004)
    for x in centers(-13,13,21):
        for u in [-.536,.536]:
            for v in [8.416,9.527]:
                rod("雨棚不锈钢紧固件","inox",(x+u,-6.152,v),(x+u,-6.139,v),.012,8)
    box("前缘暗线","anod",0,-6.088,8.326,25.986,.112,.045,.004)
    box("顶泛水","alu",0,-5.986,9.612,26.04,.385,.056,.009)
    for x,w,n in [(-10.703,4.597,3),(0,9.852,8),(10.703,4.597,3)]:
        length=9.79;cy=-1.233
        box("悬挑钢梁","cement",x,cy,8.994,w-.102,length-.1,1.119,.004)
        box("顶面排水盘","alu",x,cy,9.575,w,length,.071,.005)
        for k in [-1,1]:
            for y in centers(-5.952,3.665,7):
                box("天井内立面","paint",x+k*(w/2-.036),y,8.98,.072,1.365,1.178,.004)
            box("泛水翻边","alu",x+k*(w/2-.016),cy,9.622,.064,length,.094,.005)
        group("03 三跨雨棚/吊顶与条形深槽")
        box("吊顶内背板","anod",x,cy,8.406,w,length,.08)
        seams=[-.459,-.38,-.30,-.048,.048,.30,.38,.459] if x==0 else [-.407,-.12,.016,.422]
        positions=[x-w/2]+[x+w*a for a in seams]+[x+w/2]
        for j,(a,c) in enumerate(zip(positions,positions[1:])):
            for y in centers(-6.068,3.45,7):
                width=c-a-.104
                if j==0 or j==len(positions)-2:width+=.04
                box("吊顶扣板","paint",(a+c)/2,y,8.334,width,1.352,.095,.003,seg=1)
        for j,a in enumerate(positions[1:-1]):
            box("深槽金属底","alu",a,-1.245,8.367,.066,9.434,.05)
            for y in [-4.95,-2.263,.451,2.35]:
                box("嵌入灯管","guide",a,y,8.342,.038,.96,.023,.002)
        group("03 三跨雨棚/外包铝板与承挑梁")
    box("后承重横梁","wall",0,2.546,8.961,26,2.289,1.246,.015)
