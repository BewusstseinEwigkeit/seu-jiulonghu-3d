"""The loose furniture library. Every chair, terminal, shelf, lamp and book has thickness."""
from .model import *
def chair(x,y,a,fabric='blue',arm=False):
    def o(u,v):return offset(x,y,a,u,v)
    for u in [-.217,.217]:
        for r in [-1,1]:
            rod("graphite",(*o(u*.84,r*.177),.456),(*o(u,r*.217),.035),.016,7)
            column("rubber",*o(u,r*.217),.009,.026,.045,8)
        rod("graphite",(*o(u,.167),.391),(*o(u,.242),.766),.016)
        if arm:
            rod("anod",(*o(u,-.101),.463),(*o(u,-.101),.656),.016)
            base("graphite",*o(u,.044),.648,.048,.352,.043,a,r=.012)
    base('graphite',x,y,.397,.465,.439,.046,a,.016)
    base(fabric,x,y,.436,.476,.46,.062,a,.022)
    v=[];f=[]
    for k in range(9):
        u=(k-4)/4
        for b,h in [(0,.578),(-.024,.881),(.022,.883),(.044,.574)]:
            v.append((*o(.228*u,.253+b-.062*u*u+.23*(h-.786)),h-.022*u**4))
        if k:
            for j in range(4):
                i=4*(k-1);f.append([i+j,i+4+j,i+4+(j+1)%4,i+(j+1)%4])
    f.extend([[0,1,2,3],[35,34,33,32]])
    faces(fabric,v,f)
def table(m,w,d):
    base(m,0,0,.733,w,d,.053,r=.014)
    for u in [-1,1]:
        base("paint",u*(w*.5-.135),0,.053,.064,d-.194,.689)
        base("alu",u*(w*.5-.135),0,.047,.128,d-.126,.048)
        for k in [-1,1]:column('graphite',u*(w*.5-.135),k*(d*.5-.142),.009,.045,.049)
    base('alu',0,0,.562,w-.21,.135,.187)
def monitor(x,y,a=0):
    def at(u,v):return offset(x,y,a,u,v)
    base("anod",x,y,.793,.286,.19,.026,a,.008)
    base("anod",x,y,.815,.063,.05,.236,a)
    base("graphite",x,y,.959,.562,.069,.348,a,.007)
    base("darkpane",*at(0,-.037),.982,.522,.012,.308,a)
    base('signal',*at(.236,-.042),.963,.019,.018,.005,a)
    base("graphite",*at(0,-.227),.791,.433,.166,.03,a,.008)
    base("void",*at(.276,-.216),.791,.069,.106,.039,a,.017)
def reading(i):
    proto("书桌"+str(i))
    table("ivory" if i%3!=2 else 'oak',2.13,1.288)
    for k in (-1,1):
        for r in [-1,1]:
            x=k*.501+rng.uniform(-.067,.067);y=r*(.813+rng.uniform(-.081,.138))
            a=pi if r<0 else 0
            chair(x,y,a+rng.uniform(-.19,.193),["blue","fabric","blue","pine","mustard"][i%5],i==3)
            if i==3:monitor(x,r*.163,a+pi)
            elif i!=2 and rng.random()<.49:
                for j in range(rng.randrange(1,4)):
                    yaw=rng.uniform(-.169,.169)
                    base('book'+str(rng.randint(0,11)),x,r*.397,.79+j*.031,.194,.279,.031,yaw)
                    base("paper",x,r*.397,.792+j*.031,.197,.273,.026,yaw)
            if i==4 and rng.random()>.424:
                base('alu',x,r*.422,.793,.345,.237,.019)
                part('alu',x,r*.299,.908,.345,.015,.239,0,r*.263)
                part('darkpane',x,r*.308,.911,.329,.017,.218,0,r*.263)
            if i in [1,4] and rng.random()<.55:
                column('inox',x+.224,r*.447,.791,.037,.205)
                column('graphite',x+.224,r*.447,.996,.039,.024)
    if i!=2:
        base('oak',0,0,.789,1.982,.129,.103)
        for x in [-.867,.867]:
            base("inox",x,0,.88,.036,.046,.393)
        base("alu",0,0,1.271,1.915,.144,.046)
        base("tube",0,0,1.261,1.88,.127,.012)
    if i in [0,1,4]:
        base("linen",0,0,.886,1.97,.023,.256)
def bookshelf(i):
    proto("密架"+str(i))
    w=2.671;d=.583;h=2.147
    skin='oak' if i in (0,1,4) else 'linen'
    base('graphite',0,0,.003,w-.104,d-.073,.122)
    base(skin,0,0,.109,w,.047,h-.117)
    for j in range(4):
        x=-w/2+.027+j*(w-.054)/3
        base(skin,x,0,.069,.051,d,h-.067)
        base("anod",x,0,.096,.018,d+.022,h-.108)
    for j in range(7):base(skin if j in [0,6] else "paint",0,0,.108+j*.333,w,.608,.033)
    for r in [-1,1]:
        base("anod",0,r*.299,2.113,w,.029,.049)
        for j in range(6):
            z=.141+j*.333
            for k in range(3):
                x0=-w/2+.058+k*(w-.054)/3
                x1=x0+.803
                if rng.random()>.735:x1-=rng.uniform(.106,.351)
                x=x0
                family=rng.randrange(12)
                while x+.026<x1:
                    spine=min(rng.uniform(.023,.068),x1-x)
                    size=rng.uniform(.203,.301);deep=rng.uniform(.16,.231)
                    if rng.random()<.197:size=.284
                    mat='book'+str(family if rng.random()<.265 else rng.randrange(12))
                    y=r*(.145+rng.uniform(-.022,.021))
                    base(mat,x+spine*.5,y,z,spine-.0017,deep,size)
                    title=(j*7+k*11+round(173*x)+i*9+(r+1)*7)%28
                    ink=3 if mat in ('book1','book2','book4','book5','book7','book9') else 4
                    label(str(title),x+spine*.5,y+r*(deep*.5+.0023),z+size*.526,spine*.93,size*.919,pi if r>0 else 0,ink)
                    if rng.random()<.741:
                        base('paper',x+spine*.5,y+r*(deep*.5+.001),z+.023,spine-.0038,.003,.031)
                    if rng.random()<.265:
                        base('bronze' if mat in ['book7','book9'] else 'linen',x+spine*.5,y+r*(deep*.5+.001),z+size-.038,spine-.005,.003,.006)
                    x+=spine
    for k in [-1,1]:
        base("teal",k*1.346,0,1.545,.027,.412,.319)
        base('bronze',k*1.361,0,1.679,.008,.338,.007)
        label(['TP 31','TU 24','I  24','G  63'][i],k*1.367,0,1.766,.254,.066,k*pi*.5,1)
        label(['计算技术','建筑设计','中国文学','教育科学'][i],k*1.367,0,1.623,.297,.071,k*pi*.5,0)
def gate():
    proto("门禁")
    base('anod',0,0,.026,.227,1.173,.112,0,.019)
    base('inox',0,0,.074,.188,1.144,1.041,0,.042)
    base("void",0,0,1.096,.199,1.137,.064,0,.015)
    for u in [-.426,.426]:
        base("display",0,u,1.161,.137,.166,.009)
        base('signal',0,u-.139,1.161,.117,.051,.009)
    base("teal",0,-.579,.742,.132,.031,.266)
    base("signal",0,-.598,.901,.064,.012,.018)
    base("signal",0,-.594,.862,.024,.01,.087)
def kiosk():
    proto("借还机")
    base("graphite",0,0,0,.711,.642,.084,r=.02)
    base("paint",0,0,.067,.608,.534,.876,r=.041)
    base("teal",0,0,.917,.713,.723,.08,r=.023)
    base("anod",0,-.099,1.001,.482,.293,.018)
    base("ivory",0,.146,.947,.627,.231,.682,r=.022)
    part("graphite",0,-.012,1.387,.624,.103,.435,0,-.243)
    part("display",0,-.071,1.403,.561,.018,.381,0,-.243)
    for x in (-.164,0,.164):part("teal",x,-.083,1.399,.108,.023,.074,0,-.243)
    base("graphite",0,-.273,.805,.287,.03,.032)
def seats():
    proto("单椅")
    chair(0,0,0,"fabric",True)
    proto("阅览沙发")
    base("graphite",0,0,.056,1.892,.777,.093,r=.025)
    base("bottlecloth",0,0,.119,2.071,.891,.303,r=.051)
    for k in [-1,1]:
        base("mosscloth",k*.958,0,.238,.167,.898,.429,r=.068)
        base("bottlecloth",k*.44,-.097,.412,.857,.687,.117,r=.054)
        part("mosscloth",k*.44,.304,.694,.861,.22,.55,0,-.127,0,0,.074)
    proto("洽谈桌")
    column("graphite",0,0,.035,.379,.042,24)
    column("anod",0,0,.061,.052,.649,12)
    column("beech",0,0,.702,.794,.059,36)
    for a in [0,pi,pi/2,-pi/2]:chair(-sin(a)*1.022,cos(a)*1.022,a,'mustard')
    proto("寄存柜")
    base('graphite',0,0,.014,1.726,.584,1.946)
    for x in span(-.834,.834,4):
        for j in range(4):
            base("linen" if j%2 else 'ivory',x,-.318,.088+j*.457,.409,.053,.448)
            base('graphite',x+.126,-.352,.274+j*.457,.057,.017,.089)
            base('teal',x-.13,-.351,.411+j*.457,.093,.018,.063)
    proto('吊环')
    for i in range(24):
        a=i*pi/12;b=a+pi/12
        for m,z,r in [('alu',.067,.054),('tube',0,.032)]:
            rod(m,(1.32*cos(a),1.32*sin(a),z),(1.32*cos(b),1.32*sin(b),z),r,7)
        if i%8==0:column('anod',1.32*cos(a),1.32*sin(a),.116,.012,.814,6)
def run():
    rng.seed(214926)
    for j in range(5):reading(j)
    for j in range(4):bookshelf(j)
    seats();gate();kiosk()

