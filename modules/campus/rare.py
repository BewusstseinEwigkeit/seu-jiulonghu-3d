"""B502. Freestanding hardwood moon gate, reading room and inlaid parquet."""
from .model import *

def parquet(x0,x1,y0,y1,z):
    # Square block marquetry. Faces share five finish batches, no hidden boards.
    table={key:([],[]) for key in ['parquet0','parquet1','parquet2','parquet3','parquet4']}
    def face(pts,k):
        v,f=table['parquet'+str(k)]
        i=len(v)
        v.extend(pts);f.append([i+j for j in range(len(pts))])
    nx=max(1,round((x1-x0)/.755));ny=max(1,round((y1-y0)/.755))
    dx=(x1-x0)/nx;dy=(y1-y0)/ny
    for i,x in enumerate(span(x0,x1,nx)):
        for j,y in enumerate(span(y0,y1,ny)):
            def ring(xx,yy):
                return [(x+dx*a*xx,y+dy*b*yy,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            outer=ring(.498,.498);inner=ring(.427,.427)
            for k in range(4):
                a=k;b=(k+1)%4
                mid=tuple((f0+f1)*.5 for f0,f1 in zip(inner[a],inner[b]))
                face([outer[a],outer[b],inner[b],inner[a]],(i+j+k)%2)
                face([inner[a],mid,(x,y,z)],2+((k+i+j)%2))
                face([mid,inner[b],(x,y,z)],4 if k%2 else 2)
    for key,(v,f) in table.items():faces(key,v,f)

def frame(x,y,z):
    wood='rosewood'
    # The entrance is open and keeps its own supporting uprights. Positive X is into the room.
    def arc(r,R,lo,hi,depth,a0=x,mat=wood):
        v=[];f=[]
        n=max(6,round((hi-lo)*22))
        for i in range(n+1):
            t=lo+(hi-lo)*i/n
            for u,d in [(r,-depth/2),(R,-depth/2),(R,depth/2),(r,depth/2)]:
                v.append((a0+d,y+u*cos(t),z+1.49+u*sin(t)))
            if i:
                for j in range(4):
                    h=(i-1)*4;t=(j+1)%4
                    f.append([h+j,h+t,h+4+t,h+4+j])
        f.extend([[3,2,1,0],[4*n,4*n+1,4*n+2,4*n+3]])
        faces(mat,v,f)
    for v in [-.148,.148]:
        arc(1.234,1.281,-.981,pi+.981,.047,x+v)
        arc(1.248,1.257,-.981,pi+.981,.049,x+v,'bronze')
    for d in range(13):
        angle=-.976+d*(pi+1.952)/12
        rod(wood,(x-.171,y+1.255*cos(angle),z+1.49+1.255*sin(angle)),
                 (x+.171,y+1.255*cos(angle),z+1.49+1.255*sin(angle)),.019,8)
    arc(1.233,1.699,1.112,2.03,.395)
    for i in (1.24,1.657):
        arc(i,i+.02,1.112,2.03,.414,x,'bronze')
    for t in (1.112,2.03):
        for d in (-.217,.217):
            rod(wood,(x+d,y+1.232*cos(t),z+1.49+1.232*sin(t)),(x+d,y+1.711*cos(t),z+1.49+1.711*sin(t)),.027)
    for sign in [-1,1]:
        label('特藏阅览室',x+.202*sign,y,z+2.921,.783,.158,sign*pi/2,1)
        a,b=.718,2.863
        block(wood,x,y+sign*1.804,z+.04,.46,2.171,.306)
        base('mahogany',x,y+sign*1.804,z+.081,.506,2.209,.031)
        base('brasslip',x,y+sign*1.804,z+.322,.489,2.189,.011)
        # Square lattice, stepped small shelves and fretwork braces.
        for j,(u,h,t) in enumerate([(.718,.326,.458),(1.13,.326,.839),(1.307,.328,2.22),
                                  (1.584,1.721,2.738),(1.828,.32,1.738),(2.091,1.042,3.118),
                                  (2.484,.331,2.225),(2.855,.32,3.132)]):
            for dx in [-.16,.16]:
                base(wood,x+dx,y+u*sign,z+h,.045,.036,t-h)
            base(wood,x,y+u*sign,z+t-.033,.391,.045,.046)
        for u0,u1,h in [(.722,2.852,.352),(1.06,2.481,.828),(1.256,2.089,1.292),
                        (1.239,2.85,1.723),(1.185,2.861,2.193),(.994,1.592,2.477),(.636,2.089,2.732),(.631,2.871,3.10)]:
            base(wood,x,y+sign*(u0+u1)/2,z+h,.384,u1-u0,.03)
            for k in [u0,u1]:
                for dx in (-.165,.165):
                    p=(x+dx,y+k*sign,z+h-.133)
                    q0=(x+dx,y+(k+(.135 if k==u0 else -.135))*sign,z+h)
                    rod(wood,p,q0,.012,6)
                    rod(wood,(p[0],p[1],p[2]+.074),q0,.009,6)
        solid(x,y+sign*2.032,z,.424,1.684,3.1)
        for yy in [1.175,1.308]:
            solid(x,y+sign*yy,z,.379,.162,2.176)
        # small thread-bound fascicles on the outer shelf
        for j in range(4):
            base('blue',x,y+sign*2.29,z+1.758+j*.032,.262,.252,.03,.038*j)
            base('paper',x-.002,y+sign*2.29,z+1.761+j*.032,.266,.254,.024,.038*j)

def special():
    z=Z[4]
    group('25 馆舍/B502 特藏阅览室')
    parquet(-51.343,-17.438,13.326,23.69,z+.011)
    frame(-37.41,20.274,z+.014)
    # Historical collection is the northern strip of the south wing.
    block('rosewood',-34.399,13.294,z,33.922,.117,3.643)
    base('parchment',-34.399,13.372,z+.979,33.921,.066,2.675)
    base('rosewood',-34.399,13.45,z+.944,33.924,.152,.117)
    base('warm',-34.399,18.617,z+3.583,33.862,10.611,.314)
    base('plaster',-34.409,21.147,z+3.343,33.845,3.826,.266)
    for y in [19.126,23.136]:
        base('rosewood',-34.417,y,z+3.417,33.868,.087,.171)
        base('filament',-34.417,y,z+3.387,33.863,.053,.036)
    for u in span(-51.192,-17.486,13):
        for v in [14.083,17.226,20.864]:
            h=z+(3.332 if v>19.1 else 3.576)
            column('bronze',u,v,h-.079,.164,.088,18)
            column('diffuser',u,v,h-.09,.138,.027,18)
        base('rosewood',u,23.521,z,.049,.172,1.096)
        base('mahogany',u,23.532,z,2.59,.159,.98)
        base('rosewood',u,23.486,z+.154,2.575,.179,.026)
        base('rosewood',u,23.485,z+.918,2.575,.191,.036)
        base('rosewood',u,23.486,z+1.015,2.592,.293,.073)
    for y in [13.783,17.02]:
        for x in [-47.557,-41.898,-33.862,-27.967,-21.443]:
            for dx in [-1.346,1.346]:put('密架'+str(int(x)%2),x+dx,y,z+.012)
            solid(x,y,z,5.426,.628,2.183)
    for x in [-48.946,-44.014,-33.526,-29.258,-25.389,-21.813]:
        put('书桌2',x,15.375,z+.014,0,.912)
        solid(x,15.375,z,2.094,2.032,1.348)
    for x in [-48.496,-45.326,-42.19,-34.577,-31.444,-28.21,-25.031,-21.957,-19.126]:
        put('阅览沙发',x,22.687,z+.015,0,.93)
        solid(x,22.687,z,1.97,.914,.936)
    for x in [-32.259,-28.347,-24.187,-20.141,-46.301]:
        base('rosewood',x,18.043,z+.015,2.92,.597,.783)
        base('maple',x,18.043,z+.779,3.017,.648,.073)
        for i in [-1,0,1]:
            for j in range(3):
                put('主题书格'+str((j+i+4)%5),x+i*.875,18.147,z+.853+.344*j,pi,1.03,.893,.883)
        base('rosewood',x,18.099,z+1.862,3.015,.654,.062)
        solid(x,18.056,z,3.018,.678,1.878)
    for u in [-43.017,-26.842,-19.602]:
        put('大厅盆树',u,22.962,z+.015,.63,.838)
    # Secondary archive corridor south of the public reading area.
    for x,title in [(-47.967,'B504    特藏书库'),(-35.912,'B501    特藏书库'),(-24.316,'A501    校友捐赠室')]:
        base('travertine',x,10.796,z+2.574,11.477,.131,1.571)
        for t in (-1,1):
            block('linen',x+5.644*t,7.25,z,.139,7.083,4.228)
        for j in [-1,1]:
            for i in range(3):
                put('密架'+str(i),x+3.216*j,5.148+1.944*i,z+.013)
                solid(x+3.216*j,5.148+1.944*i,z,2.703,.668,2.218)
        for j in [-1,1]:
            block('rosewood',x+3.385*j,10.932,z,4.543,.094,3.575)
        label(title,x,10.888,z+2.811,2.914,.308,pi,2)

