"""Runs inside Blender. Static datablocks and rendered placements have distinct counts."""
import bpy as b
import numpy as np
from collections import defaultdict,Counter
from pathlib import Path
import os,math,hashlib,glob,re,time

def sha(path):
    with open(path,"rb") as file:return hashlib.file_digest(file,"sha256").hexdigest()

def meshkey(mesh):
    h=hashlib.sha256()
    for attr,prop,dim,dtype in [(mesh.vertices,"co",3,np.float32),(mesh.edges,"vertices",2,np.int32),
                                 (mesh.loops,"vertex_index",1,np.int32),(mesh.polygons,"loop_total",1,np.int32)]:
        ar=np.empty(len(attr)*dim,dtype=dtype)
        if ar.size:
            attr.foreach_get(prop,ar)
            if prop=="co" and not np.isfinite(ar).all():raise ValueError("网格坐标有非有限值")
        h.update(len(ar).to_bytes(8,"little"));h.update(memoryview(ar))
    return h.hexdigest()

def triangles(mesh):
    return max(0,len(mesh.loops)-2*len(mesh.polygons))

def dependencies(errors,warnings):
    # Hash files, including transitive links. A missing texture or library is not a valid render.
    paths=set();folders=set()
    linked={Path(b.path.abspath(lib.filepath,library=lib.parent)).resolve() for lib in b.data.libraries if not lib.packed_file}
    weak={Path(b.path.abspath(r.filepath)).resolve() for x in b.data.user_map()
          if (r:=getattr(x,"library_weak_reference",None)) and not x.library}
    for raw in b.utils.blend_paths(absolute=True,packed=False):
        if not raw or raw.startswith("<builtin"):continue
        p=Path(raw).resolve()
        # Blender 5.x also emits source credits from appended, local IDs in blend_paths.
        if p.suffix.lower()==".blend" and p in weak and p not in linked:continue
        if p.is_file():paths.add(p);continue
        if p.is_dir():
            folders.add(p);continue
        pattern=re.sub(r"<UDIM>|<UVTILE>|#+","*",p.name,flags=re.IGNORECASE)
        if pattern!=p.name:
            tiles=[z for z in p.parent.glob(pattern) if z.is_file()]
            if tiles:paths.update(tiles);continue
        errors.append("缺少引用文件 "+p.name)
    for image in b.data.images:
        if image.source not in ("TILED","SEQUENCE") or image.packed_file:continue
        p=Path(b.path.abspath(image.filepath,library=image.library))
        if image.source=="TILED" and "<UDIM>" in p.name:
            for tile in image.tiles:
                f=p.with_name(p.name.replace("<UDIM>",str(tile.number)))
                if not f.is_file():errors.append("缺少 UDIM 分块 "+f.name)
                else:paths.add(f.resolve())
        if image.source=="SEQUENCE":
            m=re.match(r"^(.*?)(\d+)(\.[^.]+)$",p.name)
            if m:
                pat=m[1]+"[0-9]"*len(m[2])+m[3]
                paths.update(f.resolve() for f in p.parent.glob(pat) if f.is_file())
    for kind in ["libraries","objects","meshes","materials","images","collections","sounds","fonts","movieclips","volumes"]:
        for d in getattr(b.data,kind,[]):
            if getattr(d,"is_missing",False) and d.users:errors.append("链接数据块失效 "+kind+" / "+d.name)
    for d in folders:
        warnings.append("外部目录须对应独立缓存版本，检查内容变化 "+d.name)
    result=[]
    for p in sorted(paths):
        try:result.append({"name":p.name,"size":p.stat().st_size,"sha256":sha(p)})
        except OSError:errors.append("依赖读取失败 "+p.name)
    return result

def simulation(obj,mod):
    mt=mod.type
    if mt in ("CLOTH","SOFT_BODY","PARTICLE_SYSTEM","DYNAMIC_PAINT"):
        if mt=="PARTICLE_SYSTEM":
            ps=mod.particle_system
            if not ps or ps.settings.type=="HAIR" and not ps.use_hair_dynamics:return None
            cache=ps.point_cache
        elif mt=="DYNAMIC_PAINT":
            ds=mod.canvas_settings
            if not ds:return None
            return all(getattr(s.point_cache,"is_baked",False) for s in ds.canvas_surfaces) if len(ds.canvas_surfaces) else None
        else:cache=getattr(mod,"point_cache",None)
        return bool(cache and cache.is_baked and not getattr(cache,"is_outdated",False))
    if mt=="FLUID" and mod.domain_settings:
        q=mod.domain_settings
        return bool(getattr(q,"has_cache_baked_data",False) and (not q.use_mesh or q.has_cache_baked_mesh))
    if mt=="NODES" and mod.node_group:
        seen=set()
        def simulated(g):
            if g in seen:return False
            seen.add(g)
            return any(n.bl_idname in ("GeometryNodeSimulationOutput","GeometryNodeBake") or
                    (n.type=="GROUP" and n.node_tree and simulated(n.node_tree)) for n in g.nodes)
        if simulated(mod.node_group):
            flags=[getattr(cache,"is_baked",None) for cache in mod.bakes]
            return all(flags) if flags and None not in flags else "unknown"
    return None

def inspect(cfg,kind):
    errors=[];warn=[];start=time.perf_counter()
    D=b.data;S=b.context.scene
    if kind=="scene" and (not S.camera or S.camera.type!="CAMERA"):errors.append("场景没有有效渲染相机")
    if not any(v.use for v in S.view_layers):errors.append("所有渲染层均被禁用")
    if S.frame_end<S.frame_start:errors.append("帧范围倒置")
    raw=Counter();groups=defaultdict(list);uses=Counter();material_users=Counter()
    for me in D.meshes:
        raw["vertices"]+=len(me.vertices);raw["faces"]+=len(me.polygons);raw["unique_triangles"]+=triangles(me)
        if not len(me.vertices):continue
        try:groups[meshkey(me)].append(me)
        except ValueError as e:errors.append(me.name+" "+str(e))
    dup=[[m.name for m in ar] for ar in groups.values() if len(ar)>1]
    multiple=sum(len(g)-1 for g in dup)
    duplicate_faces=sum(triangles(g[0])*(len(g)-1) for g in groups.values() if len(g)>1)
    if multiple:warn.append(f"{multiple} 份网格的顶点和拓扑完全重复。合并前检查 UV、材质及形态键")
    modifiers=[];uncached=[];unknown=[];mods=Counter();hair=particles=0
    def cache_state(key,flag):
        if flag=="unknown":unknown.append(key)
        elif flag is False:uncached.append(key)
    if S.rigidbody_world:cache_state("刚体世界",S.rigidbody_world.point_cache.is_baked)
    for o in D.objects:
        if o.type=="MESH":uses[o.data.name_full]+=1
        if not all(math.isfinite(v) for row in o.matrix_world for v in row):errors.append("变换值异常 "+o.name)
        if o.instance_type=="COLLECTION" and not o.instance_collection:errors.append("集合实例丢失 "+o.name)
        if o.hide_render:continue
        if len(o.modifiers)>=cfg["warn_modifier_count"]:modifiers.append(o.name+" 修改器堆栈较长")
        for mod in o.modifiers:
            if not mod.show_render:continue
            mt=mod.type;mods[mt]+=1;key=o.name+" / "+mod.name
            cost=mt in ("BOOLEAN","REMESH","FLUID","CLOTH","SOFT_BODY","DYNAMIC_PAINT","PARTICLE_SYSTEM","NODES","OCEAN")
            if mt in ("SUBSURF","MULTIRES"):
                level=mod.render_levels
                cost=level>=cfg["warn_subdivision"] or (o.type=="MESH" and triangles(o.data)*4**level>=cfg["warn_mesh_triangles"])
                key+=f" 渲染细分 {level} 级"
            if mt=="ARRAY" and mod.count>=50:cost=True
            if mt=="NODES" and not mod.node_group:warn.append("空几何节点修改器 "+key)
            if mt=="BOOLEAN" and mod.operand_type=="OBJECT" and not mod.object:warn.append("布尔修改器缺失操作数 "+key)
            if cost:modifiers.append(key)
            cache_state(key,simulation(o,mod))
        for ps in o.particle_systems:
            settings=ps.settings
            count=settings.count*max(1,settings.rendered_child_count if settings.child_type!="NONE" else 1)
            if settings.type=="HAIR":hair+=count
            else:particles+=count
    if modifiers:warn.append(f"发现 {len(modifiers)} 项可能高开销的修改器")
    if uncached:warn.append(f"有 {len(uncached)} 项模拟未完成烘焙或缓存已过期")
    if unknown:warn.append(f"有 {len(unknown)} 项模拟的缓存状态不能由当前 API 确认")
    deps=dependencies(errors,warn);images=[];texture_bytes=0
    for im in D.images:
        if im.type in ("RENDER_RESULT","COMPOSITING") or im.source=="VIEWER":continue
        w,h=im.size[:];channels=max(4,im.channels);count=max(1,len(im.tiles)) if im.source=="TILED" else 1
        num=w*h*channels*(4 if im.is_float else 1)*count;texture_bytes+=num
        images.append(dict(name=im.name,width=w,height=h,tiles=count,mib=round(num/2**20,3)))
        if im.users and (w<=0 or h<=0):errors.append("图像不可解码 "+im.name)
        if max(w,h)>cfg["warn_texture_edge"]:warn.append(f"大纹理 {im.name}，{w}×{h}")
    # Render visibility, not camera frustum. Count linked collections without expanding their geometry.
    memo={}
    scatters={};evidence=Counter();distribution=Counter()
    def costs(c,chain=()):
        if c.hide_render:return Counter()
        if c in chain:errors.append("实例依赖循环 "+c.name);return Counter()
        if c in memo:return memo[c].copy()
        result=Counter()
        for o in c.objects:
            if o.hide_render:continue
            if o.type=="MESH":
                socket=o.get('studio_instance_socket')
                if socket:
                    n=o.get('studio_instances')
                    mods0=[x for x in o.modifiers if x.type=='NODES' and x.node_group and x.show_render]
                    ob=None
                    if len(mods0)==1:
                        mod=mods0[0]
                        if hasattr(mod,'properties') and hasattr(mod.properties,'inputs'):
                            ob=getattr(getattr(mod.properties.inputs,socket,None),'value',None)
                        else:ob=mod.get(socket)
                    if not ob or ob.type!='MESH' or len(o.data.vertices)!=n:
                        errors.append("实例母版或点数异常 "+o.name)
                    else:
                        scatters[o.name]=n
                        result["placed_faces"]+=n*len(ob.data.polygons)
                        result["placed_triangles"]+=n*triangles(ob.data)
                        result["mesh_placements"]+=n
                        distribution[ob.data.name]+=n*triangles(ob.data)
                        continue
                distribution[o.data.name]+=triangles(o.data)
                result["placed_faces"]+=len(o.data.polygons)
                result["placed_triangles"]+=triangles(o.data);result["mesh_placements"]+=1
            if o.instance_type=="COLLECTION" and o.instance_collection:
                result["collection_instances"]+=1;result.update(costs(o.instance_collection,chain+(c,)))
        for child in c.children:result.update(costs(child,chain+(c,)))
        memo[c]=result.copy();return result
    places=costs(S.collection)
    orphan_names={k:[x.name for x in getattr(D,k) if x.users==0 and not x.use_fake_user
                        and not(k=='images' and (x.type in ('RENDER_RESULT','COMPOSITING') or x.source=='VIEWER'))]
             for k in ["meshes","images","materials","actions","collections","node_groups","objects","sounds"]}
    orphans={k:len(names) for k,names in orphan_names.items()}
    if sum(orphans.values()):warn.append("有无用户数据块，保留并核实用途")
    try:evaluated=b.context.view_layer.depsgraph
    except AttributeError:evaluated=None
    eval_count=eval_faces=eval_tri=0
    verified=0;residual=0.;transforms={}
    if scatters and not evaluated:errors.append("缺少依赖图，无法核查实例化变换")
    if evaluated:
        if scatters:
            from mathutils import Euler,Matrix
            for name in scatters:
                holder=D.objects[name];geo=holder.data
                rot=geo.attributes.get('朝向');scale=geo.attributes.get('大小')
                if not rot or not scale or len(rot.data)!=len(geo.vertices) or len(scale.data)!=len(geo.vertices):
                    errors.append("种植点缺少逐点旋转或缩放 "+name);continue
                entries=transforms[name]={}
                for j,pt in enumerate(geo.vertices):
                    local=Matrix.LocRotScale(pt.co,Euler(rot.data[j].vector),scale.data[j].vector)
                    at=holder.matrix_world @ local
                    key=tuple(round(x,3) for x in at.translation)
                    entries.setdefault(key,[]).append(at)
        for item in evaluated.object_instances:
            ob=item.object
            if ob.type=="MESH":
                if item.is_instance and item.parent and item.parent.original.name in scatters:
                    name=item.parent.original.name
                    evidence[name]+=1
                    matrix=item.matrix_world
                    key=tuple(round(x,3) for x in matrix.translation)
                    expected=transforms.get(name,{}).get(key,[])
                    if not expected:
                        errors.append('展开实例偏离种植点 '+name)
                    else:
                        err,j=min((max(abs(matrix[u][v]-m0[u][v]) for u in range(3) for v in range(4)),idx)
                                  for idx,m0 in enumerate(expected))
                        expected.pop(j);residual=max(residual,err)
                        if err>.00025:errors.append('实例旋转或缩放变换异常 '+name)
                        else:verified+=1
                if not item.is_instance and ob.original.name in scatters and not len(ob.data.polygons):continue
                eval_count+=1;eval_faces+=len(ob.data.polygons);eval_tri+=triangles(ob.data)
        for name,n in scatters.items():
            if n!=evidence[name]:errors.append(f"实例节点输出数量异常 {name}，期望 {n} 观测 {evidence[name]}")
    m={k:raw[k] for k in ["vertices","faces","unique_triangles"]}
    m.update({k:places[k] for k in ["placed_triangles","placed_faces","mesh_placements","collection_instances"]})
    m.update(generated_instances=sum(scatters.values()),distribution_batches=len(scatters),
             verified_transforms=verified,max_transform_error=round(residual,8))
    m.update(objects=len(D.objects),scene_objects=len(S.objects),meshes=len(D.meshes),materials=len(D.materials),
             cameras=len(D.cameras),lights=len(D.lights),shared_meshes=sum(1 for u in uses.values() if u>1),
             linked_reuses=sum(u-1 for u in uses.values()),duplicate_meshes=multiple,duplicate_triangles=duplicate_faces,
             orphan_blocks=sum(orphans.values()),textures=len(images),max_texture_edge=max([0]+[max(i["width"],i["height"]) for i in images]),
             texture_mib=round(texture_bytes/2**20,2),modifiers=sum(mods.values()),heavy_modifiers=len(modifiers),
             uncached_simulations=len(uncached),unverified_caches=len(unknown),hair_count=hair,particle_count=particles,
             external_files=len(deps),viewport_placements=eval_count,viewport_faces=eval_faces,viewport_triangles=eval_tri,
             file_bytes=Path(D.filepath).stat().st_size if D.filepath else 0)
    for key,threshold in [("objects",cfg["warn_objects"]),("unique_triangles",cfg["warn_mesh_triangles"]),
                          ("placed_triangles",cfg["warn_instances_triangles"]),("texture_mib",cfg["warn_texture_mib"]),
                          ("file_bytes",cfg["warn_file_mib"]*2**20)]:
        if m[key]>threshold:warn.append(f"{key} 超过复核值 {threshold}")
    return dict(metrics=m,errors=sorted(set(errors)),warnings=sorted(set(warn)),duplicates=dup,modifiers=dict(mods),
                costly=modifiers,uncached=uncached,unverified=unknown,images=images,dependencies=deps,orphans=orphans,orphan_names=orphan_names,
                placed_by_mesh=distribution.most_common(25),evaluated_batches=dict(evidence),
                engine=S.render.engine,dimensions=[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],
                frames=[S.frame_start,S.frame_end],audit_s=round(time.perf_counter()-start,3))
