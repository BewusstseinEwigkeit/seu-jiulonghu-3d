// Test important sightlines through the built scene in metres, not just walking footprints.
// Groups contain actual closed boxes. Only axis / yaw aligned opaque boxes are included.
export function inspectViews(a){
 const checks=[
   ['追光剧场',[-91.274,58.782,6.866],2.341,0,1.094],
   ['润良报告厅',[66.605,48.28,8.416],0,3.111,2.029],
   ['报告厅池座',[66.605,48.28,8.416],0,3.111,2.029],
   ['书墙俯瞰',[0,67.02,4.475],5.73,0,3.437],
   ['德字书墙',[0,67.02,4.475],4.425,0,2.384],
   ['饭牛草堂',[35.584,17.022,16.961],0,.51,.437],
   ['二楼会议室',[68.204,56.058,1.95],1.673,0,.786],
   ['培训教室',[-86.319,60.501,7.018],0,2.088,1.017],
 ]
 let tested=0
 for(const [name,cx,dx,dy,dz] of checks){
   const view=a.views.find(v=>v[0]===name)
   if(!view)throw new Error('缺少验收机位 '+name)
   const [ex,ey,ez]=view[1]
   const boxes=[]
   for(const [zone,data] of Object.entries(a.groups))for(const part of data.parts){
     const [m,x,y,z,w,d,h,az=0,rx=0,ry=0,shape=0]=part
     if(shape||rx||ry||h<.19||Math.max(w,d)<.18||[2,11,12,14,18].includes(a.palette[m][4]))continue
     if(Math.abs(x-cx[0])>Math.abs(ex-cx[0])+dx+w+d||Math.abs(y-cx[1])>Math.abs(ey-cx[1])+dy+w+d)continue
     boxes.push({zone,x,y,z,w,d,h,c:Math.cos(az),s:Math.sin(az)})
   }
   for(const r of [-1,-.5,0,.5,1])for(const t of [-1,0,1]){
     const vx=cx[0]+r*dx-ex,vy=cx[1]+r*dy-ey,vz=cx[2]+t*dz-ez
     for(const {zone,x,y,z,w,d,h,c,s} of boxes){
       let lo=.00001,hi=.9999
       for(const [p,b,size] of [[(ex-x)*c+(ey-y)*s,vx*c+vy*s,w],[-(ex-x)*s+(ey-y)*c,-vx*s+vy*c,d],[ez-z,vz,h]]){
          if(Math.abs(b)<1e-8){if(Math.abs(p)>size*.5){hi=-1;break}continue}
          let n=(-size*.5-p)/b,m=(size*.5-p)/b
          lo=Math.max(lo,Math.min(n,m));hi=Math.min(hi,Math.max(n,m))
          if(lo>hi)break
       }
       if(lo<=hi)throw new Error(name+' 视线被遮挡 '+zone+' 坐标 '+[x,y,z].join(' ')+' 采样点 '+[r,t])
     }
     tested++
   }
 }
 return tested
}
