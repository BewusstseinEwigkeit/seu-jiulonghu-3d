import * as T from 'three'
import {solidVisibility,bounds,extents} from './sight.js'
const unit=new Map()
function basic(n){
 if(unit.has(n))return unit.get(n)
 const v=[],f=[]
 if(!n){
   for(let z of [-.5,.5])for(let [x,y] of [[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])v.push([x,y,z])
   f.push([0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7])
 }else{
   for(let z of [-.5,.5])for(let i=0;i<n;i++)v.push([.5*Math.cos(i*2*Math.PI/n),.5*Math.sin(i*2*Math.PI/n),z])
   f.push(Array.from({length:n},(_,i)=>n-1-i),Array.from({length:n},(_,i)=>i+n))
   for(let j=0;j<n;j++)f.push([j,(j+1)%n,(j+1)%n+n,j+n])
 }
 unit.set(n,[v,f]);return [v,f]
}
const mat=new T.Matrix4(),p=new T.Vector3(),r=new T.Euler(),q=new T.Quaternion(),s=new T.Vector3()
const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),t=new T.Vector3()
function transform(x,y,z,w,d,h,yaw=0,rx=0,ry=0){
 return mat.compose(p.set(x,y,z),q.setFromEuler(r.set(rx,ry,yaw,'ZYX')),s.set(w,d,h))
}
const sq=[[0,0],[1,0],[1,1],[0,1]]
class Build{
 constructor(irradiance){
   this.pos=[];this.norm=[];this.uv=[];this.tag=[];this.ind=[]
   this.irradiance=irradiance
   if(irradiance)this.uvI=[]
   if(irradiance?.bank)this.slide=[]
 }
 part(id,v,f,R,uv=null,edge=false,seed=0,smooth=null,paper=false){
   if(paper&&v.length===4)this.chart=null
   for(const face of f){
     const uvI=this.irradiance?.()
     // Four narrow curled strips follow each illuminated sheet. Continue the boundary
     // value of its lightmap across the curl without bleeding from a neighbouring work.
     if(paper&&uvI&&v.length===4)this.chart={lo:uv[0],hi:uv[2],map:uvI}
     let i0=this.pos.length/3
     a.fromArray(v[face[0]]);b.fromArray(v[face[1]]);c.fromArray(v[face[2]])
     if(R){a.applyMatrix4(R);b.applyMatrix4(R);c.applyMatrix4(R)}
     b.sub(a);c.sub(a);b.cross(c).normalize()
     for(let j=0;j<face.length;j++){
       const i=face[j]
       t.fromArray(v[i]);if(R)t.applyMatrix4(R)
       this.pos.push(t.x,t.y,t.z);if(smooth)this.norm.push(...smooth[i]);else this.norm.push(b.x,b.y,b.z)
       const xy=uv?uv[i]:edge?sq[j%4]:[.5,.5]
       this.uv.push(xy[0],xy[1]);this.tag.push(id,seed)
       if(this.slide)this.slide.push(uvI?.[8]??0,this.irradiance.bank[0],1/this.irradiance.bank[1])
       if(paper&&this.chart&&!uvI){
         const {lo,hi,map}=this.chart
         const u=Math.max(0,Math.min(1,(xy[0]-lo[0])/(hi[0]-lo[0])))
         const l=Math.max(0,Math.min(1,(xy[1]-lo[1])/(hi[1]-lo[1])))
         this.uvI.push(map[0]+u*(map[2]-map[0])+l*(map[6]-map[0]),map[1]+u*(map[3]-map[1])+l*(map[7]-map[1]))
       }else if(this.uvI)this.uvI.push(uvI?uvI[2*j]:0,uvI?uvI[2*j+1]:0)
       if(j>1)this.ind.push(i0,i0+j-1,i0+j)
     }
   }
 }
 final(){
   const geo=new T.BufferGeometry()
   for(let [name,values,size] of [['position',this.pos,3],['normal',this.norm,3],['tag',this.tag,2],['uv',this.uv,2]]){
     geo.setAttribute(name,new T.Float32BufferAttribute(values,size))
   }
   if(this.uvI)geo.setAttribute('bounced',new T.Float32BufferAttribute(this.uvI,2))
   if(this.slide)geo.setAttribute('placement',new T.Float32BufferAttribute(this.slide,3))
   geo.setIndex(this.ind);geo.computeBoundingSphere()
   return geo
 }
}
function kind(m,assets){
 const c=assets.model.palette[m][4]
 return c===2?'glass':c===11?'water':c===14?'signs':c===18?(['scroll','memory','inkpaper','album','figures','leaves','stationery','porcelain','projected'].includes(m)?m:'fresco'):'solid'
}
function scan(id,assets,key){
 const [offset,n,ni,wide,lo,range]=assets.index[id],buff=assets.bin.buffer
 const u=new Uint16Array(buff,offset,5*n)
 const normals=new Int8Array(buff,offset+10*n,n*3)
 let idx=offset+n*13;idx+=(-idx)&3
 const ix=new(wide?Uint32Array:Uint16Array)(buff,idx,ni)
 const vs=new Float32Array(3*n),ns=new Int8Array(n*3),uv=new Float32Array(n*2),tag=new Float32Array(n*2)
 for(let i=0;i<n;i++){
   for(let j=0;j<3;j++){vs[i*3+j]=lo[j]+range[j]*u[j*n+i]/65535;ns[3*i+j]=normals[j*n+i]}
   uv[i*2]=lo[3]+range[3]*u[n*3+i]/65535;uv[i*2+1]=lo[4]+range[4]*u[n*4+i]/65535
   tag[i*2]=assets.ids[key];tag[i*2+1]=.476
   if(key==='pothos'){
     const tile=Math.floor(uv[i*2]);tag[i*2+1]=tile/21.;uv[i*2]-=tile
   }
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.BufferAttribute(vs,3));g.setAttribute('normal',new T.BufferAttribute(ns,3,true))
 g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setAttribute('tag',new T.BufferAttribute(tag,2))
 g.setIndex(new T.BufferAttribute(ix.slice(),1));g.computeBoundingSphere();return g
}
function geos(group,assets){
 const bins={},result=[]
 let polygon=0
 const step=group.light?()=>{
    const patch=group.light[polygon++]
    if(!patch)return
    const [x,y,w,h,rot]=patch,s=assets.lightEdge
    const a=x/s,b=y/s,u=(x+w)/s,v=(y+h)/s
    const corners=rot?[u,b,u,v,a,v,a,b]:[a,b,u,b,u,v,a,v]
    if(group.bank)corners.push((w+group.bank[3])/s)
    return corners
 }:null
 if(step)step.bank=group.bank
 function batch(key){return bins[key]??=new Build(step)}
 let row=-1
 for(const [m,x,y,z,w,d,h,az,rx,ry,n] of group.parts){
    ++row
    if(group.round?.[row]){
       const [v,f,norm]=group.round[row]
       batch(kind(m,assets)).part(assets.ids[m],v,f,null,null,false,.51,norm)
       continue
    }
    const [v,f]=basic(n||0),seed=(Math.sin(x*65.14+y*39.1+z*112.86)*43218.156)%1
    batch(kind(m,assets)).part(assets.ids[m],v,f,transform(x,y,z,w,d,h,az,rx,ry),null,!n,.5+seed*.5)
 }
 for(const [m,v,f,uv] of group.surface){
    let normals=null
    if(m==='porcelain'||m==='glaze'||m==='oldwalnut'){
       // Smooth all shared stations, including vertices split along the unwrapped meridian.
       const sums=new Map(),keys=v.map(a=>a.join(','))
       for(const face of f){
          a.fromArray(v[face[0]]);b.fromArray(v[face[1]]).sub(a);c.fromArray(v[face[2]]).sub(a)
          b.cross(c).normalize()
          for(const i of face){
             const k=keys[i]
             if(!sums.has(k))sums.set(k,new T.Vector3())
             sums.get(k).add(b)
          }
       }
       normals=keys.map(k=>sums.get(k).clone().normalize().toArray())
    }
    batch(kind(m,assets)).part(assets.ids[m],v,f,null,uv,false,.552,normals,uv&&['album','leaves','figures','inkpaper'].includes(m))
 }
 if(group.light&&polygon!==group.facesBaked)throw new Error('光照和网格的面序不一致')
 for(const k of group.props??[]){
   const tex=k==='盆'?'claypot':k==='蕨'?'pothos':k[0]==='花'?'bloom':'moss'
   const mat=k==='蕨'?'leaf5':k[0]==='花'?'leaf6':'solid'
   result.push([mat,scan(k+':0',assets,tex)])
 }
 if(group.scan){
   let k=group.scan
   if(k.startsWith('tree_small_02_')){
      result.push(['solid',scan(k+':2',assets,'trunk')],['solid',scan(k+':0',assets,'bark')],['leaf0',scan(k+':1',assets,'leaf')])
   }else{
      result.push([k.startsWith('shrub_02')?'leaf1':k.startsWith('shrub_04')?'leaf2':k.startsWith('shrub_01')?'leaf4':'leaf3',scan(k+':0',assets,'leaf')])
   }
 }
 for(const [key,builder] of Object.entries(bins))result.push([key,builder.final()])
 return result
}
function low(key,original){
 let parts
 if(key.startsWith('绿篱')){
    // Folded leaves become small clusters at long range, retaining the colour layers.
    const surface=[]
    for(const [material,points] of original.surface){
       const vertices=[],faces=[]
       for(let i=0;i+6<points.length;i+=7*4){
          const a=vertices.length
          for(const j of [0,1,3,6]){
             vertices.push(points[i+j].map((p,k)=>1.84*(p-points[i+2][k])+points[i+2][k]))
          }
          faces.push([a,a+1,a+2],[a+1,a+3,a+2])
       }
       surface.push([material,vertices,faces])
    }
    return {parts:original.parts.slice(0,4),surface}
 }
 if(key.startsWith('密架')){
   parts=[['oak',0,0,1.065,2.67,.47,2.13]]
   for(let k=0;k<6;k++){
      for(let i=0;i<17;i++){
        let code=(i*7+k*13+Number(key.slice(-1))*9)%12
        parts.push(['book'+code,(i-8)*.149,0,.277+k*.333,.146,.555,.239+.013*(code%5)])
      }
   }
 }else if(key.startsWith('书桌')){
   parts=[['ivory',0,0,.759,2.13,1.291,.071],['linen',0,0,.397,1.953,.111,.72]]
   for(let m of [-1,1])for(let n of [-1,1])parts.push(['fabric',.494*m,.901*n,.652,.426,.107,.417])
 }else if(key==='苏铁'){
   parts=[['oak',0,0,.324,.716,.716,.613,0,0,0,9],['leaf3',0,0,1.224,1.052,1.051,.58,0,0,0,8]]
 }else return
 return {parts,surface:[]}
}
function limits(key){
 if(key==='屋面板架'||key==='屋面风机')return [0,956,0]
 if(key.startsWith('主题书格'))return [0,71,0]
 if(key.startsWith('单车'))return [0,108,0]
 if(key==='苏铁')return [0,73,0]
 if(key.startsWith('书桌')||key.startsWith('密架'))return [0,36,112]
 if(key.startsWith('绿篱'))return [0,32,170]
 if(key.startsWith('叶丛'))return [0,49,0]
 if(key.startsWith('灌木')||key.startsWith('枝条')||key==='庭灌')return [0,79,0]
 if(key.startsWith('地被')||key.startsWith('花丛'))return [0,31,0]
 if(key==='红绒摆件')return [0,51,0]
 if(key==='庭石'||key.startsWith('景石'))return [0,116,0]
 if(key==='盆栽')return [0,38,0]
 if(key.startsWith('长春花'))return [0,34,0]
 if(key==='灯柱')return [0,127,0]
 if(key==='浮叶'||key.startsWith('芦苇'))return [0,94,0]
 if(key==='栏杆'||key==='步道灯')return [0,245,0]
 if(key==='长凳')return [0,117,0]
 if(key==='乔木')return [0,12,0]
 if(key==='园林木')return [12,34,0]
 if(key==='近郊林')return [34,124,0]
 if(key==='远林')return [124,1034,0]
 if(key.startsWith('林带'))return [0,1317,0]
 return [0,83,0]
}
export async function sceneData(assets,material,status){
 const scene=new T.Scene(),dynamic=[],staticMeshes=[],putLists={},prototypes={}
 const model=assets.model
 const occlusion=solidVisibility(model.barriers)
 for(const [key,g] of Object.entries(model.lib))prototypes[key]=geos(g,assets)
 let k=0,total=Object.keys(model.groups).length
 for(const [zone,g] of Object.entries(model.groups)){
   if(++k%18===0){status('正在拼装馆舍  '+Math.floor(k*100/total)+'%');await new Promise(requestAnimationFrame)}
   for(const [kind,geo] of geos(g,assets)){
     const mesh=new T.Mesh(geo,material[kind]);mesh.name=zone;mesh.userData.kind=kind
     mesh.userData.room=/^2[0-5] /.test(zone)
     mesh.userData.caseBackdrop=/^(25 馆舍\/(B502|A 区|中庭回廊|东南研读|IC 研修)|05 楼层结构\/5F|20 室内照明\/5F|07 屋顶\/屋面)/.test(zone)
     mesh.userData.far=zone.startsWith('12 ')
     mesh.userData.level=mesh.userData.room?parseInt(zone[1])-1:-1
     mesh.renderOrder=kind==='glass'?2:kind==='water'?1:0
     mesh.userData.box=extents(bounds([[kind,geo]]))
     staticMeshes.push(mesh);scene.add(mesh)
   }
   for(const v of g.puts){
     let [name,x,y,z,angle,sx,sy,sz]=v
     const isTree=['乔木','近郊林','远林','园林木'].includes(name)
     let matrix=transform(x,y,z,sx,sy,sz,angle).clone()
     let ent={x,y,z,matrix,point:new T.Vector3(x,y,z+(isTree?2.36*sz:.718)),r:isTree?3.55*sz:2.5*Math.max(1,sx)}
     for(let type of isTree?['乔木','园林木','近郊林','远林']:[name])(putLists[type]??=[]).push(ent)
   }
   g.parts=g.surface=g.puts=null
 }
 function add(name,list,gs,min,max,coarse){
   const meshes=gs.map(([kind,geo])=>{
      const obj=new T.InstancedMesh(geo,material[kind],list.length)
      obj.name=name;obj.userData.kind=kind;obj.frustumCulled=false;obj.instanceMatrix.setUsage(T.DynamicDrawUsage)
      scene.add(obj);return obj
   })
   const source=bounds(gs)
   let rows=list.map(el=>{
      let box=source.clone().applyMatrix4(el.matrix)
      const ball=box.getBoundingSphere(new T.Sphere())
      // Include the actual mesh extent, also for asymmetric crowns.
      return {...el,box:extents(box),bounds:ball}
   })
   dynamic.push({name,list:rows,meshes,min,max,coarse})
 }
 for(const [name,list] of Object.entries(putLists)){
    let [near,dist,far]=limits(name)
    add(name,list,prototypes[name],near,dist,false)
    if(far)add(name,list,geos(low(name,model.lib[name]),assets),dist,far,true)
 }
 model.groups=model.lib=assets.bin=null
 const frustum=new T.Frustum(),clip=new T.Matrix4(),sphere=new T.Sphere()
 const ft=[-5.56,0,4.91,9.9,14.88]
 function collect(cam,eye,pass=0){
    cam.updateMatrixWorld(true);frustum.setFromProjectionMatrix(clip.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
    if(pass===0)occlusion.stage(eye,frustum)
    for(const obj of staticMeshes){
       if(pass===5||pass===6){
          obj.visible=(obj.name.startsWith('25 馆舍/A504')||pass===5&&obj.userData.caseBackdrop)&&obj.userData.kind!=='glass'
          continue
       }
       let visible=true
       if(obj.userData.room){
          let level=obj.userData.level
          let delta=level<0?0:Math.abs(ft[level]+1.7-eye.z)
          visible=(pass<2||pass===4||pass===3&&delta<7.4)&&Math.abs(eye.x)<295&&eye.y>-269&&eye.y<335&&(level<0||delta<20)
       }
       if(obj.userData.far&&pass===1)visible=false
       obj.visible=visible&&(pass!==0||!occlusion.hidden(obj.userData.box))
    }
    for(const {name,list,meshes,min,max,coarse} of dynamic){
       let count=0
       const tree=['乔木','园林木','近郊林','远林'].includes(name)
       if((pass===5||pass===6)&&!/^(书案砚台|单椅|圈椅|盆栽|展室盆托|斜面展柜|印石玻璃柜|大厅盆树|阅览沙发)/.test(name)){
          for(const m of meshes){m.visible=false;m.count=0}
          continue
       }
       const farShadow=pass===2
       const interior=/^(书桌|密架|门禁|洽谈|阅览|单椅|圈椅|吊环|寄存|借还|苏铁|主题书格|文印|盆栽|展室盆托|斜面展柜|印石玻璃柜|书案砚台|会议椅|会议灯盘|会议席|红绒摆件|朗读亭|静音钢琴|龙血树|大厅盆树|新书展架|手绘导览屏|防盗天线|吸顶灯|半球机|方形风口|德字格|共享屏|弧壳椅|学习书柜|报告厅座椅)/.test(name)
       // Retain distant reflected woodland on water and façades.
       if(pass===1&&name.startsWith('林带')&&Math.abs(eye.x)<403&&Math.abs(eye.y-48)<339){
          for(const m of meshes){m.visible=false;m.count=0}
          continue
       }
       if(!(farShadow&&interior))for(const el of list){
           const dx=el.x-eye.x,dy=el.y-eye.y,dz=el.z-eye.z
           let d2=dx*dx+dy*dy+dz*dz
           const tiered=tree||name.startsWith('绿篱')||name.startsWith('书桌')||name.startsWith('密架')
           if(pass>=3&&tiered){
              // The mirror distance includes both halves of the optical path.
              d2=Math.max(d2,el.point.distanceToSquared(cam.position)*1.66)
           }
           if((pass===5||pass===6)&&(d2>26*26||Math.abs(dz)>3.33))continue
           if(pass===3&&interior&&d2>33*33)continue
           if(pass===4&&interior&&Math.abs(dz)>6.9&&d2>32*32)continue
           if(pass>0&&name.startsWith('绿篱'))d2=Math.max(d2,pass===2?1500:0)
           if(tree&&pass>0)d2=Math.max(d2,pass===2?15625:pass===1?1233:148)
           if(d2<min*min||d2>max*max)continue
           if(interior&&Math.abs(dz)>10.7)continue
           if(pass!==6&&!frustum.intersectsSphere(el.bounds))continue
           if(pass===0&&occlusion.hidden(el.box))continue
           for(const ob of meshes)ob.setMatrixAt(count,el.matrix)
           count++
       }
       for(const ob of meshes){ob.count=count;ob.visible=count>0&&(pass!==5&&pass!==6||ob.userData.kind!=='glass');if(count)ob.instanceMatrix.needsUpdate=true}
    }
 }
 return {scene,collect,dynamic,staticMeshes,occlusion}
}

