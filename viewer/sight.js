import * as T from 'three'

// Reject a box only if every point lies behind a single opaque rectangle.
// This applies to the real camera. Reflection and light rays have different clip planes.
export function solidVisibility(source){
 const origin=[0,0,0],active=[]
 let enabled=true,culled=0
 const plates=source.map(([axis,t,a,b,c,d])=>{
   let u=axis===0?1:0,v=axis===2?1:2
   const lo=[],hi=[]
   lo[axis]=hi[axis]=t;lo[u]=a;hi[u]=b;lo[v]=c;hi[v]=d
   return {axis,t,u,v,a,b,c,d,box:new T.Box3(new T.Vector3(...lo),new T.Vector3(...hi))}
 })
 function stage(p,frustum){
   active.length=0;culled=0
   if(!enabled)return
   p.toArray(origin)
   for(const r of plates){
      const depth=r.t-origin[r.axis]
      if(Math.abs(depth)<.04||!frustum.intersectsBox(r.box))continue
      r.s=depth>0?1:-1;r.depth=Math.abs(depth)
      const x=origin[r.u],y=origin[r.v]
      r.L=r.a-x;r.R=r.b-x;r.B=r.c-y;r.T=r.d-y
      const score=(r.b-r.a)*(r.d-r.c)/Math.max(.4,r.box.distanceToPoint(p))**2
      if(score>.001){r.score=score;active.push(r)}
   }
   active.sort((a,b)=>b.score-a.score)
   if(active.length>32)active.length=32
 }
 function hidden(box){
   for(let j=0;j<active.length;j++){
       let {axis,u,v,s,L,R,B,T,depth}=active[j]
       let near=s*(box[s>0?axis:axis+3]-origin[axis])
       if(near<depth+.021)continue
       let far=s*(box[s>0?axis+3:axis]-origin[axis])
       let a=depth/near,b=depth/far
       let left=box[u]-origin[u],right=box[u+3]-origin[u]
       if(left*(left<0?a:b)<=L||right*(right>0?a:b)>=R)continue
       let bot=box[v]-origin[v],top=box[v+3]-origin[v]
       if(bot*(bot<0?a:b)<=B||top*(top>0?a:b)>=T)continue
       culled++
       return true
   }
   return false
 }
 return {stage,hidden,enable:b=>{enabled=b},get culled(){return culled}}
}
export function bounds(batch){
 const b=new T.Box3()
 for(const [kind,g] of batch){
    if(!g.boundingBox)g.computeBoundingBox()
    b.union(g.boundingBox)
 }
 return b
}
export function extents(b){
 return [b.min.x-.016,b.min.y-.016,b.min.z-.016,b.max.x+.016,b.max.y+.016,b.max.z+.016]
}
