"""Reusable desk objects. Sizes, page breaks and leaf edges are modelled in metres."""
from .model import *

def rectuv(box):
    a,b,c,d=box
    return [[a,b],[c,b],[c,d],[a,d]]

def book(x,y,z,w,d,h,a,kind,traces=False):
    """Hand-sewn volume. Folded sheets are inset behind irregular cloth covers."""
    def point(u,v,t):return (*offset(x,y,a,u,v),z+t)
    tone=['clothblue','clothtea','clothbrown'][kind%3]
    base(tone,x,y,z,w,d,.0035,a)
    base(tone,x,y,z+h-.0033,w,d,.0033,a)
    half=(h-.0065)/3
    for i in range(3):
        phi=a+.0043*sin(i*2.1+z)
        base('riceleaf' if not i%2 else 'ricecream',*offset(x,y,a,.0016*cos(i+z),.0008*sin(i+w)),z+.00331+i*half,
             w-.0052+.0016*cos(i),d-.006+.002*cos(i+z),half-.00022,phi)
    # The right fold is covered by cloth. The label is part of the book's UV.
    base(tone,*offset(x,y,a,w*.5-.0036,0),z+.002,.0067,d-.004,h-.003,a)
    u0,v0,u1,v1=BOOK_UV[kind%3]
    corners=[point(w*u,d*v,h+.00028) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    faces('stationery',corners,[[0,1,2,3]],rectuv((u0,v0,u1,v1)))
    # Real stab binding with a continuous spine cord.
    n=6 if traces else 4
    for i in range(n):
        v=d*(i/(n-1)-.5)*.856
        edge=point(w*.5+.001,v,h+.0014)
        rod('twine',point(.414*w,v,h+.001),edge,.00138,6)
        rod('twine',edge,point(.5*w+.001,v,.00041),.00117,6)
        if traces:
            oval('bistre',*point(.414*w,v,h+.0005),.00251,.00251,.00084,8,4)
            if i:rod('twine',last,point(.414*w,v,h+.001),.00116,6)
            last=point(.414*w,v,h+.001)

def heap(x,y,z,angle,seed,n,scale=1.,desk=False):
    rn=random.Random(seed)
    rr=rn.uniform(.239,.257)*scale
    d=rn.uniform(.321,.35)*scale
    for i in range(n):
        a=angle+rn.uniform(-.058,.058)
        w=rr+rn.uniform(-.023,.017)
        deep=d+rn.uniform(-.018,.012)
        h=rn.uniform(.021,.041)*scale
        book(x+rn.uniform(-.017,.016),y+rn.uniform(-.024,.025),z,w,deep,h,a,(seed+i//2)%3,desk)
        z+=h+.00057

def reed(x,y,z,b,dx,dy,dz,color,r,hair):
    u,v,h=x+dx,y+dy,z+dz
    rod(color,(x,y,z),(u,v,h),r,10)
    rod('oiledbrass',(u,v,h-.0022),(u,v,h+.006),r+.00067)
    rod('ebonite',(u,v,h+.006),(u,v,h+.024),r+.0003)
    last=None
    for t,rho in [(0,.89),(.28,1.04),(.64,.69),(.84,.32),(1,.027)]:
        ring=[(u+.27*dx*t*.25+cos(i*pi*.2)*r*rho,v+dy*.274*t*.32+sin(i*pi*.2)*r*rho,h+.023+t*hair) for i in range(10)]
        if last:faces('ricecream' if b%3 else 'inkstone',last+ring,[[i,(i+1)%10,10+(i+1)%10,10+i] for i in range(10)])
        last=ring

def brushpot(x,y,z):
    # Capped hollow bamboo with an unequal collection of brushes and a carved rest.
    column('inkstone',x,y,z,.068,.009,28)
    column('oakstile',x,y,z+.009,.066,.146,56)
    column('oiledbrass',x,y,z+.152,.067,.006,32)
    column('blackpear',x,y,z+.158,.062,.001,36)
    for h in (.019,.044,.104,.149):column('warmfret',x,y,z+h,.0668,.00146,48)
    for i in range(9):
        a=i*2.39996
        d=.013+.034*(i/9)**.53
        g=.098+.097*sin(i*6.76)**2
        tilt=.034*(1+i%4/4)
        reed(x+d*cos(a),y+d*sin(a),z+.157,i,tilt*cos(a),tilt*sin(a),g,['mahogany','maple','ebonite','bistre'][i%4],.0042+.00126*(i%3),.029+.006*(i%4))
    for h in (.028,.04,.11,.123):
        column('teakhoney',x,y,z+h,.0668,.0023,32)

def slip(x,y,z,a):
    # Very slightly buckled rice paper. Index rows follow the short fibre direction.
    v=[];uv=[];f=[]
    left,bottom,right,top=BOOK_UV[3]
    for j in range(21):
        t=j/20
        for i in range(15):
            s=i/14;n=len(v)
            curl=.00091*sin(t*11.+s*3.1)+.00041*cos(t*8.-s*12.)
            rise=.009*(s**13+(1.-s)**14)*(.42+.58*cos(t*3.)**2)
            v.append((*offset(x,y,a,(s-.5)*.292,(t-.5)*.537),z+curl+rise+.00136))
            uv.append([left+(right-left)*s,bottom+(top-bottom)*t])
            if i*j:f.append([n-16,n-15,n,n-1])
    faces('stationery',v,f,uv)

def keepers(x,y,z,a,seed):
    # A sheaf rolled onto a hardwood spindle, with woven ties.
    r=.041+.008*sin(seed)
    def p(u):return (*offset(x,y,a,u,0),z+r)
    rod('ricecream' if seed%3 else 'clothtea',p(-.307),p(.307),r,24)
    for u in (-1,1):
        rod('twine',p(.286*u),p(.293*u),r*1.036,20)
        rod('bistre',p(.306*u),p(.353*u),.017,16)
        rod('redwood',p(.335*u),p(.35*u),.021,16)
        rod('brasslip',p(.346*u),p(.349*u),.0216,16)
    rod('sepiacloth',p(-.016),p(.014),r*1.038,20)
    rod('seal',p(-.003),p(.003),r*1.059,20)


BOOK_UV=[(.004,.005,.246,.528),(.255,.005,.495,.528),(.505,.005,.743,.528),(.756,.007,.992,.528)]

def jar(x,y,z,a=1.,phase=0.):
    # Cubic-smoothed curved sections, two ceramic walls at the lip and a foot ring.
    # The painted motif travels continuously around the body. The seam faces the wall.
    knots=[(.068,.023),(.077,.041),(.094,.08),(.112,.146),(.126,.219),
           (.124,.251),(.114,.281),(.093,.309),(.07,.327),(.053,.345)]
    section=[]
    for j in range(len(knots)-1):
        p,q,r,s=[knots[max(0,min(len(knots)-1,j+i))] for i in [-1,0,1,2]]
        for m in range(3):
            t=m/3
            section.append(tuple(.5*(2*Q+(-P+R)*t+(2*P-5*Q+4*R-S)*t*t+(-P+3*Q-3*R+S)*t**3) for P,Q,R,S in zip(p,q,r,s)))
    section.append(knots[-1])
    n=64
    def turn(seq,mat,lo,hi):
        pts=[];f=[];uv=[]
        for j,(r,h) in enumerate(seq):
            for i in range(n+1):
                theta=phase+i*(2*pi/n)
                u=i/n
                v=(h-seq[0][1])/(seq[-1][1]-seq[0][1]) if hi>lo else j/(len(seq)-1)
                k=len(pts)
                pts.append((x+a*r*cos(theta),y+a*r*sin(theta),z+h*a))
                uv.append([.0023+u*.9954,lo+(hi-lo)*v])
                if i*j:f.append([k-n-2,k-n-1,k,k-1])
        faces(mat,pts,f,uv)
    turn([(.002,.013),(.057,.01),(.064,.008),(.064,.0),(.072,.0),(.075,.006),(.075,.014),(.073,.021),(.068,.023)],'glaze',0,0)
    turn(section,'porcelain',.5374,.995)
    turn([(.053,.345),(.048,.354),(.045,.365),(.043,.384),(.044,.401),(.048,.417),(.053,.429),(.06,.433)],'glaze',0,0)
    turn([(.06,.433),(.061,.437),(.059,.44),(.054,.441)],'porcelain',.92,.989)
    turn([(.054,.441),(.051,.438),(.044,.424),(.039,.402),(.038,.376),(.041,.35),(.069,.318),(.091,.294),(.087,.267),(.001,.244)],'glaze',0,0)
    for r,h in [(.075,.014),(.0446,.37),(.0458,.364),(.0466,.412)]:
        turn([(r+.0004,h-.001),(r+.0004,h+.0013)],'teapotblue',0,0)

def accessories():
    # Desktop at 0.880 m, with a brush stand at the rear and folded handscrolls.
    jar(1.147,.15,.8803,.981,1.46)
    brushpot(-.505,.406,.887)
    heap(-1.232,-.161,.881,.072,27,3,.953,True)
    slip(-.116,.013,.8921,-.037)
    for j in range(3):
        base('riceleaf',.227+.002*j,.022+.002*j,.892+.0007*j,.257,.481,.00063,.043-.012*j)
    # Partly opened handscroll, resting on an ebony support.
    keepers(1.031,-.423,.881,.021,3)
    for u in (-1,1):
        base('ebonite',.39*u+.072,.081,.894,.039,.421,.022,-.044,r=.008)
        base('oiledbrass',.39*u+.072,.081,.913,.023,.267,.003,-.044)
    start=(-.661,-.241,.897);end=(-.562,.049,.899)
    at=lambda t:tuple(p+(q-p)*t for p,q in zip(start,end))
    rod('oakcut',start,end,.0069,18)
    for m,u,v,r in [('blackpear',-.013,0,.0072),('latch',0,.014,.0071),('ebonite',.878,.884,.007),
                    ('ebonite',.89,.895,.007),('dimbrass',.981,1.008,.0072)]:
        rod(m,at(u),at(v),r,16)
    # A few denser points of ink at the frayed end of the brush on the blotter.
    for x,y,r in ((-.542,.103,.0011),(-.542,.116,.0019),(-.528,.125,.0006)):
        oval('duanstone',x,y,.89223,r,r*.73,.00016,7,4)
    rod('ebonite',(-.562,.049,.898),(-.555,.068,.898),.0073,10)
    oval('inkstone',-.55,.087,.898,.007,.021,.0068,14,7)
    for x,y,h,material,a in [(.627,.261,.083,'limerock',.18),(.697,.292,.068,'waxstone',-.15),(.607,.323,.099,'carvedjade',.15)]:
        base(material,x,y,.89,.043,.042,h,a,r=.005)
        base('cinnabar',x,y,.889,.044,.043,.003,a)
        oval(material,x,y,.889+h,.02,.019,.016,10,7)
    # Slim inset rail and aprons. The band below the writing surface is rebated.
    for s in [-1,1]:
        base('mahoganybase',0,.549*s,.808,3.129,.008,.012)
        base('oldoak',0,.55*s,.852,3.121,.004,.003)
        for h in (.676,.721):
            base('mahoganybase',0,.482*s,h,2.752,.012,.009)
        for t in (-1,1):
            for h in (.193,.247):
                base('mahoganybase',1.399*s,.437*t,h,.128,.128,.008,r=.002)
            # A mitred bracket between a stile and the lower face of the apron.
            part('oldoak',1.248*s,t*.439,.538,.271,.058,.049,0,-s*.696,r=.008)

def shelving(x,y,z,side):
    # Glazed low cabinets with individually bound editions and a few rolled scrolls.
    for u in [-1,1]:
        base('oldoak',x+.173,y+u*1.219,z,.554,.062,2.717)
        base('mahoganybase',x-.088,y+u*1.211,z,.035,.086,2.724)
    base('oldoak',x+.433,y,z+.036,.056,2.404,2.631)
    base('mahoganybase',x+.146,y,z+2.676,.637,2.57,.089)
    base('oldoak',x+.123,y,z+2.632,.598,2.526,.052)
    base('oldoak',x+.167,y,z+.012,.565,2.415,.441)
    for t in [-1,1]:
        base('mahoganybase',x-.121,y+t*.589,z+.056,.025,1.161,.362)
        base('oldoak',x-.14,y+t*.589,z+.097,.014,1.062,.279)
        oval('oiledbrass',x-.163,y+t*.087,z+.271,.025,.018,.024)
    for j in range(5):
        z1=z+.461+.537*j
        base('oldoak',x+.149,y,z1,.54,2.459,.044)
        base('mahoganybase',x-.118,y,z1-.016,.027,2.386,.051)
        base('oiledbrass',x-.134,y,z1+.016,.005,2.358,.004)
    for j in range(4):
        z1=z+.506+.537*j
        for k in (-1,0,1):
            t=y+.771*k
            num=(j*3+k+1)+(12 if side==1 else 0)
            if num in (4,21):
                jar(x+.115,t,z1,.859 if j==1 else .702,.032)
            elif num in (0,7,13,17,22):
                for r in range(2):
                    keepers(x+.078+.137*r,t,z1,pi*.5+.026*r,r+num)
                keepers(x+.148,t+.028,z1+.081,pi*.5-.024,num+1)
            elif num in (3,12,19):
                for u in (-1,1):
                    heap(x+.114,t+.184*u,z1,-1.539+.02*u,51+num+u,5+int(u),.823)
            elif num==10:
                brushpot(x+.091,t-.087,z1)
                base('ricecream',x+.105,t+.169,z1,.311,.217,.007,.087)
                base('sepiacloth',x+.105,t+.169,z1+.007,.288,.193,.034,.087)
            else:
                heap(x+.11,t+.048*sin(j*12.+side),z1,pi*.5+.04*sin(num+.1),8+num,4+int((num*3+1)%5),1.19)
    for v in [-.387,.387]:
        for k in range(4):
            if (k+side+int(v>0))%3==0:
                base('oldoak',x+.14,y+v,z+.498+.537*k,.534,.026,.503)


def armchair():
    """Horseshoe armchair with curved crest and a raked splat. Front is local -Y."""
    proto('圈椅')
    wood='oldwalnut'
    def rail(profile,r=.018):
        for p,q in zip(profile,profile[1:]):rod(wood,p,q,r,14)
        for p in profile:oval(wood,*p,r,r,r,12,6)
    # Round front uprights, slightly splayed posts, footrest and staggered stretchers.
    for t in [-1,1]:
        for u in [-1,1]:
            rod(wood,(.262*t,.247*u,.003),(.242*t,.229*u,.451),.021,16)
            column('mahoganybase',.262*t,.247*u,.003,.022,.019,16)
        base(wood,.254*t,0,.126,.026,.469,.03,r=.008)
        base(wood,.252*t,0,.374,.034,.473,.052,r=.009)
        base(wood,0,.229*t,.374,.492,.034,.052,r=.009)
        rail([(.253*t,-.201,.458),(.266*t,-.192,.574),(.282*t,-.155,.709)],.0188)
        rail([(.24*t,.179,.44),(.229*t,.204,.659),(.178*t,.236,.895)],.021)
    base(wood,0,-.236,.079,.512,.056,.034,r=.009)
    base('oiledbrass',0,-.237,.113,.383,.04,.0018)
    base(wood,0,.234,.189,.499,.022,.031,r=.008)
    base(wood,0,0,.413,.576,.552,.052,r=.012)
    base('mosscloth',0,0,.463,.481,.452,.019,r=.009)
    v=[];f=[]
    for j in range(16):
        t=j/15;yy=.21+.074*t-.027*sin(2*pi*t);zz=.454+.488*t
        width=.083-.024*sin(pi*t)
        v.extend([(u*width,yy+off,zz) for u,off in [(-1,-.011),(1,-.011),(1,.011),(-1,.011)]])
        if j:
            for i in range(4):
                a=(j-1)*4
                f.append([a+i,a+(i+1)%4,a+4+(i+1)%4,a+i+4])
    faces(wood,v,f)
    oval('mahoganybase',0,.28,.85,.048,.008,.046,22,9)
    oval('oiledbrass',0,.274,.85,.03,.006,.027,20,9)
    # A single lathed handrail, continuous through both arms.
    v=[];f=[]
    for j in range(81):
        t=-2.18+4.36*j/80
        c0=(.319*sin(t),.297*cos(t),.816+.137*cos(t))
        for i in range(14):
            a=2*pi*i/14
            v.append((c0[0]+.0233*cos(a)*sin(t),
                      c0[1]+.0217*cos(a)*cos(t)-.00994*sin(a),
                      c0[2]+.00994*cos(a)*cos(t)+.0217*sin(a)))
            if j:
                a0=(j-1)*14
                m=a0+i;k=a0+(i+1)%14
                f.append([m,m+14,k+14,k])
    faces(wood,v,[q[::-1] for q in f])
    for s in [-1,1]:
        rail([(s*.262,-.171,.737),(s*.271,-.236,.719),(s*.306,-.277,.712),(s*.347,-.273,.723)],.0206)

def inkdish(x,y,z):
    # Oval inkstone with an actual rim, depressed reservoir, grinding bed and inkwell.
    for j,(r,h,k,q0) in enumerate([(1,.0,1,.021),(1,.021,.953,.035),(.953,.035,.82,.035),(.82,.035,.78,.023)]):
        v=[];f=[]
        for i in range(39):
            a=i*2*pi/39
            for radius,t in [(r,h),(k,q0)]:
                v.append((x+.122*radius*cos(a),y+.073*radius*sin(a),z+t))
            n=i*2;b=(n+2)%78;f.append([n,b,b+1,n+1])
        faces('duanstone',v,f)
    oval('inkstone',x,y,z+.019,.099,.061,.005,32,6)
    oval('blackink',x+.021,y+.002,z+.0238,.066,.046,.0011,56,8)
    # Honed stone, fine concentric grooves and an interrupted meniscus.
    for scale,r,mat in ((.926,.00083,'graphite'),(.911,.00043,'dimbrass'),(.844,.00069,'graphite')):
        p=lambda a:(x+.122*scale*cos(a),y+.073*scale*sin(a),z+.03491)
        for i in range(56):rod(mat,p(i*pi/28),p((i+1)*pi/28),r,5)
    for i in range(4):
        oval('blackink',x-.044+i*.0042,y-.019+i*.003,z+.02354,.0041,.011,.00038,12,4)

def proofs():
    # Loose seal impressions on a sheet beside the brushwork.
    corners=[(*offset(.215,.061,-.063,u,v),.89532) for u,v in [(-.12,-.118),(.12,-.118),(.12,.118),(-.12,.118)]]
    faces('leaves',corners,[[0,1,2,3]],rectuv((.756,.757,.995,.995)))
