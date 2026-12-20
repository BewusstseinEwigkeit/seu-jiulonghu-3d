"""Connected structural floors, double-height entrance, public stairs and accessible links."""
from .model import *
from .envelope import C,L,H,F,court_outline,curtain
def rail(p,t,z,h=1.098,metal=False):
    w=dist(p,t)
    if w<.02:return
    n=ceil(w/1.495)
    line("anod",p,t,z,.118,.127)
    if not metal:line("plate",p,t,z+.122,.024,h-.159)
    else:
        for u in (.32,.61,.84):line('inox',p,t,z+u,.034,.038)
    for x,y in pts(lambda s:(p[0]+(t[0]-p[0])*s,p[1]+(t[1]-p[1])*s),0,1,n):
        base('inox',x,y,z,.05,.063,h)
    line("oak" if not metal else "inox",p,t,z+h,.13,.061,.079,.013)
    fence(p,t,z,.093,h+.04)
def floorplan(j):
    plate=rect(-F,3.48,F,T-3.433)
    if j<=3:
        for s in (-1,1):
            plate=plate.union(rect(min(s*60,s*95.97),L,max(s*60,s*95.97),H))
    for s in (-1,1):
        plate=plate.difference(court_outline(s))
        for y in [3.945,T-3.945]:
            plate=plate.difference(rect(min(s*56,s*68),y-5.146,max(s*56,s*68),y+5.146))
        if j>0:
            u=rect(min(6.88*s,11.66*s),13.10,max(6.88*s,11.66*s),21.54)
            plate=plate.difference(u)
    if j==1:
        plate=plate.difference(rect(-3.615,70.41,3.615,84.586))
        plate=plate.difference(rect(-14.22,3.1,14.22,5.68))
    if j==2:plate=plate.difference(rect(-13.49,2,13.49,10.82))
    if j==3:
        from .auditorium import OVERHANG,SIDE
        plate=plate.difference(rect(65.986,C-SIDE,OVERHANG,C+SIDE))
    if j in (2,3):
        for lo,hi in [(27.32,46.426),(50.134,69.24)]:plate=plate.difference(rect(-6.451,lo,6.451,hi))
    return plate
def flooring(j):
    z=Z[j]
    group("05 楼层结构/"+str(j+1)+"F 楼板与内廊")
    plan=floorplan(j)
    from .occluders import slab
    slab(plan,z-.16)
    mat=['terrazzo','hall','oakfloor','hall','oakfloor'][j]
    paving(mat,plan,z,.069)
    paving('warm',plan,z-.069,.316)
    world.setdefault('levels',[]).append([z,[[[[q(x),q(y)] for x,y in ring.coords] for ring in [g.exterior,*g.interiors]] for g in polys(plan)]])
    if j==2:
        rail((-13.49,10.822),(13.49,10.822),z)
        for s in [-1,1]:
            rail((s*13.49,3.648),(s*13.49,10.822),z)
    if j in (2,3):
        for lo,hi in [(27.32,46.426),(50.134,69.24)]:
            for p,t in edges(rect(-6.451,lo,6.451,hi)):
                rail(p,t,z)
                line("ash",p,t,z-.391,.076,.394)
                line("tube",p,t,z-.353,.1,.027)
    for s in [-1,1]:
        for row in [11.49,19.571 if s<0 and j==1 else 21.67,T-11.49,T-21.67]:
            for x in [16.32,24.75,33.18,41.61,50.04,58.47]:
                y=23.206 if j==4 and s<0 and x<51 and 20<row<24 else row
                block("warm",x*s,y,z,.684,.712,Z[j+1]-z,0,.023)
                base('base',x*s,y,z,.714,.747,.163)
                base('paint',x*s,y,Z[j+1]-.644,.964,1.036,.243)
        for x in [s*50.06,s*58.48]:
            for y in [29.976,39.128,45.954,50.606,57.432,66.584]:
                block("warm",x,y,z,.661,.661,Z[j+1]-z,0,.017)
                base('base',x,y,z,.72,.72,.171)
        if j<=3 and not (s>0 and j in (2,3)):
            for x in [70,79,88]:
                for y in [L+7.34,H-7.34]:
                    block("warm",s*x,y,z,.618,.618,Z[j+1]-z)
    for x in (-6.77,6.77):
        for y in [25.9,34.44,42.98,T-42.98,T-34.44,T-25.9]:
            block("ash",x,y,z,.634,.687,Z[j+1]-z,0,.015)
            base("inox",x,y,z,.668,.708,.269)
def tread(x,width,y0,y1,z0,z1,n):
    dy=(y1-y0)/n;h=(z1-z0)/n;sign=1 if dy>0 else -1
    for j in range(n):
        z=z0+h*(j+1)
        y=y0+dy*(j+.5)
        base('tread',x,y,z-.079,width,abs(dy)+.029,.079,0,.006)
        base('base',x,y-dy*.5,z-h-.089,width,.06,h+.029)
        base('anod',x,y-dy*.5+sign*.052,z-.003,width*.998,.017,.006)
    length=hypot(y1-y0,z1-z0)
    part('warm',x,(y0+y1)/2,(z0+z1)/2-.194,width-.008,length+.21,.353,0,math.atan((z1-z0)/(y1-y0)))
    walk(x-width/2,x+width/2,y0,y1,z0,z1)
    for k in [-1,1]:
        b=x+k*(width*.5-.058)
        for a in (.52,.98):
            rod('inox',(b,y0,z0+a),(b,y1,z1+a),.034 if a>.8 else .019,10)
        for j in range(0,n+1,3):
            column('inox',b,y0+dy*j,z0+h*j,.026,.984,8)
        for i in range(n):
            solid(b,y0+dy*(i+.5),z0+h*i,.064,abs(dy)+.012,1.096)
def access():
    # The south entrance is above terrain. The central stair descends continuously to the north vestibule.
    group("06 垂直交通/北门大阶梯")
    tread(0,7.208,84.586,78.514,G,G/2,18)
    base("hall",0,77.49,G/2-.283,7.21,2.06,.283)
    walk(-3.604,3.604,76.46,78.514,G/2)
    tread(0,7.208,76.46,70.41,G/2,0,18)
    for s in [-1,1]:
        rail((s*3.58,76.46),(s*3.58,78.514),G/2)
        rail((s*3.698,70.4),(s*3.698,84.571),0)
    rail((-3.632,84.617),(3.632,84.617),0)
    for s in [-1,1]:
        group("06 垂直交通/"+("东" if s>0 else "西")+"侧折返梯")
        for j in range(4):
            z=Z[j];t=Z[j+1];u=(z+t)/2
            tread(s*8.047,2.31,13.1,19.20,z,u,18 if not j else 16)
            base('hall',9.27*s,20.367,u-.286,4.775,2.344,.286)
            walk(6.889*s,11.65*s,19.2,21.54,u)
            tread(s*10.468,2.31,19.2,13.1,u,t,18 if not j else 16)
            rail((s*6.927,21.483),(s*11.62,21.483),u)
            for x in (6.923,11.628):rail((s*x,19.20),(s*x,21.52),u)
            for x in (6.794,11.752):rail((s*x,13.164),(s*x,21.554),t)
            rail((s*6.816,21.636),(s*11.734,21.636),t)
            if j==3:rail((s*6.817,13.049),(s*9.286,13.049),t)
        for j,z in enumerate(Z[:-1]):
            h=Z[j+1]-z
            # Lift facade is a marked instant transfer point in the real-time version.
            x=s*14.314
            block("wall",x,19.49,z,3.837,3.564,h)
            base("anod",x,17.666,z,2.45,.185,2.91)
            for a in [-1,1]:
                base("inox",x+a*.571,17.56,z+.018,1.128,.084,2.658)
                base("bronze",x+a*1.238,17.51,z,.071,.17,2.931)
            base("black",x,17.5,z+2.857,.79,.085,.284)
            label(str(j+1)+" F",x,17.452,z+2.848,.382,.196,0,1)
            base("alu",x+s*1.471,17.521,z+1.028,.183,.076,.397)
            for k in range(2):part('tube',x+s*1.47,17.472,z+1.124+k*.173,.069,.023,.067)
            base("teal",s*14.26,17.601,z+3.198,3.51,.171,.513)
            label("电梯    ELEVATOR    "+str(j+1)+" F",s*14.26,17.509,z+3.452,2.873,.247,0,0)
            for y in [11.76,86.25]:
                if j==1 and y<15:continue
                part('teal',s*5.04,y,z+3.28,3.108,.102,.572)
                for a in (0,pi):
                    label(str(j+1)+" F     楼梯    电梯",s*5.04,y-.055*cos(a),z+3.274,2.668,.265,a,0)
                for k in (-1,1):column('alu',s*5.04+k*1.29,y,z+3.567,.016,h-3.758)
def roof():
    group("07 屋顶/屋面与采光天窗")
    main=rect(-65.39,-1.67,65.39,T+1.67)
    for s in (-1,1):
        main=main.difference(court_outline(s))
    main=main.difference(rect(-6.421,27.349,6.421,T-27.349))
    main=main.difference(rect(-57.992,-4,57.992,13.777))
    from .occluders import slab
    slab(main,20.032)
    paving("warm",main,20.269,.424)
    paving("roof",main,20.431,.168)
    base("roof",0,5.707,20.456,115.91,16.16,.038)
    for s in (-1,1):
        extent('warm',s*61.941,s*96.396,L,H,14.50,.386)
        extent('roof',s*61.94,s*96.488,L,H,14.882,.264)
        for y in [L+.255,H-.255]:
            base('ash',s*78.511,y,15.079,34.28,.352,.81)
            base('alu',s*78.511,y,15.887,34.36,.415,.076)
        for p,t in [((s*72,L+1.7),(s*88,C)),((s*88,C),(s*72,H-1.7))]:
            line("ash",p,t,15.097,.518,.947,.27)
            line("alu",p,t,16.017,.569,.092,.35)
        a=Polygon([(s*72,L+1.86),(s*87.72,C),(s*72,H-1.86)])
        paving('deck' if s>0 else 'lawn',a,15.261,.129)
        for u in range(8):
            base('vent',s*(74.42+u*.82),C,15.258,.353,6.735,.163)
        base('roof',s*94.583,C,15.079,4.361,25.993,.262)
    for s in (-1,1):
        a=.169*s
        part('skyglass',s*3.226,C,20.825,6.591,41.972,.092,0,0,a)
        for y in span(27.256,T-27.256,21):
            part('alu',s*3.238,y,20.884,6.591,.137,.201,0,0,a)
        for x in span(.066,6.431,5):part('alu',s*x,C,21.462-math.tan(.169)*x,.122,42.37,.197)
        for y in [27.35,T-27.35]:
            part('ash',s*3.2,y,20.761,6.712,.296,.45,0,0,a)
            faces('skyglass',[(0,y,20.156),(s*6.52,y,20.156),(0,y,21.439)],[[0,1,2]])
    base("alu",0,C,21.369,.286,42.31,.207)
    from .roof_fittings import assemble
    assemble()

def run():
    for j in range(5):flooring(j)
    access();roof()

