"""Learning study and A208. Freestanding cabinets, suspended ceiling and real exhibition prints."""
from .model import *

def fluted(c,x,y,z,w,d,h,skip=6,step=.132):
    base('iron',x,y,z+.128,w,d,.044)
    n=round(w/step)
    for i,u in enumerate(span(x-w/2,x+w/2,n)):
        if i%skip==skip//2:
            base('alu',u,y,z-.007,step*.933,d,.079)
            base('cooltube',u,y,z-.013,step*.775,d-.016,.029)
            for j in span(y-d/2,y+d/2,round(d/1.256)):
                base('ivory',u,j,z-.016,step*.871,.019,.034)
        else:
            base(c,u,y,z,.036,d,.131)
    for t in [-1,1]:
        base('linen',x,y+t*d/2,z-.036,w,.095,.152)
        base('linen',x+t*w/2,y,z-.036,.095,d,.152)
        base('warm',x,y+t*d/2,z+.114,w,.079,h-z-.114)
        base('warm',x+t*w/2,y,z+.114,.079,d,h-z-.114)

def photo_wall():
    # Front in +X. The compositor uses an original sheet of 6 x 4 monochrome studies.
    block('winematte',17.45,6.05,0,.164,4.977,3.466)
    block('winematte',17.45,10.347,0,.164,.86,3.466)
    base('winematte',17.45,9.239,2.323,.164,1.447,1.193)
    base('spun',17.535,6.,.004,.031,4.83,.083)
    for k,y in enumerate([8.448,10.02]):
        block('plaster',17.623,y,.002,.355,.211,2.422,r=.015)
        base('brasslip',17.813,y-.089,.009,.013,.019,2.39)
        base('brasslip',17.813,y+.089,.009,.013,.019,2.39)
    base('plaster',17.623,9.237,2.296,.356,1.786,.313,r=.013)
    base('garnet',17.774,9.234,2.254,.026,1.445,.055)
    for i,c in enumerate('学习书房'):
        label(c,17.823,8.448,2.093-.232*i,.157,.182,pi/2,2)
    base('plaster',17.341,9.231,2.313,.076,1.743,.275)
    label('学 习 书 房',17.299,9.233,2.458,1.196,.184,-pi/2,2)
    for y in [8.612,9.864]:
        base('brasslip',17.457,y,.009,.228,.026,2.323)
    # Stepped groups, actual air gap behind the panels and recessed red separators.
    for k,(y0,n,low,rows,year) in enumerate([(3.754,3,.787,4,'1978'),(4.926,2,.773,3,'1949'),(5.748,3,1.029,3,'1921'),(6.959,3,.741,4,'1902')]):
        w=.34;dx=.355;h=.327
        base('sepia',17.558,y0+dx*(n-1)*.5,low-.026,.049,n*dx+.037,h*rows+.047,r=.021)
        for j in range(n):
            for row in range(rows):
                y=y0+j*dx;z=low+row*h
                if row==1 and j==0 or row==0 and j==n-1:
                    base('garnet',17.586,y,z,.013,w,h-.015)
                    if row==1:label(year,17.596,y,z+.15,.293,.093,pi*.5,0)
                    else:
                        for q in range(5):
                            base('brasslip',17.598,y-.024,z+.061+.027*q,.006,.261-.023*(q%3),.004)
                    continue
                idx=(row*3+j+k*7)%24
                if row+2==rows and j==1:idx=[4,11,6,1][k]
                a=idx%6/6+.002;b=a+.1626
                d=1-(idx//6)/4-.004;c=d-.242
                lo=y-w/2;hi=y+w/2
                base('backboard',17.587,y,z,.013,w,h-.014)
                faces('memory',[(17.597,lo,z),(17.597,hi,z),(17.597,hi,z+h-.014),(17.597,lo,z+h-.014)],
                      [[0,1,2,3]],[[a,c],[b,c],[b,d],[a,d]])

def bookcase(number,low):
    proto('学习书柜'+str(number))
    gen=random.Random(2013+number)
    w=1.026;depth=.367;n=2 if low else 5
    h=.486+.344*n
    base('iron',0,0,.003,w-.026,depth-.042,.079)
    base('oxidedark',0,0,.06,w-.004,depth,.42)
    for s in [-1,1]:
        base('graphite',s*.255,-.188,.076,.497,.03,.385,r=.004)
        base('spun',s*.051,-.212,.313,.01,.014,.066)
        base('walnut',s*(w/2-.01),0,.47,.019,depth,h-.469)
    base('bistre',0,.145,.464,w,.068,h-.458)
    for i in range(n+1):
        z=.471+.344*i
        base('oak',0,0,z,w,depth+.04,.036,r=.004)
        if i==n:break
        base('warm',0,.111,z+.035,w-.027,.017,.31)
        x=-w/2+.04
        end=.47-gen.choice([.0,.044,.191,.282])
        family=gen.choice(['book0','book8','paper','book3','white'])
        while x+.035<end:
            d=gen.uniform(.169,.204);k=gen.uniform(.028,.061)
            h1=gen.choice([.257,.265,.271,.276,.233,.267,.283])
            col=family if gen.random()<.625 else gen.choice(['paper','book0','book8','book6','book4','book10','book11','book3','greybook'])
            v=gen.uniform(-.063,-.041)
            base(col,x+k/2,v,z+.037,k-.0018,d,h1)
            label(str(gen.randrange(28)),x+k/2,v-d*.5-.0013,z+.035+.5*h1,k-.0023,h1*.94,0,3 if col in ['book4','greybook'] else 4)
            x+=k


def display_table():
    x,y=22.22,6.631
    solid(x,y,.007,1.074,3.866,1.119)
    for t in (-1,1):
        part('oxidedark',x,y+t*1.426,.394,1.042,.104,.849,0,t*.391,r=.012)
        base('iron',x,y+t*1.581,.004,1.002,.121,.045,r=.008)
    base('iron',x,y,.709,.876,3.68,.073)
    base('oxidedark',x,y,.711,1.085,3.811,.041,r=.013)
    base('oxidedark',x,y,.771,1.098,3.839,.064,r=.011)
    base('brasslip',x,y,.789,1.101,3.844,.004)
    for sign in (-1,1):
        base('satin',x+sign*.217,y+1.223,.003,.157,.176,.008)
        base('iron',x+sign*.217,y+1.223,.011,.061,.072,.005)
    for i,t in enumerate(span(y-1.773,y+1.773,12)):
        for s in (-1,1):
            a=pi/2*s
            def at(f):return x+f*s
            part('optiglass',at(.071),t,.949,.251,.012,.315,a,-.294)
            base('optiglass',at(.131),t,.837,.251,.182,.011,a,r=.003)
            part('paper',at(.106),t,.963,.215,.042,.242,a,-.294)
            for r in (-1,1):
                part(('redprint','crimson','cinnabar','redprint')[i%4],at(.106+.024*r),t,.963+.007*r,.219,.006,.248,a,-.294,r=.002)
            part('crimson',at(.107),t-.107*s,.963,.014,.052,.248,a,-.294,r=.004)
            part('goldink',at(.111),t,1.044,.184,.003,.005,a,-.294)
            part('goldink',at(.144),t,.936,.168,.003,.004,a,-.294)
            title='书谱 江南 文脉 京华 艺文 山水 拾遗 学记 印象 诗选 画论 史话'.split()[i]
            label('  '.join(title),at(.12715),t,.9914,.144,.041,a,1,-.294)
            label('东 南 大 学',at(.1571),t,.892,.105,.015,a,1,-.294)
            base('parchment' if i%5==0 else 'paper',at(.351),t,.836,.21,.124,.004,a)
            label('《 '+title+' 》',at(.324),t,.8411,.128,.026,a,2,-pi/2)
            label('东南大学图书馆',at(.366),t,.8411,.125,.016,a,2,-pi/2)
            base('brasslip',at(.39),t,.84,.13,.002,.0014,a)

def study():
    for n in range(5):bookcase(n,n==4)
    group('22 馆舍/A201 学习书房')
    photo_wall()
    base('linen',21.31,10.736,0,7.755,.069,3.471)
    base('spun',21.31,10.782,.009,7.755,.046,.121)
    base('oak',20.567,10.843,1.328,4.742,.146,.618)
    label('学 习 书 房',20.567,10.932,1.631,2.717,.331,pi,2)
    block('iron',21.324,10.648,0,7.756,.159,3.451)
    block('iron',26.335,10.648,0,.637,.159,3.451)
    base('iron',25.609,10.648,2.441,1.52,.159,.971)
    block('warm',26.581,7.137,0,.178,7.151,3.466)
    base('alabaster',22.012,7.082,.003,9.136,7.235,.017)
    fluted('paint',22.034,7.137,3.013,9.049,7.064,4.511,8,.156)
    for i in range(7):
        x=17.723+(i+.5)*1.027
        put('学习书柜'+str((i*7+1)%4),x,10.361,.018)
        solid(x,10.361,.0,1.028,.411,2.251)
    for i in range(6):
        put('学习书柜4',26.282,4.298+i*1.031,.018,-pi/2)
    solid(26.282,6.839,0,.441,6.211,1.278)
    for x in (24.99,26.174):
        block('travertine',x,10.322,.016,.436,.512,3.15)
        base('spun',x,10.053,2.324,.114,.078,.256,r=.008)
        base('filament',x,10.045,2.57,.099,.057,.031)
    base('plaster',25.57,10.308,2.321,.821,.525,.334)
    label("A 201",25.57,10.038,2.484,.539,.144,0,2)
    base('teal',26.68,6.75,1.287,.053,2.836,.536)
    label('A201    数字学术中心',26.711,6.75,1.573,2.459,.201,pi/2,0)
    display_table()


def open_stacks():
    """The A208 passage is kept clear between the two banks and up to the window desk."""
    from .rooms import desk
    # Clone only prototype definitions. Both the browser and Blender share all placements.
    from copy import deepcopy
    for n in [0,1]:
        q0=deepcopy(world['lib']['密架'+str(n)])
        for p in q0['parts']:
            if p[0] in ('oak','linen','paint','anod'):p[0]='eggshell'
        world['lib']['密架白'+str(n)]=q0
    group('22 馆舍/A208 开架阅览与窗座')
    gen=random.Random(208)
    base('alabaster',36.776,83.085,.004,38.521,19.556,.012)
    for x in [20.378,23.816,27.277,30.786,34.197,37.546,41.041,44.495,47.952,51.383,54.775]:
        desk(x,89.968,.017,2)
    def cap(x,y,t,name):
        base('maple',x,y,.056,.594,.063,2.142,r=.009)
        base('oak',x,y-.032*t,.054,.528,.021,2.031)
        base('alu',x,y+.052*t,1.571,.478,.045,.239,r=.007)
        base('white',x,y+.079*t,1.592,.456,.014,.2)
        base('campusblue',x,y+.088*t,1.591,.459,.016,.048)
        label(name,x,y+.098*t,1.714,.346,.093,pi if t>0 else 0,2)
    for k,x in enumerate([19.581,21.753,23.685,25.761,27.888,30.027,32.16,34.403,36.535,
                          38.535,40.661,42.691,44.703,46.818,48.911,51.121,53.273,55.488]):
        for row,(left,right) in enumerate(((74.583,79.952),(82.593,87.961))):
            for u in [left+1.347,right-1.347]:
                put('密架白'+str(gen.randint(0,1)),x,u,.022,pi*.5)
            solid(x,(left+right)*.5,.005,.655,right-left+.131,2.197)
            for direction,v in [(-1,left-.029),(1,right+.029)]:
                cap(x,v,direction,'I  '+str(201+17*row+k)+'   /   '+str(218+17*row+k))
    # Diffuse luminaires above the reading aisles, with short cable drops and bonded seams.
    for x in [20.711,24.717,28.95,33.136,37.535,41.69,45.738,49.976,54.283]:
        for y in [76.113,79.976,83.839,87.702,91.565]:
            base('plaster',x,y,3.537,1.433,.388,.076,r=.014)
            base('diffuser',x,y,3.528,1.368,.328,.015)
            for s in [-1,1]:column('satin',x+s*.576,y,3.604,.011,.55,7)
    base('paint',36.776,83.079,4.15,38.55,19.541,.063)
    for t in [-1,1]:
        base('warm',36.776,83.079+t*9.703,4.214,38.55,.107,.327)
    for i in [20.66,37.51,54.276]:
        put('盆栽',i,91.997,.021,.3,.661)

