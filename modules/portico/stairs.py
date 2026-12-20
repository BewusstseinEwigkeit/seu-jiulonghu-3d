"""Forty individual granite risers, drainage, landings and bracketed stainless handrails."""
from .kit import *
from math import atan
top=8.30
step=.354
rise=.139
W=10.825
flights=[(15,2.69),(15,3.55),(10,0)]
def rail(s,x,start,z,length,height,n):
    group("04 南阶与平台/临墙扶手")
    xx=s*(x-.169)
    def pt(a):return (xx,-start-a,z+.975-height*a/length)
    rod("发纹扶手","inox",pt(-.012),pt(length+.012),.043,24)
    for i in range(n):
        a=length*(i+.5)/n
        uv=pt(a);y=uv[1];h=uv[2]-.135
        rod("临墙支座","mirror",(s*x,y,h),(s*(x-.018),y,h),.068,24)
        rod("短托臂","inox",(s*x,y,h),(xx,y,h),.017)
        rod("短托柱","inox",(xx,y,h-.009),(xx,y,h+.105),.017)
        for side in [-1,1]:
            rod("六角栓","mirror",(s*(x-.02),y+.046*side,h),(s*(x-.028),y+.046*side,h),.009,6)
    for a in [0,length]:
        rod("扶手端盖","alu",pt(a-.005),pt(a+.008),.044,20)
def guard(s,front,back,h0,h1,fullwidth,n):
    group("04 南阶与平台/挡墙与嵌墙小灯")
    distance=back-front
    # The upper edges run horizontally. Only the handrail follows the stair slope.
    high=1.365 if front<13.6 else -.851
    low=-5.613;nz=7 if high>0 else 5
    for i in range(n):
        y=front+distance*(i+.5)/n
        h=h0+(h1-h0)*(i+.5)/n
        for j,z in enumerate(centers(low,high,nz)):
            box("挡墙干挂","scarp",s*(W+.041),-y,z,.082,distance/n-.009,(high-low)/nz-.008,.004,seg=1)
        box("石材压沿","tread",s*(W+.18),-y,high+.029,.394,distance/n-.005,.063,.005)
        if i%2==0:
            group("04 南阶与平台/嵌入式地脚灯")
            for name,x,w,d,t,mat in [("灯框",.009,.029,.209,.181,"inox"),("埋壁灯",.026,.012,.166,.141,"void"),
                                    ("磨砂罩",.033,.007,.141,.107,"guide")]:
                box(name,mat,s*(W-x),-y,h+.415,w,d,t,.003)
            for j in range(4):
                box("遮光叶","alu",s*(W-.04),-y,h+.373+.026*j,.019,.149,.008,.001)
            group("04 南阶与平台/挡墙与嵌墙小灯")
    rail(s,W,front,h0,distance,h0-h1,max(2,round(distance/1.05)))
def stairs(n):
    group("04 南阶与平台/门前铺装")
    box("台基","cement",0,2.54,-2.968,28.54,21.68,5.782)
    grid("平台花岗岩","ground",-14.22,14.22,-top,5.68,0.0,22,12,.084)
    # Flanks drop to ground outside the elevated entrance.
    for s in [-1,1]:
        box("侧边体量","cement",s*14.7,7.4,-2.79,3.1,9.85,5.4)
        group("04 南阶与平台/挡墙")
        for z in centers(-5.56,.0,5):
            box("平台边墙","scarp",s*14.255,-2.,z,.144,12.6,1.1,.004)
        for z in [.475,1.434]:
            for y in centers(-8.3,.08,7):box("连廊外壁","scarp",s*13.827,y,z,.672,1.19,.943,.006)
        box("连廊收口","alu",s*13.827,-4.11,1.917,.715,8.396,.03,.006)
    edge=top;z=0;i=0
    for f,(count,landing) in enumerate(flights):
        depth=count*step;drop=rise*count
        xw=W if f<2 else 16.34
        group("04 南阶与平台/第%d跑"%(f+1))
        for j in range(count):
            i+=1
            y=edge+step*j
            h=z-rise*j
            box("台阶芯体","cement",0,-y+.215,(h-5.94)/2,xw*2,.368,h+5.78)
            if f==2:
                for side in (-1,1):
                    # Finish the broad stair from the side as well as from the plaza.
                    top_edge=h-.046
                    for k in range(2 if top_edge>-4.9 else 1):
                        strips=2 if top_edge>-4.9 else 1
                        tall=(top_edge+5.616)/strips
                        box("侧梯石材返边","scarp",side*(xw+.027),-y+.166,top_edge-(k+.5)*tall,
                            .056,.349,tall-.006,.002)
                    box("外伸踏步封边","tread",side*(xw+.029),-y+.158,h-.022,.064,.371,.044,.004)
            count_tiles=round(xw*2/1.48)
            span=xw*2/count_tiles
            a=-xw
            while a<xw-.0001:
                d=span*.5 if a==-xw and j%2 else min(span,xw-a)
                x=a+d*.5
                box("阶沿","tread",x,-y+.162,h-.022,d-.005,.375,.044,.0045,seg=2)
                box("踢面","step",x,-y+.045,h-(rise+.044)/2,d-.005,.11,rise-.043,.002,seg=1)
                box("滴水底缘","joint",x,-y-.004,h-.047,d-.008,.021,.005)
                a+=d
        if f<2:
            for s in [-1,1]:guard(s,edge,edge+depth,z,z-drop,.86 if not f else .636,5)
        end=edge+depth;z-=drop
        if landing:
            width=10.82 if not f else 16.4
            group("04 南阶与平台/宽平台")
            box("平台芯体","cement",0,-end-.5*landing,(z-5.98)/2,width*2,landing+.257,z+5.83)
            grid("转折平台","ground",-width,width,-end-landing+.29,-end+.312,z,15 if not f else 22,3,.09)
            if not f:
                for s in [-1,1]:guard(s,end,end+landing,z,z,.86,3)
            else:
                for side in (-1,1):
                    for yc in centers(-end-landing+.295,-end+.28,3):
                        for zc in centers(-5.58,z-.027,2):
                            box("下平台侧石","scarp",side*(width+.017),yc,zc,.057,(landing-.015)/3-.006,
                                (z-.027+5.58)/2-.006,.003,seg=1)
        edge=end+landing
    group("04 南阶与平台/前场地面")
    box("广场垫层","cement",0,0,z-.488,240,220,.792)
    grid("广场石板","ground",-20,20,-42,-edge+.302,z,25,10,.107,.008)
