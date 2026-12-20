import * as T from 'three'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
function bytes(id){
 const tag=document.getElementById('data-'+id),s=tag.textContent
 tag.remove()
 if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s)
 const raw=atob(s),data=new Uint8Array(raw.length)
 for(let j=0;j<data.length;j++)data[j]=raw.charCodeAt(j)
 return data
}
function json(data){return JSON.parse(new TextDecoder().decode(data))}
async function unzip(name){
 const stream=new Blob([bytes(name)]).stream().pipeThrough(new DecompressionStream('gzip'))
 return new Uint8Array(await new Response(stream).arrayBuffer())
}
async function bitmap(id,flip=false){
 return createImageBitmap(new Blob([bytes(id)]),{premultiplyAlpha:'none',imageOrientation:flip?'flipY':'from-image',colorSpaceConversion:'none'})
}
async function imageMap(id,limit){
 const im=await bitmap(id,true)
 const tex=new T.Texture(im)
 tex.flipY=false;tex.minFilter=T.LinearMipMapLinearFilter;tex.magFilter=T.LinearFilter
 tex.anisotropy=limit;tex.needsUpdate=true
 return tex
}
function palette(model){
 const fields=Object.keys(model.palette),src=new Uint8Array(fields.length*8),ids={}
 fields.forEach((key,i)=>{
  const [col,r,m,e,type]=model.palette[key]
  ids[key]=i
  let rgb=parseInt(col,16)
  src.set([rgb>>16,(rgb>>8)&255,rgb&255,255,Math.round(255*r),Math.round(255*m),Math.round(32*e),type],i*8)
 })
 const p=new T.DataTexture(src,2,fields.length,T.RGBAFormat,T.UnsignedByteType)
 p.needsUpdate=true
 return [ids,p]
}
function uploadOnly(t){
 // No read-back on static decoded maps. WebGL restoration reloads the embedded original.
 t.onUpdate=tex=>{if(tex.image?.data?.buffer)tex.image.data=null;tex.onUpdate=null}
 return t
}
async function pixels(){
 const edge=1024,count=23,data=new Uint8Array(edge*edge*4*count)
 const canvas=new OffscreenCanvas(edge,edge),c=canvas.getContext('2d',{willReadFrequently:true})
 for(let i=0;i<count;i++){
  let im=await bitmap('tex'+i)
  c.drawImage(im,0,0);im.close()
  data.set(c.getImageData(0,0,edge,edge).data,i*edge*edge*4)
 }
 const tex=new T.DataArrayTexture(data,edge,edge,count)
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=6
 tex.minFilter=T.LinearMipMapLinearFilter;tex.magFilter=T.LinearFilter;tex.generateMipmaps=true
 tex.needsUpdate=true
 return uploadOnly(tex)
}
export async function getAssets(status){
 status('正在装入五层馆舍')
 let model=json(await unzip('geometry'))
 const [ids,pal]=palette(model)
 const texArr=pixels(),forest=unzip('forest'),field=unzip('field'),contact=unzip('contact')
 function environment(file){
 const hdr=new HDRLoader().parse(bytes(file).buffer)
 const sky=new T.DataTexture(hdr.data,hdr.width,hdr.height,T.RGBAFormat,hdr.type)
 sky.minFilter=T.LinearMipMapLinearFilter;sky.magFilter=T.LinearFilter;sky.generateMipmaps=true
 sky.wrapS=T.RepeatWrapping;sky.flipY=true;sky.needsUpdate=true
 return uploadOnly(sky)
 }
 const sky=environment('sky'),evening=environment('evening')
 status('正在还原石材、树冠和天空')
 let cuts={}
 await Promise.all(['leaf0','leaf1','leaf2','leaf3','leaf4','leaf5','leaf6','signs','fresco','scroll','memory','inkpaper','album','figures','leaves','stationery','projected'].map(async k=>{cuts[k]=await imageMap(k,k==='signs'?8:3)}))
 cuts.porcelain=cuts.stationery
 const light=json(bytes('patchInfo'))
 const lightEdge=light.edge
 for(const [key,patch] of Object.entries(light.layout)){
    if(key.includes('#'))continue
    const g=key[0]==='@'?model.lib[key.slice(1)]:model.groups['25 馆舍/'+key]
    if(!g)throw new Error('光照所属模型不存在 '+key)
    g.light=patch;g.facesBaked=light.faces[key]
    if(light.banks?.[key]){
       const bank=g.bank=light.banks[key]
       const rows=Object.values(model.groups).flatMap(q=>q.puts.filter(p=>p[0]===key.slice(1))).sort((a,b)=>a[1]-b[1])
       if(rows.length!==bank[2]||rows.some((r,j)=>Math.abs(r[1]-bank[0]-j*bank[1])>.001))
          throw new Error('展柜布局与实测光照不匹配')
    }
 }
 const decoded=await unzip('patch')
 if(decoded.length!==lightEdge*lightEdge*4)throw new Error('漫反射图集不完整')
 const transport=new T.DataTexture(decoded,lightEdge,lightEdge,T.RGBAFormat,T.UnsignedByteType)
 transport.minFilter=transport.magFilter=T.LinearFilter
 transport.needsUpdate=true
 uploadOnly(transport)
 let atlas=await texArr, bin=await forest
 let index=json(bytes('header'))
 let probe=new T.Data3DTexture(await field,560,400,88)
 probe.type=T.UnsignedByteType;probe.format=T.RGBAFormat;probe.minFilter=probe.magFilter=T.LinearFilter;probe.needsUpdate=true
 const contactPixels=await contact
 if(contactPixels.length!==3072*1536*7)throw new Error("地面遮蔽图损坏")
 const floors=new T.DataArrayTexture(contactPixels,3072,1536,7)
 floors.format=T.RedFormat;floors.type=T.UnsignedByteType;floors.minFilter=floors.magFilter=T.LinearFilter;floors.needsUpdate=true
 uploadOnly(probe);uploadOnly(floors)
 return {model,ids,pal,sky,evening,atlas,cuts,bin,index,probe,floors,transport,lightEdge}
}

