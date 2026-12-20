const inRing=(x,y,poly)=>{
 let hit=false
 for(let i=0,j=poly.length-1;i<poly.length;j=i++){
   const a=poly[i],b=poly[j]
   if((a[1]>y)!==(b[1]>y)&&x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])hit=!hit
 }
 return hit
}
function inside(x,y,poly){
 if(!inRing(x,y,poly[0]))return false
 for(let i=1;i<poly.length;i++)if(inRing(x,y,poly[i]))return false
 return true
}
const ground=-5.56
const HEIGHT=1.643
const radius=.208
export class Walking{
 constructor(m){
    this.m=m;this.grid=new Map()
    for(let [x,y,z,w,d,h,a] of m.collision){
       let cosa=Math.cos(a),sina=Math.sin(a)
       let wx=.5*(Math.abs(cosa)*w+Math.abs(sina)*d)+.31
       let wy=.5*(Math.abs(sina)*w+Math.abs(cosa)*d)+.31
       const ob={x,y,z,cosa,sina,w:w*.5,d:d*.5,high:z+h}
       for(let i=Math.floor((x-wx)/5);i<=Math.floor((x+wx)/5);i++)
        for(let j=Math.floor((y-wy)/5);j<=Math.floor((y+wy)/5);j++){
         let key=i*8192+j
         if(!this.grid.has(key))this.grid.set(key,[])
         this.grid.get(key).push(ob)
        }
    }
    this.levels=m.levels.map(g=>g[0])
 }
 shore(x,y){
    if(x>193||x< -634||y>758||y< -135||x> -86&&y> -97)return 0
    if(x< -173&&x> -241&&y>17&&y<119&&this.m.bridges.some(q=>inRing(x,y,q)))return 1
    return this.m.water.some(p=>inside(x,y,p))?-1:0
 }
 blocked(x,y,z){
    let a=this.grid.get(Math.floor(x/5)*8192+Math.floor(y/5))
    if(!a)return false
    for(let ob of a){
       if(z+.125>=ob.high||z+HEIGHT+.035<=ob.z)continue
       let u=x-ob.x,v=y-ob.y
       let dx=Math.max(0,Math.abs(u*ob.cosa+v*ob.sina)-ob.w)
       let dy=Math.max(0,Math.abs(v*ob.cosa-u*ob.sina)-ob.d)
       if(dx*dx+dy*dy<radius*radius)return true
    }
    return false
 }
 altitude(x,y,prev,limit=.35){
   if(x< -391||x>391||y< -388||y>327)return NaN
   let shore=this.shore(x,y)
   if(shore<0)return NaN
   let result=shore===1?ground+.151:ground
   if(Math.abs(x)>112||y< -29.3||y>98.5)return Math.abs(prev-result)<limit?result:NaN
   for(let [z,regions] of this.m.levels){
     if(z>prev+limit||z<prev-limit||z<=result)continue
     if(regions.some(p=>inside(x,y,p)))result=z
   }
   let slope=null
   for(let [x0,x1,y0,y1,z0,z1,axis] of this.m.nav){
     if(x<x0-.003||x>x1+.003||y<y0-.003||y>y1+.003)continue
     let s=axis===1?(y-y0)/(y1-y0):(x-x0)/(x1-x0)
     let z=z0+s*(z1-z0)
     if(Math.abs(z-prev)>limit)continue
     if(slope===null||Math.abs(z-prev)<Math.abs(slope-prev))slope=z
   }
   if(slope!==null)result=slope
   if(Math.abs(result-prev)>limit)return NaN
   return result
 }
 safe(x,y,z){
   const p=this.altitude(x,y,z)
   return Number.isFinite(p)&&!this.blocked(x,y,p)?p:NaN
 }
 find(x,y,z){
    const at=this.safe(x,y,z)
    if(Number.isFinite(at))return [x,y,at+HEIGHT]
    const levels=this.levels.slice().sort((a,b)=>Math.abs(z-a)-Math.abs(z-b))
    for(const floor of levels){
      for(let r=0;r<6;r+=.427){
        const n=r===0?1:20
        for(let i=0;i<n;i++){
          let x0=x+r*Math.cos(i*2*Math.PI/n),y0=y+r*Math.sin(i*2*Math.PI/n)
          let h=this.safe(x0,y0,floor)
          if(Number.isFinite(h))return [x0,y0,h+HEIGHT]
        }
      }
    }
    return [0,-37.21,ground+HEIGHT]
 }
 move(x,y,z,dx,dy){
    let step=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.084))
    dx/=step;dy/=step;z-=HEIGHT
    for(let i=0;i<step;i++){
       let zz=this.safe(x+dx,y+dy,z)
       if(Number.isFinite(zz)){x+=dx;y+=dy;z=zz;continue}
       if(dx!==0){zz=this.safe(x+dx,y,z);if(Number.isFinite(zz)){x+=dx;z=zz}}
       if(dy!==0){zz=this.safe(x,y+dy,z);if(Number.isFinite(zz)){y+=dy;z=zz}}
    }
    return [x,y,z+HEIGHT]
 }
 describe(x,y,z){
    if(z>28)return '九龙湖上空'
    if(y< -139)return '大草坪'
    if(y< -94)return '月牙湾'
    if(x< -126)return x< -174&&y>16&&y<120?'九曲桥':'九龙湖畔'
    if(y>99)return '北门花园'
    if(y>=81.32&&y<87.64&&z<0&&Math.abs(x)>5.1&&Math.abs(x)<12.66)return x<0?'1F  ·  朗读亭':'1F  ·  静音钢琴'
    if(z>.38&&z<4.9&&x< -62&&x> -96&&y>32.08&&y<64.48)return y<50?'2F  ·  B204 展览中心':'2F  ·  地质陈列'
    if(z>.38&&z<4.9&&x< -17.31&&x> -44.91&&y>19.58&&y<23.8)return '2F  ·  西廊'
    if(z>15&&z<19.77&&x>17.34&&x<44.39&&y>13.36&&y<23.8)return '5F  ·  饭牛草堂'
    if(z>15&&z<19.77&&x< -17.34&&x> -51.43&&y>13.22&&y<23.8)return '5F  ·  特藏阅览室'
    if(z>.38&&z<4.9&&x>64.63&&x<71.8&&y>39.43&&y<56.42)return '2F  ·  A204 会议室'
    if(z>.38&&z<4.9&&x>17.37&&x<26.58&&y>3.58&&y<10.648)return '2F  ·  学习书房'
    if(z>.38&&z<4.9&&x>17.37&&x<56&&y>73&&y<93)return '2F  ·  A208 阅览室'
    if(z>5.05&&z<14.85&&x>65.96&&x<91.81&&Math.abs(y-48.28)<11.68)return z>=9.85?'4F  ·  润良报告厅楼座':'3F  ·  润良报告厅'
    if(z>5.04&&z<9.87&&x< -62&&x> -96&&y>32&&y<64.48){
      if(x< -87.55)return y>49.63?'3F  ·  追光剧场':'3F  ·  休闲阅读区'
      if(y>56.837&&x< -65.1)return x< -76.35?'3F  ·  培训教室':'3F  ·  录播间'
      return '3F  ·  未来学习中心'
    }
    if(x< -66)return '西配楼'
    if(x>66)return '东配楼'
    if(y< -27)return '南广场'
    if(y<3.56)return '南阶'
    if(z>20.21)return '屋顶'
    if(y>23&&y<73&&Math.abs(x)>12.55&&Math.abs(x)<42.56)return x>0?'东庭':'西庭'
    const index=this.levels.findLastIndex(level=>level+.615<=z)
    const room=Math.abs(x)>17?(x<0?'B 区':'A 区'):y>70?'北厅':y<24?'南厅':'中庭'
    return Math.max(1,index+1)+'F  ·  '+room
 }
}
export {HEIGHT}

