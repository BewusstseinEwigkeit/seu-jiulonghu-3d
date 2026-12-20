
"""Runliang lecture hall. The east side balcony looks across the cut in the fourth-floor slab."""
from .model import *
from .envelope import C
FLOOR=Z[2]
SIDE=11.68
BACK=91.88
OVERHANG=86.96
CEILING=14.287

def auditorium_chair():
    proto('报告厅座椅')
    # Floor mounted, with curved plywood back, burgundy piping and two arm rests.
    for u in [-.229,.229]:
        base('iron',u,.011,.009,.075,.411,.026,r=.009)
        base('iron',u,.042,.026,.044,.206,.586,r=.014)
        base('mahogany',u,-.021,.612,.083,.431,.048,r=.016)
        base('bistre',u,-.015,.492,.062,.317,.116)
    base('iron',0,-.053,.372,.471,.449,.053,r=.015)
    base('velvet',0,-.053,.414,.445,.448,.085,r=.031)
    for material,dy,w,bottom,top in [('velvet',.0,.258,.456,1.014),('ebonite',.036,.23,.467,.981)]:
        sides=[(dy-.039,bottom),(dy-.031,top-.027),(dy-.019,top),(dy+.018,top),(dy+.027,top-.032),(dy+.037,bottom)]
        pts=[];f=[]
        for i in range(13):
            t=(i-6)/6.
            for y,h in sides:
                fall=(.094 if h>.72 else .024)*t**6
                pts.append((w*t,.185+.167*(h-.548)+y-.048*t*t,h-fall))
            if i:
                prev=6*(i-1)
                for j in range(6):
                    p=prev+j;q=prev+(j+1)%6
                    f.append([p,p+6,q+6,q])
        f+=[list(range(6)),[77-i for i in range(6)]]
        faces(material,pts,f)
    base('brasslip',0,.311,.864,.103,.006,.038)

def projection(x,y,z,angle,width,ht,small=False):
    def at(u=0,v=0):return offset(x,y,angle,u,v)
    base('iron',x,y,z-.094,width+.224,.152,ht+.188,angle,.017)
    base('silverscreen',*at(0,-.081),z,width,.021,ht,angle)
    # A projected still of our own south-entrance model. The image is confined to the screen UVs.
    extent=min(width-.093,(ht-.075)*1.5)
    if extent>0:
        coords=[(*at(i*extent,-.094),z+ht*.5+j*extent/1.5) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
        faces('projected',coords,[[0,1,2,3]],[[0,0],[1,0],[1,1],[0,1]])
    base('black',*at(0,-.032),z+ht+.071,width+.391,.214,.137,angle)
    if small:
        for s in [-1,1]:base('iron',*at(.401*width*s,-.135),z-.124,.122,.086,.083,angle)
    else:
        base('graphite',*at(0,-.12),z-.114,width+.361,.086,.067,angle)

def stage():
    z=FLOOR
    polygon=Polygon([(65.986,C-7.69),(68.966,C-8.138),(70.656,C-7.719),(71.562,C-6.347),
                     (71.562,C+6.347),(70.656,C+7.719),(68.966,C+8.138),(65.986,C+7.69)])
    paving('stagedeck',polygon,z+.657,.652)
    for p,t in edges(polygon):
        line('ebonite',p,t,z,.107,.581)
        line('rosewood',p,t,z+.581,.136,.075)
        line('brasslip',p,t,z+.617,.142,.006)
        if max(p[0],t[0])<71.51 or abs(p[1]-t[1])<2:fence(p,t,z,.085,.617)
    for s in [-1,1]:
        fence((71.56,C+s*1.159),(71.56,C+s*6.35),z,.108,.591)
        base('bronze',70.96,C+s*5.845,z+.649,.135,.339,.012)
        base('iron',66.821,C+s*6.442,z+.659,.446,.322,2.973,r=.023)
        for i in range(16):
            base('anod',67.057,C+s*6.442,z+.789+i*.156,.021,.291,.012)
        p=(66.072,C+s*6.674);t=(71.542,C+s*SIDE)
        line('acoustic',p,t,z,.278,9.42);fence(p,t,z,.299,9.42)
        a=atan2(t[1]-p[1],t[0]-p[0])+(pi if s<0 else 0)
        x,y=offset(68.535,C+s*8.931,a,0,-.213)
        projection(x,y,z+2.06,a,3.289,2.297,True)
        for i in range(6):
            b0=(i+.225)/6.
            u,v=(p[0]+b0*(t[0]-p[0]),p[1]+b0*(t[1]-p[1]))
            base('walljoint',u,v,z,.014,.286,9.037,a)
        for h in (1.166,2.321,3.476,4.631,5.786,6.941,8.096):line('walljoint',p,t,z+h,.285,.012)
        u,v=offset(70.183,C+s*10.413,a,0,-.159)
        base('iron',u,v,z+.972,.861,.077,3.037,a)
        for j in range(13):
            xx,yy=offset(u,v,a,-.365+.061*j,-.049)
            base('anod',xx,yy,z+1.048,.014,.06,2.899,a)
        base('light',69.152,C+s*6.994,13.951,.721,.214,.056)
    for i in range(4):
        x=71.557+i*.283
        base('mahogany',x+.142,C,z,.287,2.317,.657*(4-i)/5)
        base('spun',x+.265,C,z+.657*(4-i)/5,.036,2.313,.008)
    walk(72.693,71.553,C-1.129,C+1.129,z,z+.657,0)
    walk(66.231,71.553,C-6.221,C+6.221,z+.657)
    block('acoustic',65.976,C,z,.357,13.826,9.441)
    for y in span(C-6.515,C+6.515,10):base('walljoint',66.158,y,z,.015,.014,9.36)
    for h in [1.282,2.571,3.86,5.15,6.44,7.728,9.017]:base('walljoint',66.162,C,z+h,.015,13.232,.016)
    projection(66.418,C,z+1.165,pi*.5,7.183,4.682)
    top=z+.665
    c=C-4.168
    block('maple',69.734,c,top,.612,.812,1.078,r=.026)
    base('wood',69.734,c,top+.019,.732,.914,.066,r=.012)
    base('maple',69.734,c,top+1.056,.725,.921,.092,r=.013)
    base('bronze',70.049,c,top+.163,.025,.648,.798,r=.012)
    label('东 南 大 学',70.072,c,top+.637,.552,.116,pi/2,2)
    for s in [-1,1]:
        rod('iron',(69.766,c+s*.249,top+1.147),(69.696,c+s*.199,top+1.439),.009)
        rod('ebonite',(69.696,c+s*.199,top+1.439),(69.636,c+s*.166,top+1.478),.022)
        base('parchment',69.89,C-2.356+s*.454,top+.798,.195,.256,.009)
        base('velvet',70.106,C-2.366+s*.494,top+.78,.057,.209,.099)
    block('rosewood',69.749,C-2.34,top,.781,2.148,.745,r=.019)
    base('mahogany',69.748,C-2.34,top+.74,.857,2.251,.054,r=.017)
    put('报告厅座椅',69.041,C-2.377,top,pi/2)
    column('ivory',69.812,C-2.298,top+.796,.053,.114,16)
    column('iron',69.812,C-2.298,top+.908,.055,.009,16)

def rows(first,qty,z,start,rise,depth,balcony=False):
    xs=first
    for row in range(qty):
        spacing=1.102 if not balcony else 1.026
        a=first+row*spacing
        foot=z+start+rise*row
        x=a+spacing*.548
        if foot>z+.005:
            base('iron',a+spacing*.5,C,z,spacing,23.143,foot-z)
        base('theatrecarpet',a+spacing*.5,C,foot,spacing,23.168,.018)
        base('ash',a+.043,C,foot+.006,.055,23.152,.013)
        walk(a,a+spacing,C-SIDE+.159,C+SIDE-.159,foot+.018,foot+.018,0)
        for v,count in [(0,16),(-8.046,7),(8.046,7)]:
            d=.597 if not v else .576
            for i,t in enumerate(span(-count*.5,count*.5,count)):
                u=v+t*d
                yaw=(-.041 if v>0 else .041) if v else 0.
                put('报告厅座椅',x,C+u,foot+.018,-pi/2+yaw,.986)
                if i in (0,count-1):
                    base('iron',x,C+u+(-.27 if i==0 else .27),foot+.141,.314,.034,.361)
                    base('brasslip',x,C+u+(-.292 if i==0 else .292),foot+.318,.123,.008,.089)
            solid(x,C+v,foot,.693,count*d,1.014)
        for v in [-10.974,-5.414,5.414,10.974]:
            base('brasslip',a+.033,C+v,foot+.018,.042,.734,.006)
            if row%2==0:base('filament',a+.033,C+v,foot+.021,.025,.173,.007)
        xs=a+spacing
    y=z+start+(qty-1)*rise+.019
    if xs<depth:
        base('theatrecarpet',.5*(depth+xs),C,y-.019,depth-xs,23.162,.024)
        if y-z>.03:base('iron',.5*(depth+xs),C,z,depth-xs,23.162,y-z-.016)
        walk(xs,depth,C-SIDE+.155,C+SIDE-.155,y)
    return xs,y

def wings():
    z=FLOOR
    for s in (-1,1):
        y=C+s*SIDE
        # Four independent openings – two in the flank aisle, two above the balcony.
        for u,v,h,d in [(65.96,72.137,0,9.49),(74.199,86.8,0,9.49),(86.8,91.86,0,4.99),
                        (86.8,87.274,4.99,4.38),(89.42,91.86,4.99,4.38)]:
            block('honeywall',.5*(u+v),y,z+h,v-u,.246,d)
        for x,h in [(73.168,0),(88.349,4.99)]:
            base('honeywall',x,y,z+h+2.529,2.165,.259,1.71)
            for t in [-1,1]:
                base('ebonite',x+t*1.034,y,z+h,.123,.377,2.582)
                block('rosewood',x+t*1.015,y-s*.514,z+h,.09,.947,2.431)
                base('brasslip',x+t*1.022,y-s*.805,z+h+.79,.155,.054,.476)
            base('ebonite',x,y,z+h+2.444,2.173,.311,.126)
            base('pine',x,y,z+h+2.668,.786,.353,.219)
            for d in [-1,1]:
                label('安全出口',x,y+d*.189,z+h+2.773,.604,.14,0 if d<0 else pi,0)
            base('mahogany',x,y+s*.207,z+h+3.221,4.066,.109,.686)
            label('润 良 报 告 厅',x,y+s*.266,z+h+3.601,2.875,.299,0 if s<0 else pi,1)
        base('acoustic',69.136,y,z+2.528,7.24,.258,6.847)
        base('acoustic',78.842,y,z+4.294,14.998,.4,4.923)
        for i in range(11):
            x=71.891+i*1.375
            base('walljoint',x,y,z+4.373,.009,.414,4.881)
            if i%3==1:
                base('maple',x,y,z+1.114,.721,.536,7.899)
                base('ebonite',x,y-s*.271,z+6.617,.082,.032,2.378)
                base('spun',x,y-s*.272,z+3.175,.177,.094,.416)
                base('diffuser',x,y-s*.275,z+3.549,.214,.096,.044)
        for h in [4.66,5.91,7.12,8.29]:base('walljoint',78.84,y,z+h,14.966,.404,.013)
        base('walnut',78.822,y,z+4.231,14.961,.411,.086)
        for h in (.143,1.258,2.366,3.488):
            base('walljoint',80.388,y,z+h,11.711,.253,.009)
        for u in (75.31,82.238,85.495):
            base('iron',u,y-s*.261,z+4.59,.366,.403,.597,r=.012)
            for t in [-1,1]:
                rod('graphite',(u,y-s*.472,z+4.889+t*.155),(u,y-s*.498,z+4.889+t*.155),.133,14)
        for u in [66.791,71.269,76.696,82.13,87.556,92.547]:
            base('diffuser',u,C+s*13.455,z+3.751,1.426,.231,.046)
            base('diffuser',u,C+s*13.455,z+8.798,1.426,.231,.046)
    for v in [0,4.99]:
        h=4.632 if v==0 else 4.412
        block('bistre',BACK,C,z+v+.004,.316,2*SIDE,h)
        for y in span(C-SIDE,C+SIDE,17):
            base('walnut',BACK-.175,y,z+v+.108,.049,1.344,h-.249)
        for x in span(63.05,65.694,2):
            for y in span(C-13.172,C+13.172,8):
                base('diffuser',x,y,z+v+3.75,.926,.19,.033)

def ceiling():
    z=CEILING
    base('plaster',78.599,C,z,26.429,23.619,.308)
    for j,x in enumerate(span(66.172,91.73,13)):
        base('plaster',x,C,z-.298,1.73,23.457,.315)
        for t in [-1,1]:
            base('iron',x+.887*t,C,z-.18,.12,23.265,.094)
            if j%2==0:base('light',x+.904*t,C,z-.184,.078,23.039,.024)
        if j%2:
            for y in span(C-11.372,C+11.372,10):
                column('iron',x,y,z-.315,.159,.024,16)
                column('diffuser',x,y,z-.322,.129,.017,16)
        if not j%3:
            for y in span(C-9.113,C+9.113,6):
                base('vent',x,y,z-.309,.528,1.541,.021)
                for k in range(7):base('graphite',x-.223+.076*k,y,z-.327,.029,1.49,.024)
    base('void',71.907,C,z-.512,.96,17.284,.52)
    for t in [-1,1]:
        for y in span(C-8,C+8,7):
            rod('graphite',(71.907+t*.128,y,z-.345),(71.907+t*.226,y,z-.639),.139,12)
            column('bulb',71.907+t*.219,y,z-.659,.087,.025,12)
    for y in span(C-9.98,C+9.98,14):
        base('diffuser',88.966,y,9.442,.967,.218,.024)
    base('warm',86.989,C,9.521,.229,23.33,1.269)
    base('mahogany',86.984,C,10.77,.26,23.367,.086,r=.014)
    solid(86.984,C,9.9,.26,23.345,1.106)
    base('iroko',86.864,C,9.538,.049,23.315,1.181)
    for t in [-1,1]:base('darkpane',86.801,C+t*4.977,9.656,.114,2.644,.936)

def run():
    auditorium_chair()
    group('23 馆舍/A304 润良报告厅 · 舞台与墙板')
    stage();wings();ceiling()
    group('23 馆舍/A304 润良报告厅 · 池座')
    rows(74.291,15,FLOOR,.0,.123,91.682)
    group('24 馆舍/A304 润良报告厅 · 楼座')
    rows(88.142,3,Z[3],.0,.158,91.694,True)

