import * as T from 'three'
import {materials,dome} from './surfaces.js'
import {studyUniforms,studyLighting} from './study.js'
import {sceneData} from './geometry.js'
import {glazing,paneUniforms,displayCases} from './glazing.js'
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const postVS='varying vec2 coord;void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}'
const postFS=/*glsl*/`
uniform sampler2D photo;
uniform sampler2D depthMap;
uniform vec2 pixel;
uniform vec2 ray;
uniform vec2 clip;
uniform float sharpen;
uniform float grain;
uniform float weight;
uniform float jitter;
uniform float twilight;
varying vec2 coord;
float front(vec2 uv){
 float z=texture(depthMap,uv).x;
 return (clip.x*clip.y)/(clip.y-z*(clip.y-clip.x));
}
float hash(vec2 p){
 vec3 c=fract(vec3(p.xyx)*.1031);
 c+=dot(c,c.yzx+33.33);return fract((c.x+c.y)*c.z);
}
vec3 positionAt(vec2 uv){return vec3((uv*2.-1.)*ray,-1.)*front(uv);}
float luma(vec3 x){return dot(x,vec3(.299,.587,.114));}
void main(){
 vec2 uv=coord;
 vec3 col=texture(photo,uv).rgb;
 vec3 pos=positionAt(uv);
 float dz=-pos.z;
 float random=hash(gl_FragCoord.xy+jitter*9.13);
 vec3 border=texture(photo,uv+vec2(pixel.x,0.)).rgb+texture(photo,uv-vec2(pixel.x,0.)).rgb+
       texture(photo,uv+vec2(0.,pixel.y)).rgb+texture(photo,uv-vec2(0.,pixel.y)).rgb;
 col=clamp(col+sharpen*(col-.25*border),0.,1.);
 if(dz<202.){
   vec2 dx=vec2(pixel.x,0.),dy=vec2(0.,pixel.y);
   vec3 x1=positionAt(uv+dx)-pos,x2=pos-positionAt(uv-dx);
   vec3 y1=positionAt(uv+dy)-pos,y2=pos-positionAt(uv-dy);
   vec3 N=normalize(cross(abs(x1.z)<abs(x2.z)?x1:x2,abs(y1.z)<abs(y2.z)?y1:y2));
   float occ=0.;
   float radius=clamp(.26+dz*.023,.21,2.716);
   float phase=random*6.28318;
   vec2 v=vec2(cos(phase),sin(phase));
   float r=min(.127,radius/(dz*ray.y*2.));
   for(int i=0;i<14;i++){
      v=mat2(-.73737,.67549,-.67549,-.73737)*v;
      float u=(float(i)+.66)/14.;
      vec2 delta=v*vec2(pixel.x/pixel.y,1.)*(r*u*u+pixel.y*1.5);
      vec3 dir=positionAt(uv+delta)-pos;
      float l=length(dir);
      float ao=max(0.,dot(N,dir)-(.0017+dz*.00013))/max(.0001,l);
      occ+=ao*max(0.,1.-l/radius);
   }
   col*=1.-min(.39,occ*.088)*(1.-smoothstep(115.,202.,dz));
 }
 vec2 bloomOffset=pixel*3.42;
 vec3 bloom=texture(photo,uv+vec2(bloomOffset.x,0.)).rgb+texture(photo,uv-vec2(bloomOffset.x,0.)).rgb+
            texture(photo,uv+vec2(0.,bloomOffset.y)).rgb+texture(photo,uv-vec2(0.,bloomOffset.y)).rgb;
 col+=max(vec3(0.),.25*bloom-.805)*(.047+.51*twilight);
 if(twilight>.5){
    vec3 halo=vec3(0.);
    for(int i=0;i<12;i++){
      float a=2.4*float(i);vec2 u=vec2(cos(a),sin(a))*(2.6+float(i)*.93);
      halo+=max(texture(photo,uv+pixel*u).rgb-.759,vec3(0.));
    }
    col+=halo*vec3(.077,.061,.041);
 }
 col*=1.-.148*dot(uv-.5,uv-.5);
 float l=luma(col);
 col=mix(vec3(l),col,.922);
 col=(col-.473)*1.034+.473;
 col+=vec3(.012,.009,.002)*l+vec3(.006,.009,.014)*(1.-l);
 col+=grain*(random-.5);
 gl_FragColor=vec4(col,weight);
}`
function target(x,y,ms=0,compare=false){
 const rt=new T.WebGLRenderTarget(x,y,{samples:ms,depthBuffer:true,stencilBuffer:false,generateMipmaps:false})
 rt.depthTexture=new T.DepthTexture(x,y,T.UnsignedIntType)
 if(compare){
   rt.depthTexture.compareFunction=T.LessEqualCompare
   rt.depthTexture.magFilter=rt.depthTexture.minFilter=T.LinearFilter
 }
 return rt
}
function lanterns(model){
 const side=1024,buf=new Uint8Array(side*side)
 function light(x,y,rx,ry,intensity){
   const xx=x*2+side/2,yy=y*2+side/2
   for(let j=Math.max(0,Math.floor(yy-ry*5));j<Math.min(side,yy+ry*5);j++){
      for(let i=Math.max(0,Math.floor(xx-rx*5));i<Math.min(side,xx+rx*5);i++){
        let d=((i-xx)/(2*rx))**2+((j-yy)/(2*ry))**2
        let idx=j*side+i;buf[idx]=Math.min(255,buf[idx]+intensity*255*Math.exp(-1.111*d))
      }
   }
 }
 for(const g of Object.values(model.groups))for(const [n,x,y]of g.puts)if(n==='步道灯')light(x,y,6.4,6.4,.782);else if(n==='灯柱')light(x,y,1.93,1.93,.49)
 for(let x of [-10.56,10.56])for(let y=-21;y<0;y+=3.19)light(x,y,1.338,2.217,.57)
 for(let x=-11;x<12;x+=3.83)light(x,-1.484,3.858,5.613,.64)
 light(0,95.66,5.275,6.422,.881)
 for(let x of [-96,96])light(x,48.28,6.41,5.985,.789)
 for(let y of [112.6,134.6])light(0,y,4.819,5.41,.413)
 const tx=new T.DataTexture(buf,side,side,T.RedFormat,T.UnsignedByteType)
 tx.magFilter=tx.minFilter=T.LinearFilter;tx.needsUpdate=true;return tx
}
export async function engine(a,canvas,status){
 const renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:false})
 renderer.autoClear=true;renderer.info.autoReset=false
 renderer.setClearColor(0xbac4cd)
 const gl=renderer.getContext()
 renderer.debug.onShaderError=(ctx,program,vs,fs)=>{
   const detail=[ctx.getProgramInfoLog(program),ctx.getShaderInfoLog(vs),ctx.getShaderInfoLog(fs)].filter(Boolean).join(' ')
   throw new Error('渲染器编译失败，'+detail.slice(0,540))
 }
 const driver=gl.getExtension('WEBGL_debug_renderer_info')
 let gpu=driver?gl.getParameter(driver.UNMASKED_RENDERER_WEBGL):''
 const fallback=/swiftshader|llvmpipe|software/i.test(gpu)
 const mobile=matchMedia('(pointer:coarse)').matches
 let high=!fallback&&!mobile
 const camera=new T.PerspectiveCamera(58,1,.102,1850)
 camera.up.set(0,0,1)
 const sunlight=V(-.684,-.874,.719).normalize()
 const nearRes=high?3072:1536,wideRes=high?4096:2048
 const nearMap=target(nearRes,nearRes,0,true),wideMap=target(wideRes,wideRes,0,true)
 const common={...paneUniforms(),...studyUniforms(),
   twilight:{value:0},street:{value:lanterns(a.model)},mirrorZ:{value:-100},ev:{value:1.079},sun:{value:sunlight},localShadow:{value:new T.Matrix4()},landShadow:{value:new T.Matrix4()},
   invRes:{value:new T.Vector2(1/nearRes,1/wideRes)},localDepth:{value:nearMap.depthTexture},landDepth:{value:wideMap.depthTexture},
   planar:{value:null},mirrorClip:{value:new T.Matrix4()},reflecting:{value:0},clockT:{value:0}
 }
 const {mats,depth}=materials(a,common)
 const data=await sceneData(a,mats,status)
 const {scene,collect}=data
 const background=dome(a,common);scene.add(background)
 function relight(evening){
   common.twilight.value=evening?1:0
   for(const m of [...Object.values(mats),background.material])m.uniforms.env.value=evening?a.evening:a.sky
   mirrorReady=false
 }
 const nearSun=new T.OrthographicCamera(-36,36,36,-36,1,284)
 const wideSun=new T.OrthographicCamera(-222,222,222,-222,1,932)
 let anchored=V(1e5,0,0),landStatic=false,initial=true
 const mirrorCam=camera.clone(),waterRT=new T.WebGLRenderTarget(840,476,{depthBuffer:true})
 let output=target(4,4,high?4:0)
 const pass=new T.Scene(),flat=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const uniforms={twilight:common.twilight,weight:{value:1},jitter:{value:0},photo:{value:output.texture},depthMap:{value:output.depthTexture},pixel:{value:new T.Vector2(1,1)},
        clip:{value:new T.Vector2(camera.near,camera.far)},ray:{value:new T.Vector2(1,1)},sharpen:{value:high?.035:.038},grain:{value:.012}}
 const rect=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms,vertexShader:postVS,fragmentShader:postFS,depthTest:false,depthWrite:false,transparent:true,blending:T.NormalBlending}))
 rect.frustumCulled=false;pass.add(rect)
 const accum=new T.WebGLRenderTarget(8,8,{depthBuffer:false,stencilBuffer:false})
 const screen=new T.Scene()
 const passThrough=new T.Mesh(rect.geometry,new T.ShaderMaterial({vertexShader:postVS,fragmentShader:'varying vec2 coord;uniform sampler2D src;void main(){gl_FragColor=vec4(texture(src,coord).rgb,1.);}',uniforms:{src:{value:accum.texture}},depthWrite:false,depthTest:false}))
 passThrough.frustumCulled=false;screen.add(passThrough)
 // Copy only the resolved colour buffer. Use the existing multisample depth
 // for the panel overlay; no second opaque scene traversal or per-pixel ray march.
 const panes=scene.children.filter(o=>o.userData.kind==='glass'&&o.name==='斜面展柜本体')
 for(const pane of panes)pane.layers.enable(1)
 let backing,refraction=false
 function drawScene(){
   const blocked=common.caseVisible.value.lengthSq()<.5
   const inset=high&&!blocked&&panes.some(o=>o.visible&&o.count>0)
   refraction=inset
   if(inset)for(const pane of panes)pane.visible=false
   renderer.setRenderTarget(output);renderer.render(scene,camera)
   if(!inset)return
   if(!backing)backing=new T.WebGLRenderTarget(width,height,{depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter})
   backing.setSize(width,height)
   passThrough.material.uniforms.src.value=output.texture
   renderer.setRenderTarget(backing);renderer.render(screen,flat)
   passThrough.material.uniforms.src.value=accum.texture
   const mask=camera.layers.mask
   common.paneBackground.value=backing.texture
   common.paneVP.value.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
   common.paneForward.value=1
   mats.glass.depthWrite=true
   renderer.autoClear=false
   camera.layers.set(1)
   for(const pane of panes)pane.visible=pane.count>0
   renderer.setRenderTarget(output);renderer.render(scene,camera)
   renderer.autoClear=true;camera.layers.mask=mask
   mats.glass.depthWrite=false
   common.paneForward.value=0
   common.paneBackground.value=null
 }
 const study=studyLighting(renderer,scene,camera,common,collect,depthOnly)
 const cases=displayCases(renderer,scene,camera,common,collect)
 const windows=glazing(renderer,scene,camera,common,collect)
 let width,height
 function resize(){
   const w=canvas.clientWidth||innerWidth,h=canvas.clientHeight||innerHeight
   let scale=Math.min(devicePixelRatio,high?1.6:1.1,Math.sqrt((high?3490000:1060000)/(w*h)))
   width=Math.max(4,Math.round(w*scale));height=Math.max(4,Math.round(h*scale))
   renderer.setSize(width,height,false)
   camera.aspect=width/height;camera.updateProjectionMatrix()
   windows.resize(width,height);cases.resize(width,height)
   output.setSize(width,height);accum.setSize(width,height);waterRT.setSize(Math.max(4,Math.floor(width*.57)),Math.max(4,Math.floor(height*.57)))
   uniforms.pixel.value.set(1/width,1/height)
 }
 resize()
 function cast(cam,target,at,local){
    cam.position.copy(sunlight).multiplyScalar(local?141:465).add(at);cam.up.set(0,0,1);cam.lookAt(at)
    cam.updateMatrixWorld(true)
    const matrix=local?common.localShadow:common.landShadow
    matrix.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
    depthOnly(cam,target,at,local?1:2)
 }
 function depthOnly(cam,target,at,pass){
    collect(cam,at,pass)
    background.visible=false
    for(const m of scene.children){
      if(!m.visible)continue
      const k=m.userData.kind
      if(k==='glass'||k==='water'||k==='signs')m.visible=false
      else m.material=depth[k]
    }
    renderer.setRenderTarget(target);renderer.render(scene,cam)
    for(const m of scene.children){
      if(m!==background)m.material=mats[m.userData.kind]
    }
    background.visible=true
 }
 let lastMirror=-1000,mirrorReady=false,prevReflection=null
 function reflection(z,time){
   const eye=camera.position,dir=camera.getWorldDirection(V()),up=V(0,1,0).applyQuaternion(camera.quaternion)
   mirrorCam.position.set(eye.x,eye.y,2*z-eye.z)
   dir.z*=-1;up.z*=-1;mirrorCam.up.copy(up)
   mirrorCam.lookAt(mirrorCam.position.clone().add(dir))
   mirrorCam.aspect=camera.aspect;mirrorCam.fov=camera.fov;mirrorCam.updateProjectionMatrix()
   mirrorCam.updateMatrixWorld()
   // Oblique near clip keeps the reflected image above the reflecting plane.
   // At most 16 mm of terrazzo, nosing and metal joint lie above the storey datum.
   // Clip above these coplanar faces to stop the floor occluding its own reflection.
   const cp=new T.Plane(V(0,0,1),-z-(z>=-5.56?.024:.002)).applyMatrix4(mirrorCam.matrixWorldInverse)
   const cv=new T.Vector4(cp.normal.x,cp.normal.y,cp.normal.z,cp.constant)
   const m=mirrorCam.projectionMatrix.elements
   const q=new T.Vector4((Math.sign(cv.x)+m[8])/m[0],(Math.sign(cv.y)+m[9])/m[5],-1,(1+m[10])/m[14])
   cv.multiplyScalar(2/cv.dot(q))
   m[2]=cv.x;m[6]=cv.y;m[10]=cv.z+1;m[14]=cv.w
   common.mirrorZ.value=z
   common.mirrorClip.value.multiplyMatrices(mirrorCam.projectionMatrix,mirrorCam.matrixWorldInverse)
   collect(mirrorCam,eye,3)
   for(const ob of scene.children)if(ob.userData.kind==='water')ob.visible=false
   common.planar.value=null
   renderer.setRenderTarget(waterRT);renderer.render(scene,mirrorCam)
   common.planar.value=waterRT.texture;common.reflecting.value=1;lastMirror=time;mirrorReady=true;prevReflection=z
 }
 const testPoint=V(),mid=V(0,27,1.6),beam=V()
 let last={draws:0,triangles:0}
 const sequence=[[0,0],[-.413,.267],[.251,-.396],[.375,.169],[-.193,-.176],[-.315,-.413],[.119,.428],[.06,-.053],[.48,-.184]]
 function paint(time=performance.now(),moving=false,sample=0){
    renderer.info.reset()
    const at=camera.position
    camera.updateMatrixWorld()
    if(!landStatic){cast(wideSun,wideMap,mid,false);landStatic=true}
    let t=Math.tan(camera.fov*Math.PI/360);uniforms.ray.value.set(t*camera.aspect,t)
    camera.getWorldDirection(beam)
    testPoint.copy(at).addScaledVector(beam,8.2)
    if(anchored.distanceToSquared(testPoint)>17.5**2){
       anchored.copy(testPoint);cast(nearSun,nearMap,anchored,true)
    }
    let x=at.x,y=at.y,z=at.z
    let waterZ=null
    if(z<38&&z>-6.08&&x< -110&&x>-470&&y> -95&&y<215)waterZ=-6.107
    if(z<30&&z> -6.24&&y< -68&&y> -194&&Math.abs(x)<222)waterZ=-6.362
    if(z<15&&z> -5.35&&Math.abs(x)<24&&y>101&&y<157)waterZ=-5.306
    if(z<19&&z> -5.34&&Math.abs(x)>13&&Math.abs(x)<45&&y>32&&y<70)waterZ=-5.399
    if(waterZ===null&&common.twilight.value>.5&&z<16.6){
       if(y<3.65)waterZ=(Math.abs(x)<14.55&&y>-10.2&&z>.03)?0:-5.576
       else if(y>93.12||Math.abs(x)>96.21)waterZ=-5.595
    }
    if(waterZ===null&&high&&z<19.7&&y>2.85&&y<94&&Math.abs(x)<96&&(y<23.79||y>72.77||Math.abs(x)<12.56||Math.abs(x)>44.62))waterZ=z<0?-5.56:z<4.9?0:z<9.89?4.91:z<14.85?9.90:14.88
    if(high&&x>64.681&&x<71.781&&y>39.58&&y<56.316&&z>1.03&&z<3.336)waterZ=.666
    common.reflecting.value=0
    common.windowMix.value=0
    common.caseVisible.value.set(0,0,0)
    common.ev.value=.879+Math.max(0,Math.min(1,(44.7-Math.abs(y-48.28))*.114))*Math.max(0,Math.min(1,(61.45-Math.abs(x))*.19))*(z<19.3?.243:0)
    study(high)
    if(waterZ!==null&&(z-waterZ<.043||beam.z>Math.sin(.5*camera.fov*Math.PI/180)+.014))waterZ=null
    if(waterZ!==null&&!fallback){
       if(!sample&&(!mirrorReady||prevReflection!==waterZ||time-lastMirror>110||!moving))reflection(waterZ,time)
       else if(mirrorReady&&prevReflection===waterZ)common.reflecting.value=1
    }
    const reflecting=common.reflecting.value;common.reflecting.value=0
    cases.update(time,moving,sample,high)
    windows.update(time,moving,sample,high)
    common.reflecting.value=reflecting
    if(sample)camera.setViewOffset(width,height,sequence[sample][0],sequence[sample][1],width,height)
    if(!sample)common.clockT.value=time*.001
    collect(camera,at,0)
    drawScene()
    if(sample)camera.clearViewOffset()
    uniforms.weight.value=1/(sample+1);uniforms.jitter.value=sample
    renderer.autoClear=!sample
    renderer.setRenderTarget(accum);renderer.render(pass,flat)
    renderer.autoClear=true
    renderer.setRenderTarget(null);renderer.render(screen,flat)
    last={refraction,planes:common.caseVisible.value.toArray(),occluded:data.occlusion.culled,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,width,height,gpu,
          textures:renderer.info.memory.textures,geometries:renderer.info.memory.geometries}
    initial=false
 }
 function quality(up){
    high=up
    if(!high&&backing){backing.dispose();backing=null}
    output.dispose();output=target(4,4,up?4:0)
    uniforms.photo.value=output.texture;uniforms.depthMap.value=output.depthTexture;resize()
 }
 return {paint,resize,camera,renderer,quality,relight,occlusion:data.occlusion,get high(){return high},get stats(){return last},get software(){return fallback}}
}

