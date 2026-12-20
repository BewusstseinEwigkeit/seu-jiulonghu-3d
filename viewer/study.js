import * as T from 'three'

// The writing table is only a few metres across. Capture an interior environment
// and the desk lamp in room coordinates. No half-resolution screen grabs or
// reflection planes pasted onto curved porcelain. Static within each light state.
export function studyUniforms(){
 return {studyLight:{value:new T.Matrix4()},studyMap:{value:null},studyEnvironment:{value:null},studyReady:{value:0}}
}
export function studyLighting(renderer,scene,camera,common,collect,cast){
 const table=new T.Vector3(40.42,18.122,15.772)
 const light=new T.OrthographicCamera(-2.206,2.206,-2.206,2.206,.142,4.785)
 light.position.set(39.325,18.759,17.934)
 light.up.set(0,1,0)
 light.lookAt(table)
 light.updateMatrixWorld(true)
 common.studyLight.value.multiplyMatrices(light.projectionMatrix,light.matrixWorldInverse)
 // A sampler2DShadow cannot be bound to WebGL's ordinary null 2D placeholder.
 // Reuse a valid comparison texture until the desk actually needs its own target.
 common.studyMap.value=common.localDepth.value
 let lamp=null,capture=null,state=-1
 return function update(enabled){
    const p=camera.position
    common.studyReady.value=0
    if(!enabled||p.x<33.186||p.x>45.4||p.y<13.31||p.y>24.77||p.z<14.779||p.z>18.63)return
    if(!lamp){
       lamp=new T.WebGLRenderTarget(1280,1280,{depthBuffer:true})
       lamp.depthTexture=new T.DepthTexture(1280,1280,T.UnsignedIntType)
       lamp.depthTexture.compareFunction=T.LessEqualCompare
       lamp.depthTexture.magFilter=lamp.depthTexture.minFilter=T.LinearFilter
       capture=new T.CubeCamera(.072,58,new T.WebGLCubeRenderTarget(320,{
           minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true}))
       capture.position.set(40.084,17.19,16.261)
       cast(light,lamp,table,5)
       common.studyMap.value=lamp.depthTexture
    }
    if(state!==common.twilight.value){
       common.studyEnvironment.value=null
       collect(camera,table,6)
       capture.update(renderer,scene)
       common.studyEnvironment.value=capture.renderTarget.texture
       state=common.twilight.value
    }
    common.studyReady.value=1
 }
}
