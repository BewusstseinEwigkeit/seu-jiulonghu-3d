"""Reusable plant, street furniture and lighting masters in local metre coordinates."""
from . import model as M
from .model import *
def lathe(m,profile,n=28):
    vs=[(cos(a*2*pi/n)*r,sin(a*2*pi/n)*r,z) for r,z in profile for a in range(n)]
    fs=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(len(profile)-1) for i in range(n)]
    faces(m,vs,fs)
def cycad():
    proto("苏铁")
    lathe('clay',[(.002,.006),(.271,.009),(.283,.029),(.298,.081),(.31,.097),(.377,.431),(.406,.512),(.415,.54),
                 (.441,.57),(.451,.586),(.448,.636),(.402,.644),(.383,.619),(.379,.536)],40)
    for h,w in [(.11,.319),(.493,.406),(.59,.452)]:column('bronze',0,0,h,w,.016,40)
    column('soil',0,0,.562,.394,.034,32)
    lathe('bark',[(.098,.571),(.169,.845),(.136,1.054),(.059,1.127)],12)
    for i in range(31):
        a=i*2.39996;az=1-i/35;length=rng.uniform(.97,1.29)
        verts=[];fs=[]
        def axis(t):
            u=length*t*(.31+.69*az);h=1.03+length*t*(1.11-.327*az)-1.05*(t**2)*az
            return (u*cos(a),u*sin(a),h)
        for j in range(4):rod('pine',axis(j*.25),axis((j+1)*.25),.01-.0016*j,5)
        for j in range(21):
            t=.127+.853*j/21
            for s in [-1,1]:
                x,y,z=axis(t)
                l=.182*math.sin(.22+pi*t*.92)**.66*rng.uniform(.73,1.225)
                end=offset(x,y,a,l*.77,s*l*.836)
                m=len(verts)
                verts.extend([(x,y,z),axis(t+.038),(*offset(x,y,a,l*.395,l*s*.545),z+l*.153),(*end,z-l*.18)])
                fs.extend(([m,m+1,m+2],[m+1,m+3,m+2],[m,m+2,m+3]))
        faces(['darkleaf','leaf4','leaf','leaf3'][i%4],verts,fs)
def city():
    proto("长凳")
    for i in range(5):base("deck",0,-.196+i*.105,.419,2.01,.095,.054,r=.005)
    for i in range(3):part("deck",0,.254+i*.015,.602+i*.103,2.01,.052,.093,-.0,-.138,0,0,.004)
    for x in [-.768,.768]:
        base("graphite",x,0,.018,.109,.478,.061)
        for y in [-.179,.194]:base("graphite",x,y,.068,.071,.069,.367)
        base("graphite",x,0,.359,.09,.524,.063)
        part("graphite",x,.273,.62,.069,.07,.498,0,-.138)
        for y in [-.19,.19]:column("inox",x,y,.466,.014,.009,8)
    proto("步道灯")
    column('base',0,0,0,.24,.224,12);column('anod',0,0,.192,.116,.604,12)
    column('alu',0,0,.746,.068,4.116,12)
    for j in [0,.445,.521]:column('anod',0,0,4.704+j,.233,.089,16)
    column('bulb',0,0,4.716,.189,.534,16)
    for a in span(0,2*pi,6):column('anod',.193*cos(a),.193*sin(a),4.736,.016,.497)
    lathe('anod',[(.383,5.191),(.387,5.245),(.178,5.388),(.025,5.414)],16)
    proto('短柱')
    column('base',0,0,0,.144,.125)
    column('inox',0,0,.109,.113,.754)
    for h in [.627,.686]:column('joint',0,0,h,.115,.032)
    column('mirror',0,0,.858,.116,.024)
    proto("双桶")
    for sign in [-1,1]:
        x=sign*.239
        base("graphite",x,0,.041,.433,.527,.796)
        for k in range(5):
            for y in [-.269,.269]:
                base("deck",x-.166+k*.083,y,.122,.076,.035,.62)
        base('alu',x,0,.788,.456,.548,.066)
        base('void',x,0,.849,.292,.315,.011)
    for k in [-1,1]:base("anod",k*.491,0,0,.059,.586,1.036)
    base("alu",0,0,1.032,1.088,.63,.061)
    for key,n in zip(['石甲','石乙','石丙','石丁','花甲','花乙'],['庭石','景石乙','景石丙','景石丁','长春花','长春花乙']):
        proto(n);M.batch['props']=[key]
    proto('盆栽');M.batch['props']=['盆','蕨']
    column('soil',0,0,.396,.253,.028,38)
    proto('栏杆')
    for h in (.11,.811,1.132):rod('alu',(-1.25,0,h),(1.25,0,h),.036)
    for x in span(-1.25,1.25,13):base('anod',x,0,.107,.035,.038,.716)
    for x in (-1.231,1.231):base("inox",x,0,.0,.069,.074,1.166)
def branch():
    for i in range(4):
        proto("地被"+str(i))
        key=["grass_medium_01_mid_a_LOD2","grass_medium_01_large_b_LOD2","grass_medium_01_tall_c_LOD2","grass_medium_01_small_a_LOD2"][i]
        M.batch['scan']=key
        proto("灌木"+str(i));M.batch['scan']='shrub_02_'+('abcd'[i])+'_LOD2'
        proto("枝条"+str(i));M.batch['scan']='shrub_04_'+('abcd'[i])+'_LOD2'
    for i in range(3):
        proto("花丛"+str(i));M.batch['scan']='shrub_01_'+('fhi'[i])+'_LOD3'
    proto("庭灌");M.batch["scan"]="shrub_02_b_LOD2"
    proto("乔木");M.batch["scan"]="tree_small_02_LOD1"
    proto("园林木");M.batch["scan"]="tree_small_02_park"
    proto("近郊林");M.batch["scan"]="tree_small_02_avenue"
    proto("远林");M.batch["scan"]="tree_small_02_grove"
    proto("林下枯叶")
    for m in ["oak","sage","leaf4","copper"]:
        v=[];f=[]
        for _ in range(21):
            x=rng.uniform(-1.61,1.61);y=rng.uniform(-1.17,1.17);a=rng.random()*pi*2
            size=rng.uniform(.061,.145)
            k=len(v)
            for u,t,z in [(-.51,0,.012),(-.087,-.22,.007),(.46,-.12,.006),(.675,0,.001),(.05,.23,.008),(0,0,.001)]:
                v.append((*offset(x,y,a,u*size,t*size),z))
            for i in range(5):f.append([k+i,k+(i+1)%5,k+5])
        faces(m,v,f)
def run():
    rng.seed(454563)
    cycad();city();branch();hedgerows()


def hedgerows():
    # Each leaf is folded around its central vein, randomised within a growth envelope.
    rnd=random.Random(12567)
    for j in range(3):
        proto('绿篱'+str(j))
        for i in range(5):
            m=['darkleaf','leaf4','leaf3','leaf','sage'][i]
            v=[];f=[]
            for k in range(87):
                a=rnd.uniform(-pi,pi)
                t=rnd.uniform(-.323,.992)
                rad=rnd.uniform(.82,1.04)*math.sqrt(1-t*t)
                w=.637 if j==1 else .564
                x=w*rad*cos(a);y=w*rad*sin(a)
                z=.373+t*(.514+.046*j)+rnd.uniform(-.047,.047)
                u=a+rnd.uniform(-1.37,1.37)
                l=rnd.uniform(.116,.236);p=rnd.uniform(.049,.106)
                tilt=rnd.uniform(-.777,.87)+t*.33
                start=len(v)
                for cx,cy,cz in [(0,0,-.012),(.345,-.41,-.018),(.48,0,.018),(.45,.48,-.016),(.793,-.254,-.027),(.713,.27,-.015),(1.,0,-.034)]:
                    xx,yy=offset(x,y,u,cx*l*cos(tilt),cy*p)
                    v.append((xx,yy,z+l*cx*sin(tilt)+cz))
                for face in [(0,1,2),(0,2,3),(1,4,2),(2,5,3),(2,4,6),(2,6,5)]:
                    f.append([start+a for a in face])
            faces(m,v,f)
        for k in range(13):
            a=k*2.401;rr=rnd.uniform(.223,.431)
            rod('bark',(0,0,.015),(cos(a)*rr,sin(a)*rr,rnd.uniform(.35,.567)),.013,5)
    for j in range(3):
        proto('叶丛'+str(j))
        for m in ['grassblade','sage','leaf3']:
            v=[];f=[]
            for i in range(46):
                x,y=rnd.uniform(-.384,.384),rnd.uniform(-.334,.334)
                u=rnd.uniform(0,pi);h=rnd.uniform(.086,.246);w=rnd.uniform(.009,.022);b=rnd.uniform(-.066,.079)
                k=len(v)
                v.extend([(x,y,.0),(*offset(x,y,u,w),.0),(*offset(x,y,u,.5*w,.34*b),h*.67),(*offset(x,y,u,.78*w,b),h)])
                f.extend([(k,k+1,k+2),(k+2,k+1,k+3)])
            faces(m,v,f)

