"""North hall sound equipment. Independent closed booth shell, furniture and 88-key piano."""
from .model import *

def headphone(x,y,z,size=1.,red=False):
    def p(a):
        return (x+size*.101*cos(a),y+.006*sin(a),z+.087*size*sin(a))
    for j in range(15):
        a=(j-2)*pi/11
        rod('silkred' if red else 'graphite' if j<3 or j>11 else 'ebonite',p(a),p(a+pi/11),size*.011,8)
    for u in [-1,1]:
        q=x+.083*size*u
        rod('iron',(q-.021*size,y,z-.05*size),(q+.021*size,y,z-.05*size),.044*size,14)
        rod('rubber',(q-.027*size*u,y,z-.05*size),(q-.012*size*u,y,z-.05*size),.048*size,16)
    def wire(t):
        if red:return (x-.083*size+.105*sin(2*pi*t),y-.088*t+.047*sin(2*pi*t),z-.034-.391*sin(pi*t)**.81+.027*t)
        return (x-.09*size+.077*size*sin(1.83*t),y+.038*size*t*t,z-size*(.082+.33*sin(pi*t)+.034*t))
    for i in range(22):rod('silkred' if red else 'ebonite',wire(i/22),wire((i+1)/22),.0027*size,5)

def booth():
    proto('朗读亭')
    floor=Polygon([(-.757,-.472),(-.534,-.677),(.534,-.677),(.757,-.472),(.757,.593),(-.757,.593)])
    paving('ebonite',floor,.104,.099);paving('ebonite',floor,2.617,.077)
    paving('carpet',floor.buffer(-.069),.114,.014)
    for s in [-1,1]:
        base('black',s*.723,.061,.108,.061,1.054,2.478)
        base('graphite',s*.723,.056,.099,.042,1.049,2.441)
        base('pine',s*.679,.111,.158,.026,.819,2.244)
        for u in [.557,-.473]:
            base('ebonite',s*.724,u,.111,.067,.069,2.498,r=.012)
        start=(s*.73,-.489);end=(s*.531,-.672)
        line('dark',start,end,.105,.017,2.153)
        line('iron',start,end,2.248,.086,.333)
        line('graphite',start,end,.739,.043,.041)
        for a,b in [(s*.733,-.472),(s*.527,-.658)]:base('ebonite',a,b,.097,.052,.064,2.496,r=.01)
        rod('brasslip',(s*.652,-.603,2.415),(s*.682,-.635,2.415),.075,20)
        rod('filament',(s*.682,-.635,2.415),(s*.691,-.646,2.415),.061,20)
        # Front door seals, hinges, glass fasteners and small ceiling lamps.
        base('black',s*.477,-.668,.127,.034,.04,2.136)
        for h in [.221,.617,1.431,2.11]:rod('bronze',(s*.478,-.692,h),(s*.478,-.701,h),.008,9)
        column('tube',s*.336,-.218,2.533,.06,.013,16)
    base('iron',0,.53,.103,1.425,.092,2.453)
    base('walnut',0,.477,.726,1.311,.044,1.442)
    base('ebonite',0,-.66,2.231,1.076,.064,.365)
    base('black',0,-.697,2.276,.958,.017,.271,r=.011)
    label('博 看 朗 读 亭',0,-.708,2.415,.782,.14,0,1)
    base('glassbooth',0,-.656,.131,.913,.014,2.081)
    base('ebonite',0,-.662,.101,.954,.042,.045)
    base('ebonite',0,-.671,2.185,.956,.059,.061)
    base('satin',-.128,-.694,2.188,.214,.059,.048)
    rod('satin',(-.207,-.719,2.21),(.055,-.731,2.267),.009)
    for h in [.87,1.339]:rod('spun',(.376,-.65,h),(.376,-.756,h),.024,10)
    column('inox',.376,-.768,.848,.017,.524,13)
    base('oak',0,.267,.939,1.322,.438,.049,r=.012)
    base('ebonite',0,.433,1.263,.926,.041,.561,r=.013)
    base('display',0,.407,1.296,.857,.019,.493)
    label('阅 读 之 声',0,.395,1.558,.512,.079,0,2)
    base('cherry',0,.443,1.857,1.222,.044,.182)
    label('东南大学图书馆',0,.415,1.944,.713,.084,0,1)
    part('anod',.0,.232,1.083,.497,.061,.287,0,-.431)
    part('deepblue',.0,.201,1.093,.466,.024,.254,0,-.431)
    rod('anod',(-.526,.243,.976),(-.347,.174,1.296),.012)
    rod('anod',(-.347,.174,1.296),(-.185,.072,1.31),.012)
    rod('rubber',(-.198,.077,1.362),(-.193,.054,1.231),.044,14)
    rod('graphite',(-.201,.004,1.291),(-.205,-.019,1.291),.065,16)
    headphone(.411,.191,1.231)
    column('anod',0,-.219,.117,.259,.036,22)
    column('spun',0,-.219,.152,.038,.424,12)
    column('ebonite',0,-.219,.567,.229,.089,24)
    for s in (-1,1):rod('spun',(s*.136,-.31,.513),(s*.174,-.419,.883),.013)
    base('black',0,-.404,.717,.368,.097,.224,r=.047)

def piano():
    proto('静音钢琴')
    black='lacquer'
    base(black,0,.147,.079,1.548,.286,1.166,r=.017)
    base(black,0,-.003,.696,1.56,.178,.554,r=.013)
    base(black,0,.088,1.231,1.581,.457,.037,r=.012)
    base('iron',0,-.093,.788,1.477,.039,.031)
    base('brasslip',0,-.117,.801,1.387,.003,.003)
    label('PIANO',0,-.103,.889,.139,.022,0,1)
    base('ebonite',0,-.153,.643,1.541,.359,.064,r=.019)
    base('brasslip',0,-.329,.686,1.467,.019,.006)
    for s in (-1,1):
        base(black,.725*s,-.125,.702,.089,.421,.067,r=.012)
        base(black,.711*s,-.188,.062,.063,.154,.591,r=.01)
        base(black,.711*s,-.022,.053,.106,.501,.097,r=.008)
        base('gold',.711*s,-.249,.01,.065,.063,.061)
        rod('iron',(.677*s,-.242,.035),(.738*s,-.242,.035),.034,8)
    base(black,0,.021,.041,1.469,.191,.123)
    for j in [-1,0,1]:
        base('brasslip',j*.062,-.109,.046,.031,.134,.022,r=.003)
    # A0 up to C8. The long and short key groups are not a repeating texture.
    step=1.29/52
    for j in range(52):
        x=(j-25.5)*step
        base('eggshell',x,-.213,.711,step-.0008,.182,.033)
        if j<51 and (j-2)%7 not in (2,6):
            base('ebonite',x+.5*step,-.181,.744,.0135,.112,.024,r=.002)
    base('cherry',0,-.126,.736,1.326,.009,.013)
    base('graphite',.424,-.263,.581,.362,.151,.066)
    for j in range(11):
        base('satin',.294+.026*j,-.344,.595,.011,.013,.013)
    rod('anod',(.689,-.207,.567),(.689,-.351,.566),.013)
    headphone(.679,-.322,.478,.93,True)
    base('ebonite',0,-.693,.428,.564,.327,.064,r=.019)
    base('black',0,-.693,.371,.528,.277,.071)
    for x in [-.231,.231]:
        for y in [-.802,-.585]:base(black,x,y,.007,.038,.043,.371,r=.005)

def ornament():
    # Small paired textile souvenirs like the red ones above the instruments.
    proto('红绒摆件')
    oval('luck',0,.003,.091,.078,.058,.095)
    oval('silkred',0,.004,.195,.109,.083,.084,16)
    oval('eggshell',0,-.061,.157,.067,.036,.028)
    oval('luck',0,-.091,.185,.031,.022,.021)
    for s in [-1,1]:
        oval('silkred',.066*s,-.021,.036,.036,.053,.033)
        oval('luck',.077*s,.009,.255,.039,.023,.041)
        oval('silk',.078*s,-.011,.255,.022,.008,.029)
        oval('silkred',.063*s,-.074,.216,.046,.026,.052)
        oval('silk',.059*s,-.09,.215,.035,.021,.038)
        oval('ebonite',.055*s,-.105,.215,.023,.011,.028)
        oval('snowpaint',.059*s,-.115,.224,.009,.004,.009,8,5)
        rod('silkred',(.039*s,-.045,.107),(.082*s,-.052,.089),.021)
        for j in range(6):
            a=.49*j
            oval('silk',s*(.057-.037*cos(a)),-.092,.212+.046*sin(a),.011,.014,.012,7,4)
    oval('brasslip',0,-.069,.094,.024,.01,.024)

def position():
    booth();piano();ornament()
    group('21 馆舍/北厅声艺空间')
    for x in [-8.577,-10.166]:
        put('朗读亭',x,85.871,G)
        solid(x,85.871,G,1.531,1.432,2.616)
    block('alabaster',9.71,86.216,G,5.832,.26,3.231)
    base('spun',9.709,86.053,G+.003,5.857,.096,.126)
    for x,a in [(7.94,-.28),(8.185,.097),(10.169,-.154),(11.122,.072)]:
        put('红绒摆件',x,85.691,G+1.268,a,.879)
    for x in [8.431,10.743]:
        put('静音钢琴',x,85.731,G)
        solid(x,85.728,G,1.589,.711,1.289)
        solid(x,85.054,G,.622,.348,.51)
    base('linen',9.71,86.227,G+3.235,5.847,.26,1.916)
    base('pine',11.964,86.071,G+1.439,.684,.043,.157,r=.009)
    label('静 音 钢 琴',11.964,86.042,G+1.517,.519,.067)
    for i in range(5):base('spun',9.71,86.081,G+.627*i+.149,5.83,.006,.0029)
    for x in [8.431,10.743,-8.577,-10.166]:base('cooltube',x,84.378,G+3.359,1.456,.143,.052)

