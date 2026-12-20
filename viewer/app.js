import * as T from 'three'
import {getAssets} from './assets.js'
import {engine} from './renderer.js'
import {Walking,HEIGHT} from './walk.js'
const $=id=>document.getElementById(id)
const clamp=(x,a,b)=>Math.min(b,Math.max(x,a))
const dir=new T.Vector3(),tmp=new T.Vector3(),target=new T.Vector3(0,40,4.6)
const PI=Math.PI,walkZ=-5.56+HEIGHT
let step=0
function status(text){
 $('status').textContent=text
 $('meter').firstElementChild.style.width=Math.min(96,6+12*(++step))+'%'
}
let toastTimer
function toast(text,dur=1800){
 $('toast').textContent=text;$('toast').classList.add('show')
 clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').classList.remove('show'),dur)
}
async function boot(){
 const start=performance.now(),canvas=$('view')
 if(!canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'}))throw Error('此窗口没有启用 WebGL 2。请用本机 Chrome 或 Edge 打开。')
 const assets=await getAssets(status)
 const e=await engine(assets,canvas,status)
 const model=assets.model,w=new Walking(model),cam=e.camera
 const keys=new Set(),floorButtons=Array.from($('floors').children),stick={x:0,y:0}
 const names=['walk','fly','orbit']
 let mode='walk',pitch=0,yaw=0,range=210,panel=null,dirty=true,last=performance.now(),prevMotion=false,snapshot=false,ready=false
 let submissions=0
 let currentEye=[0,-36,walkZ],lastDraw=0,fpst0=0,renders=0,frameTime=0,initialTitle='',activeView=0
 let sample=0,moved=false
 const pos=cam.position
 const directions=()=>{
  const c=Math.cos(pitch)
  dir.set(Math.sin(yaw)*c,Math.cos(yaw)*c,Math.sin(pitch))
  if(mode==='orbit')pos.copy(target).addScaledVector(dir,-range)
  cam.lookAt(tmp.copy(pos).add(dir))
 }
 function lookAt(a,b,c){
   let x=a-pos.x,y=b-pos.y,z=c-pos.z
   yaw=Math.atan2(x,y);pitch=Math.atan2(z,Math.hypot(x,y))
 }
 function changeMode(m,show=true){
   const before=mode
   if(m!==mode)initialTitle=''
   mode=m
   for(const name of names)$(name).classList.toggle('active',name===m)
   if(m==='orbit'){
      let d=pos.distanceTo(target)
      if(d<116){pos.set(114,-140,88);d=pos.distanceTo(target)}
      range=clamp(d,22,556)
      lookAt(...target.toArray());pitch=clamp(pitch,-1.509,-.029)
   }
   if(m==='walk'&&before!==m){
      let [x,y,z]=w.find(pos.x,pos.y,pos.z-HEIGHT)
      pos.set(x,y,z);pitch=clamp(pitch,-.54,.54)
   }
   if(show){
      zoom(m==='orbit'?50:59)
      toast(m==='orbit'?'拖动绕楼，滚轮拉近或拉远':m==='fly'?'自由飞行    E 上升    Q 下降':'步行模式    走向台阶即可上下楼')
   }
   $('hint').innerHTML=m==='orbit'?'拖动环绕　　 滚轮缩放　　 <b>F</b>　自由飞行':
      m==='walk'?'<b>W A S D</b>　移动　　 拖动环顾　　 <b>Shift</b>　加速':'<b>W A S D</b>　移动　　 <b>E / Q</b>　升降　　 拖动环顾'
   dirty=true
 }
 function zoom(fov){cam.fov=clamp(fov,24,88);cam.updateProjectionMatrix();dirty=true}
 function go(i,tell=false){
   const [title,p,q,f,m]=model.views[i]
   keys.clear();panelSet(null);changeMode(m?'fly':'walk',false)
   pos.fromArray(p)
   if(!m)pos.fromArray(w.find(p[0],p[1],p[2]-HEIGHT))
   lookAt(...q);zoom(f)
   directions();activeView=i;initialTitle=title;dirty=true
   if(tell)toast(title)
   return e.stats
 }
 function levelChange(idx){
    keys.clear();panelSet(null);changeMode('walk',false)
    pos.set(0,12.163,w.levels[idx]+HEIGHT)
    lookAt(0,44,pos.z+(idx===1?2.063:0));zoom(61)
    initialTitle='';activeView=-1;dirty=true
    toast((idx+1)+'F   '+['北门与新书阅览','南门与综合服务','报刊、艺术与研讨','科技与外文图书','自修与校友文库'][idx])
 }
 function tickHud(){
    const floor=w.levels.findLastIndex(z=>z+.601<=pos.z)
    const lbl=initialTitle||w.describe(pos.x,pos.y,pos.z)
    if(lbl!==$('where').textContent)$('where').textContent=lbl
    floorButtons.forEach((b,i)=>b.classList.toggle('active',mode==='walk'&&i===floor&&Math.abs(pos.x)<97&&pos.y>0&&pos.y<96))
 }
 function panelSet(id){
    panel=id;keys.clear()
    if(document.pointerLockElement)document.exitPointerLock()
    for(let k of ['locations','guide'])$(k).hidden=panel!==k
    $('drawer').setAttribute('aria-expanded',id==='locations')
    document.body.classList.toggle('panel',!!panel)
 }
 function toggleClean(){
    panelSet(null)
    const on=document.body.classList.toggle('clean')
    $('return').tabIndex=on?0:-1
    if(!on)tickHud()
 }
 function draw(t,motion,iter=0){
   sample=iter;directions();e.paint(t,motion,iter);tickHud()
   renders++;submissions++;lastDraw=t
   if(fpst0===0)fpst0=t
   if(t-fpst0>750){frameTime=(t-fpst0)/Math.max(1,renders);fpst0=t;renders=0}
   if(snapshot&&(motion||!e.high||sample>=8)){
      canvas.toBlob(blob=>{
          if(!blob)return
          let a=document.createElement('a')
          a.download='李文正图书馆·'+$('where').textContent.replaceAll('/','')+'.png'
          a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4800)
      },'image/png')
      snapshot=false
   }
 }
 function turn(x,y){
   yaw+=x;pitch=clamp(pitch-y,-1.543,mode==='orbit'?-.018:1.543)
   initialTitle='';dirty=true
 }
 function travel(f,b,z){
   let x=pos.x,y=pos.y,h=pos.z
   if(mode==='orbit'){
     range=clamp(range-f*4,14,570)
     turn(b*.064,z*.049)
   }else if(mode==='walk'){
     let dx=f*Math.sin(yaw)+b*Math.cos(yaw),dy=f*Math.cos(yaw)-b*Math.sin(yaw)
     pos.fromArray(w.move(x,y,h,dx,dy))
   }else{
     pos.x=clamp(x+f*Math.sin(yaw)*Math.cos(pitch)+b*Math.cos(yaw),-535,535)
     pos.y=clamp(y+f*Math.cos(yaw)*Math.cos(pitch)-b*Math.sin(yaw),-471,503)
     pos.z=clamp(h+f*Math.sin(pitch)+z,-5.368,364)
   }
   dirty=true;initialTitle=''
 }
 function tick(t){
   let dt=Math.min(.1,(t-last)/1000);last=t
   let active=false
   if(!panel&&ready){
     const k=(...buttons)=>buttons.some(name=>keys.has(name))?1:0
     let speed=(mode==='walk'?2.65:mode==='fly'?9.35:18)*(k('ShiftLeft','ShiftRight')?(mode==='walk'?2.79:3.78):1)
     let f=k('KeyW','ArrowUp')-k('KeyS','ArrowDown')-stick.y,b=k('KeyD')-k('KeyA')+stick.x
     let rise=k('KeyE','Space')-k('KeyQ','KeyC')
     let right=k('ArrowRight')-k('ArrowLeft')
     if(right){turn(right*dt*1.461,0);active=true}
     let fac=speed*dt/Math.max(1,Math.hypot(f,b,rise))
     if(b||f||rise){travel(f*fac,b*fac,rise*fac);active=true}
   }
   if(dirty||prevMotion||active){
     draw(t,active||moved);dirty=false
   }else if(e.high&&sample<8&&!document.hidden){draw(t,false,sample+1)}else if(!document.hidden&&!panel&&t-lastDraw>133&&((pos.y< -78&&pos.y> -157)||(pos.x< -109&&pos.x> -300))&&pos.z<8&&!e.high)draw(t,true)
   prevMotion=active||moved;moved=false;requestAnimationFrame(tick)
 }
 let night=false
 function relight(){
    night=!night;e.relight(night)
    $('evening').textContent=night?'天晴':'入夜'
    $('evening').setAttribute('aria-pressed',night)
    toast(night?'雨后 · 暮色':'初晴 · 午后');dirty=true
 }
 $('evening').onclick=relight
 function snap(){snapshot=true;dirty=true}
 function chooseMode(m){keys.clear();changeMode(m)}
 function quality(){e.quality(!e.high);$('quality').textContent=e.high?'精细':'流畅';dirty=true;toast(e.high?'精细画质':'流畅画质')}
 $('quality').textContent=e.high?'精细':'流畅'
 $('quality').onclick=quality
 $('save').onclick=snap
 $('fullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('可使用浏览器全屏查看')}}
 document.onfullscreenchange=()=>{$('fullscreen').textContent=document.fullscreenElement?'退出全屏':'全屏'}
 $('help').onclick=()=>panelSet(panel?'':'guide')
 $('hide').onclick=()=>{toggleClean()}
 $('return').onclick=toggleClean
 $('drawer').onclick=()=>panelSet('locations')
 for(const m of names)$(m).onclick=()=>chooseMode(m)
 for(const el of document.querySelectorAll('.close'))el.onclick=()=>panelSet(null)
 for(const [i,b] of floorButtons.entries())b.onclick=()=>levelChange(i)
 for(let [section,indices] of [['馆舍与广场',[0,21,1,2,6,22,7,8]],['在馆内',[3,27,35,36,37,4,5,23,28,42,15,26,16,17,18,46,47]],['研习与馆藏',[44,45,38,39,40,41,19,43,48,49,50,51,52,53,54]],['饭牛草堂',[57,55,59,60,63,61,64,65,68,62,67,56,58,66]],['西廊与展览',[29,30,31,32,33,34]],['湖岸与校园',[9,20,25,10,14,11,24,12,13]]]){
    const h=document.createElement('h3');h.textContent=section;$('links').appendChild(h)
    let list=document.createElement('div');list.className='links';$('links').appendChild(list)
    for(let i of indices){
       let b=document.createElement('button');b.textContent=model.views[i][0];b.dataset.id=i;b.onclick=()=>go(i,true);list.appendChild(b)
    }
 }
 const stops=[...document.querySelectorAll('#links button[data-id]')].map(b=>Number(b.dataset.id))
 if(stops.length!==model.views.length||new Set(stops).size!==model.views.length)
    throw new Error('地点导航有缺失或重复，请核对机位')
 window.addEventListener('keydown',ev=>{
   if(ev.metaKey||ev.ctrlKey||ev.altKey)return
   const k=ev.code
   if(k==='Escape'){panelSet(null);if(document.body.classList.contains('clean'))toggleClean();return}
   if(k==='KeyM'){if(!ev.repeat)panelSet(panel?null:'locations');return}
   if(k==='KeyH'){if(!ev.repeat)toggleClean();return}
   if(panel)return
   if(['KeyW','KeyS','KeyD','KeyA','ArrowUp','ArrowDown','ArrowRight','ArrowLeft','Space','KeyE','KeyQ','KeyC','ShiftLeft','ShiftRight'].includes(k)){
      ev.preventDefault()
      if(['KeyE','KeyQ','Space','KeyC'].includes(k)&&mode==='walk')chooseMode('fly')
      keys.add(k);return
   }
   if(ev.repeat)return
   if(k==='KeyF')chooseMode(mode==='fly'?'walk':'fly')
   else if(k==='KeyO')chooseMode(mode==='orbit'?'fly':'orbit')
   else if(k==='KeyR')go(0)
   else if(k==='KeyP')snap()
   else if(k==='KeyN')relight()
   else if(k==='Slash')panelSet('guide')
   else if(/^(Digit|Numpad)[1-5]$/.test(k))levelChange(+k.slice(-1)-1)
 })
 window.addEventListener('keyup',ev=>keys.delete(ev.code))
 const pointer=new Map()
 const pinch=()=>{let [a,b]=[...pointer.values()];return Math.hypot(a.x-b.x,a.y-b.y)}
 function wheel(v){
   if(mode==='walk')zoom(cam.fov+v*.029)
   else travel(-v*(mode==='orbit'?.027:.0178),0,0)
   moved=true
 }
 canvas.onpointerdown=event=>{
   if(panel){panelSet(null);return}
   if(document.pointerLockElement)return
   canvas.focus({preventScroll:true});canvas.setPointerCapture(event.pointerId)
   pointer.set(event.pointerId,{x:event.clientX,y:event.clientY})
 }
 canvas.onpointermove=e=>{
   if(document.pointerLockElement||!pointer.has(e.pointerId))return
   let prev=pointer.get(e.pointerId),p=pointer.size===2?pinch():0
   let dx=e.clientX-prev.x,dy=e.clientY-prev.y
   pointer.set(e.pointerId,{x:e.clientX,y:e.clientY})
   if(p){wheel((p-pinch())*1.66);return}
   const factor=cam.fov/58*2.71/Math.max(382,innerHeight),sign=mode==='orbit'?-1:1
   turn(dx*factor*sign,dy*factor*sign);moved=true
 }
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>pointer.delete(e.pointerId)
 canvas.ondblclick=async e=>{if(e.pointerType==='touch')return;try{await canvas.requestPointerLock()}catch{toast('拖动画面也可自由环顾')}}
 document.addEventListener('mousemove',evt=>{
   if(document.pointerLockElement===canvas){turn(evt.movementX*.00215,evt.movementY*.00215);moved=true}
 })
 document.addEventListener('pointerlockchange',()=>pointer.clear())
 canvas.addEventListener('wheel',e=>{e.preventDefault();wheel(clamp(e.deltaY*(e.deltaMode?16:1),-192,192))},{passive:false})
 canvas.oncontextmenu=e=>e.preventDefault()
 const pad=$('touch')
 function padMove(ev){
    const c=pad.getBoundingClientRect()
    let x=ev.clientX-c.x-c.width/2,y=ev.clientY-c.y-c.height/2,l=Math.max(39,Math.hypot(x,y))
    stick.x=x/l;stick.y=y/l;pad.firstElementChild.style.transform='translate('+stick.x*35+'px,'+stick.y*35+'px)'
 }
 pad.onpointerdown=ev=>{pad.setPointerCapture(ev.pointerId);padMove(ev)}
 pad.onpointermove=ev=>{if(pad.hasPointerCapture(ev.pointerId))padMove(ev)}
 pad.onpointercancel=pad.onpointerup=pad.onlostpointercapture=()=>{stick.x=stick.y=0;pad.firstElementChild.style.transform=''}
 window.addEventListener('blur',()=>{keys.clear();pointer.clear();stick.x=stick.y=0})
 window.addEventListener('resize',()=>{e.resize();dirty=true})
 canvas.addEventListener('webglcontextlost',ev=>{ev.preventDefault();toast('显卡连接中断，正在恢复',10000)})
 canvas.addEventListener('webglcontextrestored',()=>location.reload())
 if(location.hash==='#check')window.check={
    visibility:flag=>e.occlusion.enable(flag),go:i=>{go(i);draw(performance.now(),false);return e.stats},get stats(){return {...e.stats,pos:pos.toArray(),pitch,yaw,mode,night,title:$('where').textContent,frameTime,sample,submissions}},views:model.views,
    move:(f,b=0,h=0)=>{travel(f,b,h);draw(performance.now(),false);return pos.toArray()},
    pose:(p,t,m='walk',f=60)=>{changeMode(m,false);pos.fromArray(p);lookAt(...t);zoom(f);draw(performance.now(),false);return e.stats}
 }
 status('正在计算阳光与树影')
 function fromBookmark(){
    const args=new URLSearchParams(location.hash.slice(1))
    const place=args.get('view')??'0'
    const i=/^\d{1,4}$/.test(place)?Number(place):model.views.findIndex(v=>v[0]===place)
    if(night!==(args.get('night')==='1'))relight()
    go(model.views[i]?i:0)
 }
 window.addEventListener('hashchange',fromBookmark)
 fromBookmark();draw(performance.now(),false)
 $('meter').firstElementChild.style.width='100%'
 document.body.dataset.ready='1';ready=true;requestAnimationFrame(tick)
}
boot().catch(e=>{$('status').textContent=String(e.message||e);console.error(e.stack||e)})
