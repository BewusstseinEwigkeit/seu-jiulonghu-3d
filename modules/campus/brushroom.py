"""A504 art collection. Original paper inserts, separate from silk mounts and vitrines."""
from .model import *
Z5=14.88

from . import scholar

def deskset():
    proto('书案砚台')
    # A slatted hardwood studio table with turned feet and an open brush rack.
    base('oldoak',0,0,.789,3.166,1.102,.091,r=.011)
    base('mahoganybase',0,0,.635,2.965,.968,.164,r=.009)
    base('oldoak',0,0,.744,3.024,1.017,.033)
    for s in (-1,1):
        for u in [-1,1]:
            base('mahoganybase',s*1.399,u*.437,.004,.122,.121,.692,r=.01)
            base('oldoak',s*1.399,u*.437,.003,.139,.139,.087,r=.009)
            base('oldoak',s*1.399,u*.437,.467,.137,.137,.034,r=.007)
        base('redwood',s*1.399,0,.119,.079,.841,.069)
        base('redwood',.0,s*.392,.456,2.75,.041,.047)
        base('oiledbrass',s*1.313,-.49,.651,.075,.01,.079,r=.009)
    base('damask',0,.0,.881,1.747,.798,.008,r=.004)
    base('cutmat',.11,.023,.889,1.314,.636,.003,-.045)
    scholar.inkdish(-.758,-.167,.889)
    scholar.proofs()
    column('cinnabar',.839,-.228,.891,.055,.038,22)
    column('celadon',.839,-.228,.926,.052,.008,22)
    column('seal',.839,-.228,.934,.044,.003,22)
    for s in [-1,1]:
        base('darklac',s*.259-.883,.366,.883,.071,.175,.035,r=.006)
        column('rosewood',s*.259-.883,.366,.915,.016,.488,12)
    base('redwood',-.883,.366,1.328,.661,.041,.055,r=.012)
    for j in range(7):
        x=-1.086+j*.069
        y=.361
        r=.006+.0015*(j%4)
        h=.213+.017*((j*17)%6)
        rod('oiledbrass',(x,.349,1.344),(x,.32,1.287),.003)
        rod('ebonite',(x,.32,1.287),(x,.32,1.27),r)
        rod(('oakpanel','oakstile','oakbeam','oakpanel')[j%4],(x,.32,1.27),(x,.32,1.27-h),r,12)
        for d in (.015,.02,.026):
            column('blackpear',x,.32,1.27-h+d,r*1.038,.00128,12)
        rod('rosewood',(x,.32,1.27-h),(x,.32,1.251-h),r*1.16)
        column('oiledbrass',x,.32,1.253-h,r*1.19,.0026,9)
        column('ebonite',x,.32,1.302,.0013,.027,7)
        rt=r*1.11
        pts=[];tri=[]
        for u,(rise,factor) in enumerate([(0.,.82),(.008,1.),(.026,.92),(.047,.46),(.057,.022)]):
            for ni in range(10):
                a=ni*.2*pi
                pts.append((x+rt*factor*cos(a)+rise*.034,.32+rt*factor*sin(a),1.253-h-rise))
                if u:
                    baseN=(u-1)*10;v=baseN+ni;w=baseN+(ni+1)%10
                    tri.append([v,v+10,w+10,w])
        faces('duanstone' if j%3 else 'folded',pts,tri)
    scholar.accessories()

def seals():
    proto('印石玻璃柜')
    base('rosewood',0,0,.02,3.282,.861,.108,r=.012)
    base('redwood',0,0,.128,3.187,.807,.637)
    base('rosewood',0,0,.751,3.347,.925,.068,r=.008)
    base('parchment',0,0,.819,3.232,.841,.028)
    for s in [-1,1]:
        base('optiglass',0,s*.434,.841,3.242,.012,.515)
        base('optiglass',s*1.632,0,.841,.012,.882,.515)
        for u in [-1,1]:base('oiledbrass',u*1.626,s*.434,.808,.017,.017,.567)
        for u in [-1,0,1]:
            base('rosewood',u*1.043,s*.412,.179,.968,.034,.523,r=.016)
            base('redwood',u*1.043,s*.431,.225,.873,.011,.431)
        base('filament',0,s*.41,1.317,3.213,.017,.032)
        base('rosewood',0,s*.436,1.313,3.315,.031,.061)
    base('optiglass',0,0,1.342,3.29,.874,.014)
    for i in range(8):
        x=(i-3.5)*.39
        base('sepiacloth',x,0,.847,.326,.362,.043,r=.009)
        for s in [-1,1]:
            h=.096+.025*((i*13+s)%6);y=.031*s
            p=x+.069*s
            m=['carvedjade','limerock','waxstone','cinnabar','olive'][(i+s)%5]
            base(m,p,y,.89,.092,.086,h,.163*s,r=.009)
            base('oiledbrass',p,y,.918,.093,.087,.007,.163*s)
            if i%3:oval(m,p,y,.889+h,.041,.042,.033,9,5)
        base('paper',x,-.294,.848,.161,.069,.009)
        for j in range(4):base('inkgray',x,-.28-j*.01,.857,.101,.003,.001)
        base('seal',x,.272,.851,.067,.071,.006)
        base('paper',x,.272,.848,.098,.097,.003)

def painting(i,x):
    z=Z5+1.793;y=13.571
    w=.573;h=2.183
    base('rosewood',x,y-.066,z-1.387,1.069,.098,2.777,r=.008)
    base('carvedjade' if i%2==0 else 'sepiacloth',x,y-.013,z-1.327,.957,.022,2.657)
    base('silk',x,y+.007,z-1.194,.736,.022,2.372)
    base('oiledbrass',x,y+.02,z-h*.5-.022,w+.041,.006,h+.042)
    a=i/6+.0047;b=(i+1)/6-.0048
    v=[(x+u*w,y+.029,z+t*h) for u,t in ((.5,-.5),(-.5,-.5),(-.5,.5),(.5,.5))]
    faces('inkpaper',v,[[0,1,2,3]],[[a,.019],[b,.019],[b,.982],[a,.982]])
    for s in [-1,1]:
        u=x+s*.46
        base('pine',u,y+.01,z-1.296,.023,.018,2.59)
        rod('mahogany',(x-.473,y+.036,z+s*1.26),(x+.473,y+.036,z+s*1.26),.017,10)
        rod('oiledbrass',(x+s*.443,y+.036,z-1.26),(x+s*.502,y+.036,z-1.26),.026,12)
    # Narrow identification strip; unsigned interpretive display.
    base('paper',x+.719,y-.103,z-.482,.228,.014,.112)
    for j in range(3):base('inkgray',x+.719,y-.094,z-.41-j*.014,.168,.006,.004)
    world.setdefault('spots',[]).append([[x,14.954,Z5+3.36],[x,y+.051,z]])
    rod('iron',(x,15.027,Z5+3.619),(x,15.027,Z5+3.506),.019)
    rod('ebonite',(x,15.027,Z5+3.508),(x,14.93,Z5+3.348),.058,14)
    rod('diffuser',(x,14.93,Z5+3.348),(x,14.923,Z5+3.336),.044,14)


def run():
    deskset();seals();scholar.armchair();mounts.soil()
    from .rooms import separator,desk,stacks
    z=Z5
    group('25 馆舍/A504 饭牛草堂')
    separator(17.37,18.538,z,pi*.5,10.379,4.975,'A504   饭牛草堂',3.285)
    base('oldwalnut',17.526,18.538,z+2.828,.049,3.306,.586)
    base('mahoganybase',17.562,18.538,z+2.828,.041,3.321,.047)
    block('warm',30.924,13.376,z,27.046,.172,4.562)
    block('parchment',44.401,18.56,z,.197,10.439,4.522)
    base('plaster',30.887,18.582,z+3.717,27.118,10.343,.224)
    base('mahogany',30.914,13.481,z,27.018,.103,.149)
    base('linen',30.91,13.475,z+.149,27.016,.042,3.41)
    base('rosewood',30.897,13.459,z+3.45,27.084,.176,.211)
    for y in [15.027,20.218]:
        base('iron',30.871,y,z+3.608,26.902,.033,.113)
    for x in [19.664,24.75,33.18,41.61,43.437]:
        for y in [16.281,19.011,22.634]:
            column('anod',x,y,z+3.683,.101,.035,16)
            column('diffuser',x,y,z+3.669,.083,.016,16)
    for j in range(6):painting(j,36.962+1.272*j)
    gallery()
    group('25 馆舍/A504 饭牛草堂')
    for x in [24.75,33.18,41.61]:
        base('redwood',x,21.67,z,.759,.771,3.706)
        base('mahogany',x,21.67,z+.124,.809,.827,.082)
        base('mahogany',x,21.67,z+3.277,.807,.827,.135)
        for u in [-1,1]:base('brasslip',x+.287*u,21.28,z+.427,.009,.019,2.587)
    for x in [28.448,37.187]:
        put('印石玻璃柜',x,21.189,z)
        solid(x,21.189,z,3.393,.946,1.376)
    # An openwork threshold, not a fixed backdrop. Both sides carry the name plaque.
    block('rosewood',20.361,18.589,z,.379,3.274,.258)
    for i in range(-11,12):
        y=18.589+i*.139
        base('redwood',20.361,y,z+.254,.137,.063,3.351)
        if abs(i)>9:base('brasslip',20.287,y,z+.412,.019,.055,2.993)
    base('rosewood',20.361,18.589,z+3.526,.279,3.265,.195)
    solid(20.361,18.589,z,.383,3.281,3.639)
    for s in [-1,1]:
        x=20.361+s*.114
        base('brasslip',x,18.595,z+1.111,.086,2.494,.969)
        base('mahogany',x+s*.042,18.595,z+1.138,.037,2.449,.917)
        label('饭 牛 草 堂',x+s*.074,18.595,z+1.704,1.788,.414,pi*.5*s,1)
        label('田原书画陈列馆',x+s*.074,18.595,z+1.337,1.172,.119,pi*.5*s,1)
    # Display writing table against the east wall.
    put('书案砚台',40.438,18.121,z+.006,-pi*.5)
    solid(40.438,18.121,z,1.133,3.197,1.491)
    put('圈椅',41.514,18.174,z+.006,-pi*.5-.154,1.063)
    solid(41.532,18.09,z,.729,.714,1.106)
    for i in [-1,1]:
        y=18.09+i*2.923
        scholar.shelving(43.321,y,z,i)
        solid(43.48,y,z,.611,2.531,2.774)
    # Continuous stone under the studio and the side passage, including the chair's shadow.
    base('matfloor',40.014,16.789,z+.0009,8.558,6.471,.005)
    base('matfloor',30.891,21.902,z+.0009,26.803,3.749,.005)
    base('matfloor',19.276,16.79,z+.0009,3.479,6.471,.005)
    for sx in (39.513,41.832,43.026):
        for sy in (15.076,18.041,20.789):
            column('anod',sx,sy,z+3.694,.075,.032,24)
            column('ivorydown',sx,sy,z+3.681,.055,.014,20)
    # A glazed walnut panel and stretcher rails behind the cupboards.
    base('eggplaster',44.222,18.563,z,.103,10.085,3.755)
    base('mahoganybase',44.13,18.563,z,.123,10.085,.119)
    for fy in (13.704,16.591,19.63,22.554):
        base('oldoak',44.056,fy,z,.093,.048,3.711)
    for x,y in [(19.174,14.194),(19.581,22.42),(39.68,22.457),(42.753,16.829)]:
        if x>42 or x<19.3:
            s=1.012 if x>42 else 1.207
            put('盆栽',x,y,z+.006+.013*s,x*.78,s)
            put('展室盆托',x,y,z+.006,x*.78,s)
        else:put('大厅盆树',x,y,z+.006,x*.78,1.059)
        solid(x,y,z,.552,.553,1.267)
    for x in [21.871,31.747,35.711]:
        put('阅览沙发',x,22.769,z)
        solid(x,22.769,z,2.072,1.001,.938)
    # Hanging scrolls behind the study table. Interpretive selection only.
    for index,u in enumerate((17.187,18.068,18.956)):
        x=44.101
        base('sepiacloth' if index!=1 else 'carvedjade',x,u,z+.739,.016,.698,1.991)
        base('ricecream',x-.014,u,z+1.006,.014,.561,1.462)
        quad=[(x-.022,u-dy,z+1.737+h) for dy,h in ((-.19,-.676),(.19,-.676),(.19,.676),(-.19,.676))]
        faces('inkpaper',quad,[[0,1,2,3]],scholar.rectuv(((index+1)/6+.006,.018,(index+2)/6-.006,.983)))
        for h in (.736,2.739):
            rod('mahoganybase',(x-.021,u-.389,z+h),(x-.021,u+.389,z+h),.014,12)
        for t in [-.308,.308]:
            rod('bronze',(x-.021,u+t,z+2.736),(x-.021,u,z+2.942),.0021,6)
    # Supporting spaces along the south window, outside the gallery.
    group('25 馆舍/东南研读与辅助用房')
    for i,(x,room) in enumerate([(21.176,'A503    阅览室'),(29.418,'A505    书记室'),
                                  (37.804,'A506    馆长室'),(46.273,'A507 / A508  教师研读室')]):
        if i:block('linen',x-4.269,7.292,z,.108,7.444,4.552)
        separator(x,10.961,z,0,8.234,4.97,room,2.471)
        for s in [-1,1]:
            desk(x+1.943*s,6.001,z,2)
        stacks(x+1.952,9.081,z,1)
    for y in [13.76,18.172,22.071]:
        for x in (47.201,53.291):desk(x,y,z,1)
    for i,x in enumerate([23.617,32.173,40.413,48.317]):
        for j in range(2):base('warm',x,12.144+j*.43,z+3.466,4.356,.039,.106)


# Descriptive titles for the new studies, never attributed to a museum accession number.
TITLES='书法小品 梅枝春鸟 松风远山 行草小品 田野牧归 池中游鱼 竹石清趣 江南水巷 朱印十二 秋枝双禽 清风明月 菊花双壶 自在 枇杷小品 水乡春晓 篆刻小品 近水远山 竹下双鸭 寒梅 松风高士 荷塘双鲤 云山 清江临眺 柳岸牧牛 白鹭荷花 葡萄 竹岸帆影 意 青牛出关 溪畔听琴 荷间蜻蜓 风车与猫'.split()

from . import mounts

def hanging(x,y,a,index,top,w=1.184,vertical=False):
    h=(1.161 if top else .978)+.025*sin(4*x+2*y)
    z=Z5+(2.081 if top else .876)+.006*sin(21.47*x+3.16*y)
    if vertical:h=2.247;z=Z5+1.497
    def at(u,b):return offset(x,y,a,u,b)
    # Rear dust board, silk, paper rebate and 3.3 mm protective face.
    base('oakstile',*at(0,-.021),z-h/2+.007,w-.014,.027,h-.014,a)
    base('ramie' if index[0]%5 else 'shantung',*at(0,-.037),z-h/2+.018,w-.036,.0056,h-.036,a)
    mounts.surround(at,x,y,z,w,h,index,vertical)
    for s in (-1,1):
        px=s*.303*w
        # Two bronzed rounded suspension eyes and a thin rail as in the November visit photo.
        for j in range(14):
            pt=lambda k:(*at(px+.029*cos(k*pi/14),-.038),z+h/2+.004+.025*sin(k*pi/14))
            rod('oiledbrass',pt(j),pt(j+1),.0031,8)
        base('bronze',*at(px,-.039),z+h/2-.002,.074,.029,.008,a)
        for sign in (-1,1):
            column('dimbrass',*at(px+sign*.021,-.039),z+h/2+.006,.0031,.00136,10)
        # The lifting cable closes around the eye and runs behind the upper
        # picture, to a slider in the common hanging rail.
        at_eye=z+h/2+.026
        pickup=(*at(px,-.038),at_eye)
        rod('latch',pickup,(*at(px,-.031),at_eye+.012),.0029,8)
        column('dimbrass',*at(px,-.031),at_eye+.012,.00357,.011,10)
        if top:
            column('bronze',*at(px,-.031),at_eye+.022,.00131,max(.076,Z5+2.947-at_eye-.022),7)
            column('oiledbrass',*at(px,-.031),Z5+2.932,.0061,.038,10)
            base('socket',*at(px,-.029),Z5+2.953,.042,.022,.041,a)
        else:
            rod('bronze',(*at(px,-.031),at_eye+.022),(*at(px,-.006),Z5+1.501),.00129,7)
            column('bronze',*at(px,-.006),Z5+1.501,.00129,1.467,7)
    # Glazing floats over its paper and sits just inside the narrow wooden rebate.
    base('albumcase',*at(0,-.0579),z-h/2+.0239,w-.0478,.0033,h-.0478,a)
    if not top or vertical:
        u=w*.5-.123
        y0=z-h*.5-.035
        base('socket',*at(u,-.0208),y0-.021,.124,.045,.04,a)
        base('card',*at(u,-.045),y0-.026,.153,.011,.052,a)
        title=TITLES[index[0]] if not vertical else '江南六景'
        label(title,*at(u,-.0517),y0+.007,.014*len(title),.012,a,2)
        label('纸本水墨' if vertical or index[0] in (0,3,10,12,15,22,27) else '纸本设色',*at(u,-.0517),y0-.011,.031,.0069,a,2)
    if top:
        source=mounts.lamp(at,Z5,x,y,a)
        target=(*at(.087*cos(5.*x+y),-.041),z+(.479 if vertical else .032)+.081*sin(x+.613*y))
        world.setdefault('spots',[]).append([[q(v) for v in source],[q(v) for v in target]])

def screw(x,y,z,r=.0047,angle=.52):
    column('socket',x,y,z,r*1.31,.00073,12)
    column('latch',x,y,z+.0005,r,.00114,16)
    part('cncgroove',x,y,z+.00168,r*1.47,r*.231,.00023,angle)
def ridge():
    # Free-standing oak joinery. Structural rails, gaskets and the
    # overhead lighting track meet the actual 8 mm float-glass section.
    proto('斜面展柜本体')
    base('gasket',0,0,.0066,2.413,1.084,.058,r=.004)
    base('oakstile',0,0,.058,2.545,1.235,.082,r=.004)
    base('oakrail',0,0,.139,2.556,1.247,.016,r=.002)
    base('cncgroove',0,0,.155,2.53,1.195,.533)
    base('oakrail',0,0,.672,2.55,1.297,.042,r=.004)
    base('blackpear',0,0,.712,2.551,1.43,.012)
    base('oakbeam',0,0,.724,2.565,1.487,.037,r=.0039)
    base('vitrineline',0,0,.76,2.494,1.346,.022)
    base('vitrineline',0,0,.775,2.522,.169,.413)
    base('oakstile',0,0,1.15,2.554,.239,.052,r=.003)
    base('socket',0,0,1.201,2.54,.313,.026)
    for s in (-1,1):
        for j in (-1,1):
            for u in (1.146,.126):
                base('oakstile',j*u,.611*s,.183,.057,.038,.457,r=.0025)
        # Two individually fitted leaves, a stopped groove, recessed face and a key escutcheon.
        for j in (-1,1):
            cx=.636*j
            base('oakpanel',cx,.602*s,.163,1.267,.021,.501,r=.0029)
            for k in (-1,1):
                base('oakstile',cx+k*.607,.624*s,.163,.0523,.032,.501,r=.0029)
                base('oakrail',cx,.624*s,.3895+k*.225,1.162,.032,.049,r=.0024)
                base('cncgroove',cx+k*.577,.618*s,.208,.011,.019,.412)
                base('oakrail',cx,.619*s,.410+k*.202,1.154,.022,.011,r=.0016)
                base('oakstile',cx+k*.57,.619*s,.215,.012,.022,.395,r=.0017)
            base('oakpanel',cx,.616*s,.219,1.125,.014,.388,r=.0026)
            x=j*.12
            if j==1:
                for mat,r,y,t in [('socket',.019,.641,.002),('latch',.0162,.643,.004),('aluminiumbody',.011,.647,.002)]:
                    rod(mat,(x,s*y,.638),(x,s*(y+t),.638),r,18)
                part('socket',x,.6495*s,.638,.003,.001,.013,0,0,s*.12)
            for endpoint in (.622,.637):
                rod('dimbrass',(x,endpoint*s,.56),(x,(endpoint+.016)*s,.56),.009,14)
            rod('latch',(x-.039,.655*s,.561),(x+.039,.655*s,.561),.0044,12)
        base('oakrail',0,s*.707,.752,2.559,.077,.079,r=.005)
        base('cncgroove',0,s*.746,.761,2.509,.001,.0026)
        base('oakbeam',0,s*.742,.819,2.555,.011,.009,r=.002)
        base('oakrail',0,s*.733,.83,2.55,.031,.0026,r=.0012)
        # Central spine: split, tongue, narrow pin line, slotted countersunk screws.
        base('oakbeam',0,s*.0839,1.198,2.565,.1651,.039,r=.0039)
        base('oakrail',0,s*.1661,1.196,2.561,.013,.032,r=.0029)
        base('cncgroove',0,s*.168,1.217,2.542,.009,.0027)
        base('oakbeam',0,s*.1372,1.179,2.558,.047,.02,r=.0038)
        base('warmfret',0,s*.1481,1.23668,2.526,.0013,.00062)
        # Shaded linear luminaire in an aluminium channel.
        base('aluminiumbody',0,s*.102,1.128,2.46,.034,.029,r=.002)
        base('washer',0,s*.1125,1.123,2.438,.018,.023)
        mounts.strip_lens(s)
        base('latch',0,s*.1264,1.136,2.458,.007,.0036)
        a=.593;c=cos(a);b=sin(a)
        def slope(mat,x,dt,h,w,d,thick,r=0):
            part(mat,x,s*(.401+dt*c+h*b),.998-dt*b+h*c,w,d,thick,0,-s*a,r=r)
        mounts.facet_glass(s)
        for j in (-1,1):
            # End grain next to a compressed dark seal, restrained brass glazing bead.
            slope('oakcut',j*1.26,-.004,.0016,.041,.737,.048,.0048)
            slope('cncgroove',j*1.251,-.003,.02565,.0019,.664,.0007)
            slope('gasket',j*1.238,0.,.0017,.006,.657,.0102,.001)
            slope('glasspolish',j*1.23487,0,-.00389,.00102,.623,.00078)
            slope('fret',j*1.243,0,.0202,.005,.643,.0018)
            slope('lining',j*1.251,0,-.021,.014,.645,.008)
            for dt in (-.241,.229):
                yy=s*(.401+dt*c+.026*b);zz=.998-dt*b+.026*c
                rod('latch',(j*1.264,yy,zz),(j*1.264,yy+s*.002*b,zz+.002*c),.0047,12)
                slope('socket',j*1.264,dt,.0281,.0011,.0065,.0003)
            # Closed side pane. Correct outward winding keeps the two interface normals opposite.
            v=[(j*u,s*r,h) for u in (1.244,1.252) for r,h in
               ((.098,.768),(.676,.768),(.676,.789),(.101,1.175))]
            f=[[3,2,1,0],[4,5,6,7]]+[[k,(k+1)%4,4+(k+1)%4,4+k] for k in range(4)]
            faces('museumglass',v,f if j*s>0 else [l[::-1] for l in f])
            base('oakcut',j*1.261,s*.386,.756,.036,.661,.039,r=.002)
            base('oakstile',j*1.261,s*.095,.768,.036,.044,.396,r=.003)
            base('glasspolish',j*1.252,s*.397,.796,.004,.567,.005)
            screw(1.139*j,.719*s,.83268,.0053,s*j*.673)
            screw(1.163*j,.072*s,1.23704,.0049,.62*j)
            # Hinge leaves let each end section read as a real opening panel.
            base('dimbrass',j*.912,s*.145,1.2371,.083,.038,.0018,r=.0007)
            for k in (-1,1):
                screw(j*.912+k*.027,s*.14,1.23893,.003,j*k*.81)
                x0=j*.912+k*.019
                rod('latch',(x0-.018,s*.165,1.238),(x0+.018,s*.165,1.238),.0044,12)
        for dt,sign in ((.312,1),(-.297,-1)):
            slope('gasket',0,dt,-.0062,2.472,.012,.004)
            slope('glasspolish',0,dt-.0005*sign,-.00343,2.469,.0021,.00074)
            slope('cncgroove',0,dt+.002*sign,.0031,2.466,.005,.005)
            slope('latch',0,dt+.005*sign,.0064,2.478,.0063,.0037,.001)
            slope('oakrail',0,dt+.023*sign,.00122,2.49,.031,.026,.0025)
        # Lift the floor from the plinth with a shaped, fabric covered rail.
        part('blackpear',0,s*.375,.834,2.456,.615,.016,0,-s*.256,r=.003)
        part('greenfelt',0,s*.378,.838,2.459,.617,.024,0,-s*.256,r=.0038)
        part('binding',0,s*.671,.763,2.444,.009,.028,0,-s*.256)
    # End panels wrap round the otherwise exposed cut ends of the long boards.
    for j in (-1,1):
        base('oakpanel',j*1.269,0,.164,.024,1.209,.501,r=.0038)
        for s in (-1,1):
            base('oakstile',j*1.28,s*.569,.166,.009,.058,.494,r=.001)
            base('oakrail',j*1.28,0,.39+s*.221,.009,1.08,.051,r=.001)
            base('cncgroove',j*1.28,s*.532,.212,.005,.0027,.399)
            base('lining',j*1.28,0,.413+s*.195,.005,1.063,.0031)
        base('oakstile',j*1.261,0,.771,.04,.154,.404,r=.0026)
        base('oakcut',j*1.261,0,.755,.041,.278,.042,r=.003)
        for u in (-1,1):
            base('oakstile',j*1.261,u*.088,.789,.039,.024,.382,r=.0022)
            base('warmfret',j*1.2815,u*.066,.816,.0011,.0018,.331)
        base('cncgroove',j*1.282,0,.793,.002,.003,.364)

# Each side has a distinct sequence. Only the thin inserts change, the carcass is shared.
CABINETS=(
    ((9,3,0,8,15),(27,12,10,22,21)),
    ((7,26,16,13,14),(4,23,28,19,29)),
    ((1,25,18,6,24),(17,20,5,9,11)),
    ((30,31,17,20,23),(14,8,18,24,26)),
)
def inserts(i):
    proto('斜面展柜册页'+str(i))
    for s,keys in zip((-1,1),CABINETS[i]):
        for j,key in enumerate(keys):
            x=(j-2)*.477+.0093*sin(j+3.75*i+s)
            mounts.cabinet_mount(x,s,key,TITLES[key])

def gallery():
    ridge()
    for i in range(4):inserts(i)
    group('25 馆舍/A504 双排挂画和展柜')
    z=Z5
    block('warm',28.661,20.164,z,14.854,.168,3.647)
    block('eggplaster',35.816,18.338,z,.218,3.672,3.71)
    base('plaster',35.694,18.32,z+2.963,.873,3.968,.481)
    base('inkstone',35.487,18.32,z+2.948,.046,3.926,.016)
    for s,y in [(1,20.078),(-1,13.506)]:
        base('oakrail',28.491,y,z,14.789,.104,.131)
        base('cncgroove',28.491,y-s*.053,z+.112,14.768,.003,.002)
        base('fret',28.491,y-s*.049,z+.131,14.764,.012,.0026)
        for j in range(5):
            base('binding',22.914+j*2.767,y-s*.0534,z+.012,.0023,.0043,.117)
        base('eggplaster',28.512,y,z+.117,14.771,.056,3.156)
        base('plaster',28.49,y-.357*s,z+3.186,14.792,.901,.556)
        base('aluminiumbody',28.49,y-.572*s,z+3.165,14.768,.041,.034)
        base('washer',28.49,y-.572*s,z+3.155,14.764,.018,.026)
        base('silk',28.496,y-.683*s,z+3.162,14.566,.026,.036)
        base('anod',28.555,y-.044*s,z+2.957,14.689,.062,.033)
        # The wall is punctuated by two structural piers. The bays are not a cloned grid.
        for spanX in (24.75,33.18):
            block('eggplaster',spanX,y-.197*s,z,.643,.511,3.548)
            base('mahoganybase',spanX,y-.199*s,z,.687,.546,.119)
            base('ivory',spanX,y-.184*s,z+3.009,.66,.515,.017)
        xs=[21.916,22.925,23.92,25.648,26.618,27.561,28.482,29.391,30.327,31.291,32.294,34.071,35.039]
        widths=[.979,.925,.901,.956,.881,.886,.874,.862,.894,.926,.967,.979,.877]
        uppers=[8,13,10,6,20,19,28,22,30,1,31,14,3] if s>0 else [18,7,26,3,9,8,5,27,17,11,15,19,6]
        lowers=[14,23,3,26,16,11,21,9,24,5,7,27,12] if s>0 else [27,24,15,1,13,7,16,2,19,6,10,25,29]
        tall={3:2,4:3,5:4,11:0} if s>0 else {1:5,8:1,9:0}
        for j,(x,width) in enumerate(zip(xs,widths)):
            loc=(x,y-.036*s,0 if s>0 else pi)
            if j in tall:
                hanging(*loc,[tall[j]],True,width,True)
                continue
            if s<0 and j in (4,5,6):
                if j==5:hanging(x-.013,y+.036,pi,[9,14,21],True,2.734)
            else:
                hanging(*loc,[uppers[j]],True,width)
            hanging(*loc,[lowers[j]],False,width-.009)
    base('rosewood',35.684,18.058,z,.073,4.014,.145)
    for j in range(2):
        for top in [True,False]:hanging(35.691,17.022+1.923*j,-pi/2,[[12,3],[18,28]][int(top)][j:j+1],top,1.34)
    for j in range(4):
        x=24.054+j*2.572
        put('斜面展柜本体',x,16.777,z)
        put('斜面展柜册页'+str(j),x,16.777,z)
        solid(x,16.777,z,2.576,1.51,1.256)
    base('matfloor',28.38,16.78,z+.0009,14.704,6.471,.005)
    base('perforated',28.407,16.791,z+3.403,14.64,5.527,.216)
    base('perforated',31.24,16.79,z+3.162,.571,5.67,.255)
    base('linen',31.025,16.79,z+3.156,.095,5.68,.019)
    for xx in (24.558,28.912,33.313):mounts.diffuser(xx,16.279,z+3.403)
    # Recessed spot pairs across the display case. The deep baffle is visible in reflection.
    for xx in (23.73,27.37,30.47,34.237):
        for d in (-1,1):
            yy=16.784+.378*d
            mounts.cut_off_lamp(xx,yy,z+3.403)
    # Concealed slip joints and removable trim around the penultimate ceiling inspection hatch.
    for xx,yy in ((26.173,17.157),(32.937,16.829)):
        for d in [-1,1]:
            base('socket',xx+.283*d,yy,z+3.401,.0026,.565,.0026)
            base('socket',xx,yy+.282*d,z+3.401,.563,.0026,.0026)
            column('aluminiumbody',xx+.202*d,yy-.245,z+3.399,.0061,.0042,12)
            base('washer',xx+.202*d,yy-.245,z+3.398,.008,.0016,.0014)
    # Narrow mechanical return, fire detector, sprinkler cups and the rear clerestory.
    for x in [22.041,27.102,32.189]:
        for y in [16.042,17.963]:
            column('warm',x,y,z+3.368,.042,.051,16)
            column('bronze',x,y,z+3.328,.013,.04,12)
            column('redwood',x,y,z+3.321,.032,.006,14)
    for x in [23.474,32.152]:
        column('plaster',x,16.68,z+3.363,.067,.041,18)
        column('joint',x,16.68,z+3.353,.046,.012,16)
        column('ivory',x,16.68,z+3.333,.043,.019,16)
    base('eggplaster',36.216,13.876,z,.448,.463,3.673)
    base('mahoganybase',36.216,13.876,z,.485,.493,.125)
    solid(36.216,13.876,z,.476,.485,3.666)
    base('mahoganybase',38.976,14.983,z,.199,3.028,3.681)
    solid(38.976,14.983,z,.207,3.028,3.645)
    for j in range(6):
        y=13.716+.501*j
        base('satin',38.865,y,z+.086,.046,.503,2.576)
        base('glassbooth',38.818,y,z+.181,.027,.455,2.386)
        base('darkpane',38.844,y,z+.166,.011,.478,2.414)
        for u in [-1,1]:base('alu',38.789,y+u*.232,z+.143,.078,.014,2.471)
        base('spun',38.791,y,z+2.568,.04,.489,.038)
        base('iron',38.786,y+.18,z+1.07,.035,.016,.201)
    for i,x in enumerate([22.851,25.829,28.844,31.839,34.851]):
        for sy in [-1,1]:
            y=16.776+sy*1.41
            mounts.cut_off_lamp(x,y,z+3.403,wide=True,on=sy>0 or i!=2)
            if (i,sy) in [(1,1),(3,-1),(4,1)]:
                u=x-.802;v=16.776+sy*.693
                base('white',u,v,z+3.334,.588,.599,.063)
                for j in range(5):
                    d=.46-.069*j
                    base('anod',u,v,z+3.322-.002*j,d,d,.011)
                    base('white',u,v,z+3.321-.002*j,d-.018,d-.017,.008)
        if i==2:
            column('plaster',x,16.77,z+3.321,.096,.089,16)
            oval('iron',x,16.77,z+3.348,.067,.067,.072)

