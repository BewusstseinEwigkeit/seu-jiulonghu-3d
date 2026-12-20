"""Bake view-independent diffuse irradiance on actual room meshes, in object space.

This supplementary UV layer never replaces the source UVs. Glazing, reflections,
surface detail, walls seen through a window and all movable eyes remain live.
"""
from pathlib import Path
import json, os, sys, hashlib, gzip, math, time
ROOT=Path(__file__).resolve().parents[1]
MASK='25 馆舍/A504'
GALLERY=(MASK,'04 双庭院/东庭','04 双庭院/西庭弧墙','05 楼层结构/5F','05 楼层结构/4F',
         '06 垂直交通/东侧折返梯','07 屋顶/屋面与采光天窗','20 室内照明/5F','25 馆舍/中庭回廊',
         '25 馆舍/A 区侧廊','25 馆舍/东南研读与辅助用房','25 馆舍/B502','25 馆舍/IC 研修间与长廊',
         '25 馆舍/A500','01 南入口/中空蓝灰玻璃')
# A shared UV for each prop prototype, not a copy for every placement.
PROPS=('斜面展柜本体',*('斜面展柜册页'+str(i) for i in range(4)),'印石玻璃柜','书案砚台')
EDGE,SAMPLES=2112,128
def fingerprint(model):
    groups={n:g for n,g in model['groups'].items() if n.startswith(GALLERY)}
    src={p[0] for g in groups.values() for p in g['puts']}
    lib={n:g for n,g in model['lib'].items() if n in src}
    ids={p[0] for g in (*groups.values(),*lib.values()) for p in g['parts']+g['surface']}
    signature=[groups,lib,{k:v for k,v in model['palette'].items() if k in ids},[p for p in model['spots'] if p[0][2]>16]]
    h=hashlib.sha256(json.dumps(signature,ensure_ascii=False,separators=(',',':')).encode())
    h.update(Path(__file__).read_text('utf8').split('\ndef lightmap(request):',1)[1].split('\ndef cached(cache):',1)[0].encode())
    h.update(repr((PROPS,EDGE,SAMPLES)).encode())
    h.update(Path(__file__).read_text('utf8').split('\ndef encode(dst,key,stats):',1)[1].split('\nif __name__',1)[0].encode())
    for f in ['modules/campus/finishes.py','modules/campus/scans.py','modules/campus/native.py','modules/campus_scene.py',
              'modules/portico/material.py','modules/portico/optics.py','assets/文房器物.png','assets/水墨册页.png','assets/人物四景.png','assets/书画小品.png','assets/江南六景.png']:
        h.update((ROOT/f).read_text('utf8').encode() if f.endswith('.py') else (ROOT/f).read_bytes())
    # Lighting includes both scanned PBR maps and the small botanical meshes.
    h.update((ROOT/'assets/全馆素材.json').read_text('utf8').encode())
    return h.hexdigest()

def lightmap(request):
    import bpy as b
    import numpy as np
    b.ops.wm.open_mainfile(filepath=request['scene'],load_ui=False,use_scripts=False)
    sc=b.context.scene
    assert sc.get('分区')=='gallery','只能从独立的展室分区重算'
    bpyops=b.ops.object
    bpyops.select_all(action='DESELECT')
    density=request['density']
    edge=request['edge']
    root=Path(request['dest'])
    stamps=[];outlines={};margin=4;ceilings={}
    only=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('实体 · A504 ')]
    if len(only)!=2:raise RuntimeError('未找到两个展室网格')
    names={ob:ob.name.removeprefix('实体 · ') for ob in only}
    banks={}
    for prop in PROPS:
        refs=[o for o in sc.objects if o.type=='MESH' and o.name.startswith('实例 · '+prop)]
        if not refs:raise ValueError('缺少可烘焙原型 '+prop)
        base='@'+prop
        # A contiguous run of cases has two exposed end panels. A single interior
        # example gets near-zero flux on both ends. Evaluate each real placement
        # in a transient copy, retaining one mesh and one draw in the viewer.
        if prop=='斜面展柜本体':
            targets=sorted(refs,key=lambda r:r.location.x)
            if len(targets)<2:raise ValueError('展柜数量与灯光布局不一致')
            xs=[r.location.x for r in targets];dx=xs[1]-xs[0]
            if dx<=0 or any(abs(x-xs[0]-j*dx)>.001 for j,x in enumerate(xs)):
                raise ValueError('展柜间距不均匀，不能沿用等距光照')
            banks[base]=[xs[0],dx,len(targets),margin*2]
        else:targets=[min(refs,key=lambda r:abs(r.location.x-28.)+abs(r.location.y-16.78))]
        for i,ob in enumerate(targets):
            if ob.data.users>1:ob.data=ob.data.copy()
            only.append(ob);names[ob]=base+('#'+str(i) if i else '')
    for ob in only:
        mesh=ob.data
        name=names[ob];instance=name.startswith('@')
        for face in mesh.polygons:
            if len(face.vertices)!=4 or face.area<(.031 if instance else .121):continue
            mat=mesh.materials[face.material_index]
            if mat.name in ('inkstone','satin','paper','oxidedark','graphite','anod'):continue
            if mat.name=='parchment' and face.area<3:
                # Backing faces a few mm behind an illustration have zero incident light.
                # Sample the exposed passe-partout using the same lamp as the illustration.
                if abs(face.normal.z)>.25:continue
            if any(k in mat.name for k in ['玻璃','tube','filament','guide','iron','upper','铝合金','anod','gold','brass','自发光']):continue
            x,y,z=ob.matrix_world @ face.center
            if not (17.42<x<44.28 and 13.38<y<23.77 and 14.882<z<18.61):continue
            if face.normal.z> .95 and z>18.135 or face.normal.z<-.95 and z<15:continue
            a,c,d,e=[mesh.vertices[i].co for i in face.vertices]
            u=(c-a).length;v=(e-a).length
            if min(u,v)<(.038 if instance else .079) or (d-c-e+a).length>.0007:continue
            # Use higher density on framed paper so sharp spotlight gradients stay intact.
            s=1.51 if '双排书画' in mat.name or '纸本' in mat.name else 1.29 if instance else .77 if name.endswith('饭牛草堂') else 1.
            if '#' not in name:stamps.append((u,v,s,name,face.index))
            if face.normal.z<-.98 and z>17.91 and face.area>.439:
                ceilings.setdefault(name,[]).append(face.index)
        outlines[name]=len(mesh.polygons)
    def place(dpm):
        items=[]
        for u,v,amp,name,n in stamps:
            x,y=max(3,round(u*amp*dpm)),max(3,round(v*amp*dpm))
            items.append((max(x,y),min(x,y),name,n,x<y))
        shelves=[];top=0;layout={n:{} for n in outlines};area=0
        for w,h,name,n,turn in sorted(items,key=lambda a:(a[1],a[0]),reverse=True):
            copies=banks[name][2] if name in banks else 1
            W=(w+margin*2)*copies;H=h+margin*2
            if W>edge:return None
            row=next((r for r in shelves if r[0]+W<=edge),None)
            if row is None:
                if top+H>edge:return None
                row=[0,top];shelves.append(row);top+=H
            u=row[0]+margin;v=row[1]+margin;row[0]+=W
            for j in range(copies):
                k=name+('#'+str(j) if j else '')
                layout[k][n]=[u+j*(w+2*margin),v,w,h,int(turn)]
                area+=w*h
        return layout,area
    while not (packed:=place(density)):
        density*=.965
        if density<3:raise RuntimeError('光照图集分辨率不足')
    layout,area=packed
    print('bake',len(stamps),'faces',round(density,2),'texels/m',area,flush=True)
    image=b.data.images.new('静态光能',width=edge,height=edge,float_buffer=True,alpha=False,is_data=True)
    image.colorspace_settings.name='Non-Color'
    materials=set()
    for ob in only:
        mesh=ob.data;name=names[ob]
        if not mesh.uv_layers:mesh.uv_layers.new(name='UVMap')
        old=mesh.uv_layers.active
        uv=mesh.uv_layers.new(name='Transfer',do_init=False)
        old.active_render=True;mesh.uv_layers.active=uv
        for face in mesh.polygons:
            for li in face.loop_indices:uv.data[li].uv=(-1.,-1.)
        for i,(u,v,w,h,turn) in layout[name].items():
            seq=[(u,v),(u+w,v),(u+w,v+h),(u,v+h)]
            if turn:seq=seq[1:]+seq[:1]
            for li,(p,q) in zip(mesh.polygons[i].loop_indices,seq):
                uv.data[li].uv=(p/edge,q/edge)
        materials.update(mesh.materials)
        ob.select_set(True)
    b.context.view_layer.objects.active=only[0]
    for mat in materials:
        nodes=mat.node_tree.nodes
        active=nodes.new('ShaderNodeTexImage');active.image=image;nodes.active=active
    sc.cycles.samples=request['samples'];sc.cycles.device='CPU'
    sc.cycles.seed=request['seed'];sc.cycles.use_animated_seed=False
    sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3
    sc.cycles.use_adaptive_sampling=False
    sc.render.bake.use_selected_to_active=False
    result=bpyops.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES',
                       margin=margin,margin_type='EXTEND',uv_layer='Transfer',use_clear=True)
    if 'FINISHED' not in result:raise RuntimeError('Cycles 光照烘焙未完成')
    pixels=np.empty(edge*edge*4,dtype='f')
    image.pixels.foreach_get(pixels)
    rgb=pixels.reshape(edge,edge,4)[:,:,:3]
    if not np.isfinite(rgb).all() or np.count_nonzero(rgb[:,:,0]>.005)<area*.096:raise ValueError('空白光照图集')
    dest=root/'light-linear.npy'
    tmp=dest.with_suffix('.partial')
    with tmp.open('wb') as stream:np.save(stream,rgb,allow_pickle=False)
    os.replace(tmp,dest)
    info={'edge':edge,'ceilings':ceilings,'banks':banks,'faces':outlines,'layout':layout,'texels_per_meter':density,'texels':area,'samples':sc.cycles.samples}
    (root/'layers.json').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')),'utf8')

def cached(cache):
    model=json.loads((cache/'full.json').read_text('utf8'))
    digest=fingerprint(model)
    for folder in [cache/'transfer'/str(EDGE),ROOT/'assets/展室光照']:
        data,meta=folder/'light.gz',folder/'light.json'
        if data.is_file() and meta.is_file():
            try:info=json.loads(meta.read_text('utf8'))
            except (OSError,ValueError):continue
            if digest==info.get('key') and info.get('edge')==EDGE and info.get('samples')==SAMPLES and info.get('sha256')==hashlib.sha256(data.read_bytes()).hexdigest():
                return data,meta
    return None
def saved_pass(folder,key):
    try:
        info=json.loads((folder/'verified.json').read_text('utf8'))
        if info['key']!=key:return
        for file in ('light-linear.npy','layers.json'):
            if hashlib.sha256((folder/file).read_bytes()).hexdigest()!=info[file]:return
        return info['stats']
    except (OSError,KeyError,ValueError,TypeError):return

def write_pass(folder,key,stats):
    info={'key':key,'stats':stats}
    for file in ('light-linear.npy','layers.json'):
        info[file]=hashlib.sha256((folder/file).read_bytes()).hexdigest()
    tmp=folder/'verified.partial'
    tmp.write_text(json.dumps(info),'utf8');os.replace(tmp,folder/'verified.json')

def generate(cache,edge,samples):
    from pipeline import resources as r
    import numpy as np
    dst=cache/'transfer'/str(edge);dst.mkdir(parents=True,exist_ok=True)
    scene=cache/'gallery.blend'
    cfg=json.loads((ROOT/'settings.json').read_text())
    with r.exclusive():
        key=fingerprint(json.loads((cache/'full.json').read_text('utf8')))
        reference=hashlib.sha256(scene.read_bytes()).hexdigest()
        runtime=[];parts=[];layout=None;reused=0
        # One independent seed per 32 samples. Write a receipt only after a clean
        # exit. A cancelled bake costs a single pass, not all preceding work.
        for first in range(0,samples,32):
            folder=dst/('part%03d'%first);folder.mkdir(exist_ok=True)
            k=min(32,samples-first)
            desc=dict(edge=edge,samples=k,seed=1902+first*73,density=edge/22,dest=str(folder),scene=str(scene))
            file=folder/'job.json'
            hw=r.environment(cache)
            tag=hashlib.sha256((key+reference+hw['blender']+json.dumps(desc,sort_keys=True)).encode()).hexdigest()
            stats=saved_pass(folder,tag)
            if stats:reused+=1
            else:
                need=1330+edge*edge*179//1048576
                if hw['available_gib']*1024<cfg['reserve_ram_gib']*1024+need or hw['state_free_gib']<cfg['reserve_disk_gib']+.65:
                    raise RuntimeError(f'光照图集需另留 {need} MiB，资源余量不足。已完成 {first} 个样本，可断点继续')
                file.write_text(json.dumps(desc),'utf8')
                stats=r.run(Path(__file__).resolve(),file,cfg,folder/'cycles.log',hw,[cache],'CPU')
                write_pass(folder,tag,stats)
            item=json.loads((folder/'layers.json').read_text('utf8'))
            if item.pop('samples')!=k or item['edge']!=edge:raise ValueError('光照规格有变')
            if layout and item!=layout:raise ValueError('展室光照面序变化，请重建')
            layout=item;runtime.append(stats);parts.append((folder,k))
            print('展览光照',first+k,'/',samples,'样本，累计复用',reused,'段',flush=True)
        if hashlib.sha256(scene.read_bytes()).hexdigest()!=reference or key!=fingerprint(json.loads((cache/'full.json').read_text('utf8'))):
            raise RuntimeError('光照生成期间场景发生了变动，保留原版')
        total=np.zeros((edge,edge,3),dtype='<f4')
        for folder,k in parts:
            total+=np.load(folder/'light-linear.npy',allow_pickle=False,mmap_mode='r')*(k/samples)
        np.save(dst/'light-linear.npy',total,allow_pickle=False);del total
        layout['samples']=samples
        (dst/'layers.json').write_text(json.dumps(layout,ensure_ascii=False,separators=(',',':')),'utf8')
        stats=dict(runtime[0],reused=reused,passes=len(parts))
        for attr in ('worker_s','samples'):stats[attr]=round(sum(p[attr] for p in runtime),3)
        for attr in ('peak_rss_mib','card_peak_mib','card_delta_mib'):
            stats[attr]=max((p[attr] for p in runtime if p.get(attr)!=None),default=None)
        stats['min_free_ram_gib']=min(p['min_free_ram_gib'] for p in runtime)
        encode(dst,key,stats)

def encode(dst,key,stats):
    import cv2,numpy as np
    cv2.setNumThreads(3)
    data=np.load(dst/'light-linear.npy',allow_pickle=False)
    info=json.loads((dst/'layers.json').read_text('utf8'))
    original=np.clip(data,0.,11.)
    edge=info["edge"]
    packed=np.zeros((edge,edge,4),'u1')
    for name,faces in info['layout'].items():
        for n,(x,y,w,h,_) in faces.items():
            tile=original[y:y+h,x:x+w]
            def blur(rgb,std):
                return cv2.GaussianBlur(rgb,(0,0),std,borderType=cv2.BORDER_REFLECT)
            # Filter irradiance in linear space; suppress stochastic spikes before
            # compression. Preserve the silhouette of cabinet contact shadows.
            valid=(tile[:,:,0]>.0016).astype('f')
            influence=blur(valid,1.19)[:,:,None]
            broad=blur(tile,2.784)
            clipped=np.minimum(tile,broad*4.18+.134)
            small=blur(clipped,1.42)
            large=blur(clipped,2.68)
            strength=np.clip((small[:,:,0:1]-.93)*.72,0,1)
            estimate=small*(.368+.553*strength)+large*(.632-.553*strength)
            contact=np.clip((influence+.147)/(blur(valid,2.41)[:,:,None]+.147),.114,1.46)
            if int(n) in info.get('ceilings',{}).get(name,[]):
                # A continuous ceiling contains broad bounced light. The perforations
                # live on the material, never in the indirect-light pass.
                k=max(2.34,.171*info['texels_per_meter'])
                soft=blur(clipped,k)
                detail=np.minimum(1.,np.abs(soft-small)/(.187+soft))
                estimate=soft+(estimate-soft)*(.153+.669*detail)
            estimate=estimate*contact
            colors=np.cbrt(np.clip(estimate/12.,0,1))
            # Create independent four-texel gutters. No adjacent chart can bleed into a wall.
            padded=cv2.copyMakeBorder(colors,4,4,4,4,cv2.BORDER_REPLICATE)
            packed[y-4:y+h+4,x-4:x+w+4,:3]=(padded*255+.5).astype('u1')
    packed[:,:,3]=255
    raw=gzip.compress(packed.tobytes(),compresslevel=6,mtime=0)
    info.update(key=key,sha256=hashlib.sha256(raw).hexdigest())
    (dst/'light.gz').write_bytes(raw)
    (dst/'light.json').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')),'utf8')
    (dst/'resources.json').write_text(json.dumps(stats,indent=1),'utf8')
    print('灯光覆盖',sum(len(v) for v in info['layout'].values()),'面，密度',round(info['texels_per_meter'],2),
          '，压缩后',round(len(raw)/2**20,2),'MiB',stats)
    for name,l in info['layout'].items():
        sample=[float(data[y+h//2,x+w//2,0]) for x,y,w,h,t in l.values()]
        print(name,np.round(np.percentile(sample,[10,25,50,75,95,99]),3))

if __name__=='__main__':
    if '--' in sys.argv:
        lightmap(json.loads(Path(sys.argv[-1]).read_text('utf8')))
    else:
        sys.path.insert(0,str(ROOT))
        generate(Path(os.environ['STUDIO_STATE']),int(sys.argv[1]),int(sys.argv[2]))

