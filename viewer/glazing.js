import * as T from 'three'

// Apertures lie in several planes. Mirror the physical scene in the most visible
// plane and use a continuous edge blend back to the sky outside its footprint.
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const planes=[
 ['y',19.9824,21.48,35.38,15.19,17.59],
 ['y',13.6016,21.48,35.38,15.19,17.59],
 ['x',35.6315,16.36,19.694,15.19,17.59],
 ['y',85.218,-10.908,-7.835,-5.44,-3.35],
 ['y',85.641,7.673,11.523,-5.31,-4.329],
 ['y',19.615,-44.63,-17.346,0,3.45],
 ['y',3.633,-13.6,13.6,0,9.4],['y',2.78,-57,57,-5.56,19.85],
 ['y',93.12,-57,57,-5.56,19.85]
]
for(const s of [-1,1]){
  const lo=(x,y)=>s===1?[x,y]:[-y,-x]
  planes.push(['x',61.95*s,8.4,88.1,-5.56,19.85],['x',95.97*s,32.,64.56,-5.56,14.88],
    ['x',12.56*s,23.79,72.77,-5.56,19.85])
  for(const y of [23.79,72.77])planes.push(['y',y,...lo(12.56,44.62),-5.56,19.85])
  for(const y of [32.08,64.48])planes.push(['y',y,...lo(61.95,95.97),-5.56,14.88])
}
export function paneUniforms(){
 return {paneBackground:{value:null},paneVP:{value:new T.Matrix4()},paneForward:{value:0},caseMap:{value:null},caseVisible:{value:new T.Vector3()},caseEnd:{value:new T.Matrix4()},caseEndX:{value:0},casePos:{value:new T.Matrix4()},caseNeg:{value:new T.Matrix4()},windowMap:{value:null},windowPlane:{value:new T.Vector4()},windowClip:{value:new T.Matrix4()},windowMix:{value:0}}
}
export function glazing(renderer,scene,camera,common,collect){
 const rt=new T.WebGLRenderTarget(540,320,{depthBuffer:true,minFilter:T.LinearFilter,magFilter:T.LinearFilter})
 const cam=camera.clone(),pos=V(),n=V(),up=V(),eye=camera.position
 const clip=new T.Plane(),cv=new T.Vector4(),frustumCorner=new T.Vector4()
 const before=V(1000),dir=V(),lastForward=V()
 let lastPlane=null,lastTime=-1200,lastNight=false,state=null
 function resize(w,h){
   const scale=Math.min(.633,1320/w)
   rt.setSize(Math.floor(w*scale),Math.floor(h*scale));lastPlane=null
 }
 function choose(){
   let best=-1,chosen=null
   for(let row of planes){
     const [axis,value,l,r,b,t]=row
     if(b>15&&(eye.z<14.73||eye.z>18.46||eye.x<17.1||eye.x>41||eye.y<13||eye.y>22))continue
     const dx=value-eye[axis],comp=axis==='x'?'y':'x'
     if(Math.abs(dx)>104||Math.abs(dx)<.092||dir[axis]*dx<0||Math.abs(dir[axis])<.064)continue
     const dist=dx/dir[axis],at=eye[comp]+dir[comp]*dist,z=eye.z+dir.z*dist
     const miss=Math.hypot(Math.max(0,l-at,at-r),Math.max(0,b-z,z-t))
     const size=Math.tan(camera.fov*.00872665)*dist
     if(miss>size*1.41||dist>150)continue
     const score=(.31+.69*Math.abs(dir[axis]))/(1+dist*.061+miss*2.18)
     if(score>best){best=score;chosen=row}
   }
   return chosen
 }
 function update(time,moving,sample,enabled){
   common.windowMix.value=0
   if(!enabled||eye.z>34||Math.abs(eye.x)>190||eye.y< -140||eye.y>211)return
   camera.getWorldDirection(dir)
   const row=choose()
   if(!row)return
   const [axis,value]=row
   const d=eye[axis]-value
   const night=common.twilight.value
   if(lastPlane===row&&lastNight===night&&Math.sign(state)===Math.sign(d)&&
       (sample>0||(moving&&time-lastTime<66&&before.distanceToSquared(eye)<.45&&dir.dot(lastForward)>.992))){
      common.windowMix.value=1;return
   }
   n.set(0,0,0);n[axis]=Math.sign(d)
   pos.copy(eye);pos[axis]=2*value-eye[axis]
   cam.position.copy(pos)
   up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(n)
   cam.up.copy(up);cam.lookAt(pos.add(dir.clone().reflect(n)))
   cam.aspect=camera.aspect;cam.fov=camera.fov;cam.updateProjectionMatrix();cam.updateMatrixWorld()
   // Offset the clip plane past the face of the glazing to avoid self-reflection.
   const h=value*n[axis]
   clip.set(n,-h-.063).applyMatrix4(cam.matrixWorldInverse)
   cv.set(clip.normal.x,clip.normal.y,clip.normal.z,clip.constant)
   const m=cam.projectionMatrix.elements
   frustumCorner.set(Math.sign(cv.x)/m[0],Math.sign(cv.y)/m[5],-1,(1+m[10])/m[14])
   const denom=cv.dot(frustumCorner)
   if(denom<.0001)return
   cv.multiplyScalar(2/denom)
   m[2]=cv.x;m[6]=cv.y;m[10]=cv.z+1;m[14]=cv.w
   common.windowClip.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
   common.windowPlane.value.set(n.x,n.y,n.z,-h)
   common.windowMap.value=null
   collect(cam,eye,4)
   renderer.setRenderTarget(rt);renderer.render(scene,cam)
   common.windowMap.value=rt.texture;common.windowMix.value=1
   lastPlane=row;state=d;lastNight=night;lastTime=time;lastForward.copy(dir);before.copy(eye)
 }
 return {update,resize}
}

// Both banks of the glazed display case have independent, tilted mirror planes.
// Allocate one split colour/depth buffer only on entry. Rendering a pane never
// samples the target being written. The diffuse illumination stays in world space.
export function displayCases(renderer,scene,camera,common,collect){
 const eye=camera.position,cam=camera.clone(),dir=V(),up=V(),to=V(),before=V(1e6),last=V()
 const mask=new T.Vector3(),corner=new T.Vector4(),cp=new T.Vector4(),clip=new T.Plane()
 const banks=[-1,1].map(s=>{
    const normal=V(0,s*Math.sin(.593),Math.cos(.593))
    const point=V(27.911,16.777+s*.401,15.878).addScaledVector(normal,.004)
    return {normal,h:point.dot(normal),clip:s<0?common.caseNeg:common.casePos}
 })
 const frustum=new T.Frustum(),matrix=new T.Matrix4()
 const bounds=new T.Box3(V(22.767,16.05,15.647),V(33.054,17.5,16.113))
 // Inside the row there is no sightline through the join between two carcasses.
 // Only the single outer end facing the eye needs the third tile.
 const ends=[-1,1].map(s=>{
    const x=s<0?24.054-1.252:31.77+1.252
    return {x,normal:V(s,0,0),h:s*x,clip:common.caseEnd,
            box:new T.Box3(V(x-.008,16.082,15.638),V(x+.008,17.469,16.082))}
 })
 let rt=null,width=4,height=4,stamp=-1000,night=-1
 function resize(w,h){
    const scale=Math.min(.937,1500/w,renderer.capabilities.maxTextureSize/(3*w),987/h)
    width=Math.max(4,Math.round(w*scale));height=Math.max(4,Math.round(h*scale))
    if(rt)rt.setSize(3*width,height)
    night=-1
 }
 function update(time,moving,sample,enabled){
    if(!enabled||eye.x<17.32||eye.x>39.9||eye.y<13.34||eye.y>21.4||eye.z<15.41||eye.z>18.38)return
    frustum.setFromProjectionMatrix(matrix.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
    if(!frustum.intersectsBox(bounds))return
    camera.getWorldDirection(dir)
    if(rt&&night===common.twilight.value&&(sample>0||
         moving&&time-stamp<44&&dir.dot(last)>.997&&before.distanceToSquared(eye)<.021)){
       common.caseVisible.value.copy(mask)
       return
    }
    if(!rt){
       rt=new T.WebGLRenderTarget(width*3,height,{depthBuffer:true,minFilter:T.LinearFilter,magFilter:T.LinearFilter})
       rt.scissorTest=true
    }
    mask.set(0,0,0);common.caseMap.value=null
    const end=ends[Number(eye.x>27.91)]
    common.caseEndX.value=end.x
    for(let i=0;i<3;i++){
       if(i===2&&!frustum.intersectsBox(end.box))continue
       const {normal:n,h,clip:proj}=i===2?end:banks[i]
       const d=n.dot(eye)-h
       if(d<.014)continue
       cam.position.copy(eye).addScaledVector(n,-2*d)
       up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(n)
       cam.up.copy(up);cam.lookAt(to.copy(dir).reflect(n).add(cam.position))
       cam.aspect=camera.aspect;cam.fov=camera.fov;cam.updateProjectionMatrix();cam.updateMatrixWorld()
       clip.set(n,-h-.004).applyMatrix4(cam.matrixWorldInverse)
       cp.set(clip.normal.x,clip.normal.y,clip.normal.z,clip.constant)
       const m=cam.projectionMatrix.elements
       corner.set(Math.sign(cp.x)/m[0],Math.sign(cp.y)/m[5],-1,(1+m[10])/m[14])
       const denom=cp.dot(corner)
       if(denom<.0001)continue
       cp.multiplyScalar(2/denom)
       m[2]=cp.x;m[6]=cp.y;m[10]=cp.z+1;m[14]=cp.w
       proj.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
       rt.viewport.set(width*i,0,width,height)
       rt.scissor.copy(rt.viewport)
       collect(cam,eye,5)
       renderer.setRenderTarget(rt);renderer.render(scene,cam)
       mask.setComponent(i,1)
    }
    common.caseMap.value=rt.texture;common.caseVisible.value.copy(mask)
    before.copy(eye);last.copy(dir);night=common.twilight.value;stamp=time
 }
 return {update,resize}
}

