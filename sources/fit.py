"""Optional photo calibration, requires numpy. No source image files needed."""
import numpy as np
from math import *
# Two calibrated, centered campus elevation photographs. Approximate dimensions in m.
# World Y increases into the library. Local Z=0 refers to top stair.
start=np.array([32,-4.1,16,576,     19,.12,21,395,        # distance, elevation, pitch, focal length in px
  6.87, 1.54, .44,  8.40,   18.9, 20.7,      # centre of twins,width,gap,pitch,roof underside/top
  8.48,1.26,6.31,26.85,       # soffit, fascia, projection and width
  3.3,7.30,8.22,1.74,         # front of sign, height centre, width, height
  4.62,3.02,7.35,             # glass y, top & width of door
  10.56, 23.2, .145,.345,2.2,3.1,  # depth to first tread, width, rise, run and intermediate landings
  3.44, 1.85,1.27, 1.63, 14.78, 1.16],float)
uncert=np.array([7,1,7,120,  4,2,6,110,
.51,.18,.092,.15,1.0,1.0, .68,.17,1.5,1.35, 1.7,.68,1.2,.28, 1.7,.22,1.2,
2.4,1.5,.006,.016,.7,1, 1.1,1,.38,.45,1.4,.22])
def resid(P,debug=False):
  D,z0,pa,px,d2,h2,p2,f2,c,col,s,pitch,roof,total,H,T,L,W,B,bh,bw,bt,G,dh,dw,deck,stairs,u,t,g,g2,Y,ext,wt,pillar,zw,sw=P
  err=[]
  for i,(d,h,p,f,cy) in enumerate(((D,z0,pa,px,305),(d2,h2,p2,f2,218))):
    a=radians(p)
    def meas(x,y,z,X,Z,w=3):
      l=(d+y)*cos(a)+(z-h)*sin(a)
      xc=f*x/l
      zc=cy-f*((z-h)*cos(a)-(d+y)*sin(a))/l
      if X!=None:err.append((X-xc)/w)
      if Z!=None:err.append((Z-zc)/w)
      if debug:print(round(x,1),round(y,1),round(z,1),'  ',round(xc,2),round(zc,2),"/",X,Z)
    if i==0:
      meas(W/2,-L,H+T,282,181,2.5);meas(W/2,-L,H,282,209,2.5)
      meas(c-s*.5-col,0,H,90,249,2.5);meas(c+s*.5+col,0,H,154,None,3)
      meas(c-s*.5-col,0,roof,85,61);meas(c+s*.5+col,0,roof,144,None)
      meas(c+pitch+s*.5+col,0,roof,285,None);meas(c+pitch*2+s*.5+col,0,roof,421,None)
      meas(c+pitch,0,roof,258,None)
      meas(0,-ext,roof,None,42,3);meas(0,-ext,total,None,10,5)
      meas(bw/2,B,bh,70,278);meas(bw/2,B,bh-bt/2,None,294,4)
      meas(dw/2,G,dh,61,358,3)
      meas(0,G,0,None,403,6)
      meas(0,Y,zw,None,132,3);meas(pillar/2,Y,zw,45,None,2)
      meas(c+pitch/2,Y,zw,185,None,3)
      meas(stairs/2,-deck,0,270,385,3)
      for ix,sy in [(5,396),(10,407),(15,420),(20,438),(25,463),(30,501),(31,523),(36,594)]:
         meas(0,-deck-t*ix-(g if ix>15 else 0)-(g2 if ix>30 else 0),-ix*u,None,sy,3)
    else:
      meas(W/2,-L,H+T,285,138,4);meas(W/2,-L,H,285,161,4)
      meas(c-s*.5-col,0,H,74,228,4);meas(c+s*.5+col,0,H,129,None,5)
      meas(c-s*.5-col,0,roof,60,94,4);meas(c+s*.5+col,0,roof,103,None,4)
      meas(c+pitch,0,roof,182,None,5)
      meas(0,-ext,roof,None,70);meas(0,-ext,total,None,62,12)
      meas(bw/2,B,bh,62,251,4);meas(bw/2,B,bh-bt/2,None,265,3)
      meas(dw/2,G,dh,59,324,4);meas(0,G,0,None,375,4)
      meas(0,-deck,0,None,376,4)
      for ix,y in [(2,394),(4,413),(6,433)]:
         meas(0,-deck-t*ix,-ix*u,None,y,4)
  return np.r_[err,(P-start)/uncert]
P=start.copy()
for ii in range(60):
  e=resid(P)
  J=np.column_stack([(resid(P+v)-e)/1e-5 for v in np.eye(len(P))*1e-5])
  step=-np.linalg.solve(J.T@J+np.eye(len(P))*.02,J.T@e)
  for z in [1,.5,.25,.125,.0625,.03125]:
    if np.linalg.norm(resid(P+step*z))<np.linalg.norm(e):P+=step*z;break
  else:break
if __name__=="__main__":
  names="D z0 pa px d2 h2 p2 f2 c col s pitch roof total H T L W B bh bw bt G dh dw deck stairs u t g g2 Y ext wt pillar zw sw".split()
  print("Best fit",dict(zip(names,P.round(3).tolist())))
  print("Observed image coordinates versus projected values, horizontal offset from centre, vertical pixel")
  resid(P,True)
