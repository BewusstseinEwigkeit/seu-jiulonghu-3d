"""A204, following the second-floor meeting room in SEU News, May 2024."""
from .model import *
from . import furnish

X=68.204
def equipment():
    proto('会议席')
    # Walnut reading pad, a bent microphone, a small porcelain cup and writing paper.
    base('darklac',0,.005,.802,.582,.394,.009,r=.004)
    for j in range(4):
        base('paper',-.054,.0,.811+.0009*j,.297,.21,.0008,.012*j,r=.0003)
    for i in range(12):
        base('inkgray',-.062,.06-i*.009,.8154,.218-.012*(i%3),.0009,.0006,.041)
    rod('iron',(.149,-.097,.823),(.166,.061,.823),.005,10)
    rod('brasslip',(.166,.061,.823),(.167,.071,.823),.005,10)
    base('ebonite',-.25,-.243,.805,.124,.189,.032,r=.015)
    base('graphite',-.25,-.187,.831,.096,.049,.017,r=.006)
    for u in (-1,1):base('inlay',-.25+u*.025,-.187,.848,.017,.021,.002,r=.001)
    path=[(-.25,-.28,.836),(-.25,-.28,.931),(-.247,-.267,.982),(-.235,-.213,1.023),(-.224,-.13,1.062),(-.212,-.067,1.082)]
    for a,b in zip(path,path[1:]):rod('iron',a,b,.0056,8)
    rod('redlamp',path[-1],(-.21,-.056,1.086),.009,8)
    rod('charcoalcloth',(-.21,-.056,1.086),(-.196,.002,1.104),.0136,10)
    column('eggwhite',.308,.112,.803,.058,.012,20)
    column('eggwhite',.308,.112,.813,.041,.095,20)
    column('blacktea',.308,.112,.908,.037,.0008,20)
    for i in range(10):
        def loop(a):return (.35+.028*cos(a),.112,.859+.031*sin(a))
        rod('eggwhite',loop(i*pi/10-pi/2),loop((i+1)*pi/10-pi/2),.0046,7)
    part('rosecard',.019,-.244,.844,.204,.004,.096,0,-.43)
    part('rosecard',.019,-.285,.844,.204,.004,.096,0,.43)
    base('iron',.019,-.265,.801,.213,.087,.006)
    proto('会议椅')
    for x in [-.246,.246]:
        for s in [-1,1]:
            z=.022
            rod('oxidedark',(x,s*.252,z),(x,s*.214,.469),.021)
        rod('redwood',(x,-.173,.439),(x,-.173,.657),.022)
        base('redwood',x,.011,.628,.057,.456,.042,r=.016)
        rod('oxidedark',(x,.219,.436),(x,.291,1.035),.019)
    base('darklac',.0,.0,.389,.532,.511,.074,r=.03)
    base('ebonite',.0,.0,.457,.508,.507,.068,r=.027)
    part('darklac',0,.261,.787,.513,.112,.506,0,-.118,r=.039)
    for i in [-1,0,1]:
        part('ebonite',0,.193+.019*i,.791+i*.15,.461,.078,.149,0,-.118,r=.021)
    proto('会议灯盘')
    column('oiledbrass',0,0,-.094,.783,.094,48)
    column('diffuser',0,0,-.115,.763,.038,48)
    column('tube',0,0,-.122,.711,.024,48)

def flag(x,y,z,a):
    column('oiledbrass',x,y,z,.161,.046,24)
    column('brasslip',x,y,z+.046,.113,.056,20)
    column('oiledbrass',x,y,z+.088,.0167,2.735,12)
    oval('gold',x,y,z+2.836,.041,.041,.063)
    # Cloth hung from the pole. The folds and gold stars follow the same surface.
    def drape(u,v,lift=0):
        dx=.018+.518*u+.091*u*v
        dy=.14*u*sin(14*u+.46*v)+.046*sin(11*u-1.686*v)*v-lift
        return (*offset(x,y,a,dx,dy),z+2.76-.957*v-1.196*u**1.23-.053*sin(18*u+.6*v)*u)
    v=[drape(i/37,j/9) for i in range(38) for j in range(10)]
    faces('silkred',v,[[j,j+1,j+11,j+10] for i in range(37) for j in range(i*10,i*10+9)])
    for u,v,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        angle=pi/2 if u==5 else atan2(v-5,5-u)
        vv=[drape(u/30,v/20,.009)]
        for j in range(10):
            d=r*(.382 if j%2 else 1)
            vv.append(drape((u+d*cos(angle+j*pi/5))/30,(v-d*sin(angle+j*pi/5))/20,.012))
        faces('gold',vv,[[0,j+1,1+(j+1)%10] for j in range(10)])

def run():
    from .rooms import desk
    equipment()
    group('22 馆舍/A204 会议室')
    bottom,top=39.431,56.411
    L,R=X-3.574,X+3.593
    for s,y in [(-1,bottom),(1,top)]:
        block('consolewood',X,y,0,7.283,.192,4.417)
        for j in range(15):
            base('joint',X+(j-7)*.478,y-s*.099,0,.006,.011,3.385)
        base('rosewood',X,y-.138*s,0,7.146,.083,.14)
    for x,s,y in [(L,-1,41.06),(R,1,53.99)]:
        for lo,hi in [(bottom,y-.799),(y+.799,top)]:
            center=(hi+lo)/2
            if s>0 and lo==bottom:
                for i in range(6):
                    m=lo+(hi-lo)*(i+.5)/6
                    base('glacier',x,m,.041,.145,(hi-lo)/6,3.161)
                    base('satin',x-.083,m,.056,.035,.071,3.159)
                for z in [.036,.996,2.612,3.151]:base('alu',x-.076,center,z,.086,hi-lo,.073)
                base('linen',x,center,3.197,.159,hi-lo,1.331)
                solid(x,center,0,.164,hi-lo,4.491)
            else:block('charcoalcloth' if s==-1 else 'warm',x,center,0,.163,hi-lo,4.495)
            base('anod',x-.094*s,center,0,.044,hi-lo,.113)
        base('redwood',x,y,2.434,.239,1.641,.16)
        base('linen',x,y,2.594,.177,1.641,1.859)
        for u in [-1,1]:
            base('redwood',x,y+u*.798,0,.241,.08,2.479)
        base('pine',x+.112*s,y,2.593,1.573,.083,.268,pi*.5)
        label('A204   会 议 室',x+.17*s,y,2.729,1.371,.155,s*pi*.5)
    # Lit square shelves and dark acoustic side walls, as visible from the short end.
    for j in range(4):
        y=52.547+j*.69
        for k in range(4):
            z=.523+.596*k
            base('backlamp',L+.127,y,z,.164,.656,.568)
            if (j+k)%3==1:
                for i in range(4):base('oxblood' if i==1 else 'eggshell',L+.231,y-.159+i*.052,z+.01,.162,.047,.281+i*.022)
            else:
                column('brasslip',L+.287,y,z+.016,.087,.052)
                oval('carvedjade',L+.282,y,z+.168,.106,.118,.146)
        for z in [.493,1.087,1.683,2.279,2.875]:base('maple',L+.221,y,z,.36,.694,.041)
        base('oak',L+.221,y-.344,.491,.362,.034,2.406)
        base('consolewood',L+.192,y,.0,.302,.698,.511)
    for s in [-1,1]:
        for y in [43.04,51.629,55.032]:
            x=X+s*3.36
            part('ebonite',x,y,2.883,.319,.36,.527,0,0,-.183*s,r=.036)
            for h in [2.811,3.004]:
                rod('iron',(x-.159*s,y,h),(x-.178*s,y,h),.097 if h<2.9 else .053,16)
    base('ebonite',X,56.21,.947,3.622,.181,2.014,r=.026)
    base('screenred',X,56.103,1.008,3.514,.029,1.892)
    base('brasslip',X,56.083,1.56,2.86,.007,.017)
    label('东 南 大 学 图 书 馆',X,56.075,2.289,1.417,.139,0,1)
    label('文 献 资 源 建 设 研 讨 会',X,56.067,1.954,2.481,.203,0,1)
    for s in [-1,1]:
        flag(X+2.381*s,55.668,.0,.216 if s<0 else pi-.216)
        base('redwood',X+s*1.198,48.155,.718,.932,10.566,.086,r=.013)
        base('mahogany',X+s*.792,48.155,.165,.115,10.528,.557)
        base('brasslip',X+s*.808,48.155,.797,.007,10.325,.009)
        for y in [43.355,46.557,49.753,52.955]:
            base('redwood',X+s*1.252,y,.038,.755,.129,.712)
        for j in range(10):
            y=43.743+j*.985
            put('会议席',X+s*1.221,y,0,-s*pi/2)
            put('会议椅',X+s*(1.889+.043*cos(7.3*j+s)),y,0,-s*pi/2+.069*sin(1.8*j))
        solid(X+s*1.884,48.16,0,.646,9.601,1.069)
        for y in [43.72,44.438,45.156,45.874,46.592,47.31,48.028,48.746,49.464,50.182,50.9,51.618,52.336]:
            put('会议椅',X+3.134*s,y,0,s*pi/2,.898)
        solid(X+3.134*s,48.022,0,.61,9.261,1.139)
    base('consolewood',X,48.16,.574,1.523,9.692,.092)
    for s in [-1,1]:
        y=48.155+s*4.844
        base('redwood',X,y,.721,1.479,.866,.079)
        base('rosewood',X,y,.108,1.254,.083,.639)
    solid(X,48.155,0,3.353,10.587,.818)
    base('plaster',X,47.884,3.348,7.188,16.819,.223)
    base('consolewood',X,47.884,3.319,1.724,16.511,.041)
    for k in range(8):
        y=40.793+k*2.039
        put('会议灯盘',X,y,3.328)
        for s in [-1,1]:
            column('anod',X+s*2.451,y,3.331,.114,.028,16)
            column('cooltube',X+s*2.451,y,3.321,.077,.016,16)
    base('theatrecarpet',X,47.893,.0,7.059,16.727,.01)
    group('22 馆舍/东配楼后厅')
    for y in (36.58,43.06,53.5,59.98):
        for x in (75.015,82.29,89.716):desk(x,y,0,1)
    for x,y in [(73.179,40.74),(84.029,58.103),(91.412,53.96)]:
        put('阅览沙发',x,y,0,pi*.5)
        solid(x,y,0,1.024,2.044,.887)

