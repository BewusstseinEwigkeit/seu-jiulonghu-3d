"""Rooftop dark panel banks and air-cooled units. Footprints follow oblique campus photos.
The fastening system and working parts are interpretive, defined independently of any camera.
"""
from .model import *

def masters():
    # Four metal-framed plates on a freestanding steel cradle. Width can be adjusted to a bay.
    proto('屋面板架')
    a=.089
    for x in (-1.74,-.58,.58,1.74):
        for y in (-1.063,1.063):
            h=.54+y*math.tan(a)
            part('pvglass',x,y,h,1.135,2.112,.049,0,a)
            for k in [-1,1]:
                part('alurim',x+k*.568,y,h+.001,.018,2.118,.058,0,a)
                part('aluback',x,y+k*1.045,h+.015+k*1.045*math.tan(a),1.121,.024,.039,0,a)
            part('joint',x,y-.647,h-.11,.126,.211,.089,0,a)
    for x in [-1.914,0,1.914]:
        part('graphite',x,0,.469,.064,4.213,.084,0,a)
        for y in [-1.38,1.38]:
            base('roofpad',x,y,0,.264,.302,.136)
            base('alu',x,y,.129,.187,.216,.021)
            base('anod',x,y,.14,.078,.068,.31+.091*y)
    for s in (-1,1):
        base('graphite',0,1.38*s,.316+.092*1.38*s,4.415,.075,.081)
        rod('anod',(1.907*s,1.385,.399),(0,1.386,.167),.018,6)
    # Grilles, armatures, seams and exhaust fans share a single mesh.
    proto('屋面风机')
    for x in (-.817,.817):
        base('roofpad',x,0,0,.335,4.235,.216)
        base('anod',x,0,.21,.237,4.051,.085)
    base('aluback',0,0,.278,2.242,4.094,1.302)
    base('linen',0,0,1.572,2.306,4.176,.107)
    for s in (-1,1):
        base('vent',0,2.052*s,.371,2.051,.045,1.075)
        base('vent',1.127*s,0,.378,.032,3.996,1.099)
        for i in range(11):
            h=.391+.098*i
            base('anod',0,2.091*s,h,2.068,.061,.028)
            base('anod',1.163*s,0,h,.053,3.991,.028)
        for y in (-1.978,-.89,.0,.894,1.978):
            base('aluback',1.168*s,y,.37,.07,.054,1.117)
        y=.998*s
        column('aluback',0,y,1.651,.912,.081,40)
        column('joint',0,y,1.729,.841,.022,40)
        column('inox',0,y,1.754,.226,.089,24)
        for i in range(7):
            t=i*pi*2/7
            part('vent',.483*cos(t),y+.483*sin(t),1.771,.574,.214,.024,t+.224,.091)
        for r in (.249,.366,.487,.602,.715,.814):
            line3d=[(r*cos(j*pi/12),y+r*sin(j*pi/12),1.833) for j in range(25)]
            for p,t in zip(line3d,line3d[1:]):
                rod('anod',p,t,.0091,5)
        for j in range(4):
            base('aluback',0,y,1.834,1.782,.028,.034,j*pi*.25)

def assemble():
    masters()
    group('07 屋顶/分区板架与检修步道')
    z=20.432
    # Expansion gaps between frames and wider breaks between the four mounting banks.
    def bank(x1,x2,y1,y2,n,m,z0=z):
        w=(x2-x1)/n;d=(y2-y1)/m
        for i,x in enumerate(span(x1,x2,n)):
            for j,y in enumerate(span(y1,y2,m)):
                put('屋面板架',x,y,z0,0,(w-.154)/4.64,(d-.179)/4.24,.996)
        # Low cableway, side of each bank, with regularly spaced protective covers.
        for x in [x1-.076,x2+.076]:
            base('anod',x,.5*(y1+y2),z0,.112,y2-y1,.116)
            base('aluback',x,.5*(y1+y2),z0+.115,.136,y2-y1,.019)
    for p,q0 in [(-53.226,-28.334),(-27.061,-1.066),(.436,22.707),(23.891,51.924)]:
        for bottom,top,z0 in [(2.638,12.996,20.495),(14.356,22.183,z)]:
            bank(p,q0,bottom,top,round((q0-p)/4.82),2,z0)
    for s in [-1,1]:
        for a,b in [(24.561,33.119),(35.44,61.321),(63.716,71.41)]:
            bank(52.028*s-6.317,52.028*s+6.317,a,b,3,6 if a>35 and a<39 else 2)
    for a,b in [(-53.6,-43.281),(-13.92,8.416),(9.81,31.527),(33.041,53.71)]:
        bank(a,b,74.023,92.184,round((b-a)/4.74),4)
    # Panels above an elevated central corridor stop at both sides of the rooflight.
    # The skylight, clerestory and trusses remain physically open to the sky.
    for s in (-1,1):
        for y0,y1 in [(24.302,34.512),(39.982,67.171),(68.425,72.223)]:
            bank(9.606*s-2.439,9.606*s+2.439,y0,y1,1,round((y1-y0)/4.49))
    for y0,y1 in [(22.97,26.61),(69.758,72.745)]:
        bank(-6.522,6.522,y0,y1,3,1)
    group('07 屋顶/北侧风机与集管')
    for x in [-40.061,-36.382,-32.691,-28.498,-24.876,-21.233,-16.915]:
        for y in [77.615,82.923,88.286]:put('屋面风机',x,y,z)
        for y in [74.848,80.335,85.604,90.959]:
            base('roofpad',x,y,z,.319,.603,.231)
    for y in [74.848,80.335,85.604,90.959]:
        for i in [-1,1]:
            rod('alu',(-41.326,y+i*.133,z+.344),(-15.882,y+i*.133,z+.344),.084,12)
            for x in span(-41,-16,9):
                rod('graphite',(x,y+i*.133,z+.344),(x+.064,y+i*.133,z+.344),.102,10)
    # Parapets and caps follow the contour of each atrium, including the bowed ends.
    from .envelope import court_outline
    for s in (-1,1):
        for a,b in edges(court_outline(s)):
            line('ash',a,b,20.393,.239,.417,.058)
            line('alu',a,b,20.805,.273,.037,.071)

