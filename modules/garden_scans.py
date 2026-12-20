"""Prepare reusable CC0 tree and branch masters, retaining their original UV and cutout."""
from pathlib import Path
import json

def middle_tree(b,out,detail):
    """Thin entire leaves, not arbitrary triangles. Preserve the scan UVs and leaf area."""
    import numpy as np
    leaf=np.load(out/'tree_small_02_LOD1_1.npz')
    v=leaf['v'];idx=leaf['i'].reshape(-1,3).astype('i4')
    parent=np.arange(len(v),dtype='i4')
    for _ in range(32):
        root=parent[idx]
        np.minimum.at(parent,idx,root.min(axis=1)[:,None])
        parent=parent[parent]
        if np.all(np.ptp(parent[idx],axis=1)==0):break
    else:raise ValueError('原始树叶结构变化，请检查连通区域')
    code,labels,count=np.unique(parent,return_inverse=True,return_counts=True)
    labels=labels.reshape(-1)
    prob=.113
    use=np.random.default_rng(1902).random(len(count))<prob
    keep=use[labels]
    centers=np.array([np.bincount(labels,weights=v[:,i])/count for i in range(3)]).T
    leaves=v[keep].copy()
    leaves[:,:3]=centers[labels[keep]]+(leaves[:,:3]-centers[labels[keep]])*3.035
    new=(np.cumsum(keep)-1)[idx[keep[idx[:,0]]]]
    branch=np.load(out/'tree_small_02_LOD1_0.npz')
    pts=branch['v'];tris=branch['i'].reshape(-1,3)
    _,cid,tot=np.unique(np.rint(pts[:,:3]/.0206).astype('i4'),axis=0,return_inverse=True,return_counts=True)
    cid=cid.reshape(-1)
    bark=np.array([np.bincount(cid,weights=pts[:,i])/tot for i in range(8)]).T
    mapped=cid[tris]
    ok=np.all(np.diff(np.sort(mapped,axis=1),axis=1)>0,axis=1)
    mapped=mapped[ok]
    _,rows=np.unique(np.sort(mapped,axis=1),axis=0,return_index=True)
    trunk=np.load(out/'tree_small_02_LOD1_2.npz')
    streams=[(bark,mapped[rows]),(leaves,new),(trunk['v'],trunk['i'].reshape(-1,3))]
    mesh=b.data.meshes.new('林荫 • 中距离全立体')
    faces=[];mats=[];norms=[];points=[];tex=[]
    for slot,(vertices,indices) in enumerate(streams):
        faces.append(indices+sum(len(x) for x in points))
        points.append(vertices[:,:3]);tex.append(vertices[indices.ravel(),6:8])
        norms.append(vertices[:,3:6])
        mats.append(np.full(len(indices),slot,dtype='i4'))
        mesh.materials.append(detail.data.materials[slot])
    mesh.from_pydata(np.vstack(points).tolist(),[],np.vstack(faces).tolist())
    mesh.polygons.foreach_set('material_index',np.concatenate(mats))
    mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.vstack(tex).astype('f4').ravel())
    mesh.update()
    obj=b.data.objects.new('tree_small_02_park',mesh)
    b.context.scene.collection.objects.link(obj)
    obj.location.x=-4.
    return obj

def build(b,opt):
    import numpy as np
    folder=Path(opt['asset_root']);out=Path(opt['garden'])
    col=b.context.scene.collection
    catalogue={}
    def bake(obj):
        mesh=obj.data;mesh.calc_loop_triangles()
        xyz=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get('co',xyz);xyz=xyz.reshape((-1,3))
        lo=xyz.min(axis=0);hi=xyz.max(axis=0)
        mat=np.empty(len(mesh.loop_triangles),np.int32)
        mesh.loop_triangles.foreach_get('material_index',mat)
        tris=np.empty(len(mesh.loop_triangles)*3,np.int32)
        mesh.loop_triangles.foreach_get('loops',tris);tris=tris.reshape((-1,3))
        vi=np.empty(len(mesh.loops),np.int32)
        mesh.loops.foreach_get('vertex_index',vi)
        uv=np.zeros((len(mesh.loops),2),np.float32)
        if mesh.uv_layers.active:
            mesh.uv_layers.active.data.foreach_get('uv',uv.reshape(-1))
        normals=np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get('normal',normals)
        tex=[]
        for j,m in enumerate(mesh.materials):
            if not m:continue
            ix=tris[mat==j].ravel()
            if not len(ix):continue
            tex.append([m.name,len(ix)//3])
            vs=vi[ix]
            data=np.hstack((xyz[vs],normals.reshape(-1,3)[vs],uv[ix]))
            # Keep seam vertices distinct. Do not quantise UVs spanning a texture boundary.
            unique,indices=np.unique(data.round(6),axis=0,return_inverse=True)
            np.savez_compressed(out/(obj.name+'_'+str(j)+'.npz'),v=unique.astype('f4'),i=indices.astype('u4'))
            tex[-1].append(j)
        catalogue[obj.name]=[lo.tolist(),hi.tolist(),tex]
    out.mkdir(parents=True,exist_ok=True)
    selected={
        'tree_small_02': ['tree_small_02_LOD1'],
        'shrub_04': ['shrub_04_'+s+'_LOD2' for s in 'abcd'],
        'shrub_01': ['shrub_01_'+s+'_LOD3' for s in 'fhi'],
        'shrub_02': ['shrub_02_'+s+'_LOD2' for s in 'abcd'],
        'grass_medium_01': ['grass_medium_01_'+s+'_LOD2' for s in ['mid_a','large_b','tall_c','small_a']],
    }
    for key in opt.get("species",['tree_small_02','shrub_04']):
        with b.data.libraries.load(str(folder/(key+'_1k.blend')),link=False) as (src,target):
            target.objects=[a for a in src.objects if a in selected[key]]
            if len(target.objects)!=len(selected[key]):raise ValueError('植物母版缺失 '+key)
        for obj in target.objects:
            if obj is None or obj.type!='MESH':continue
            col.objects.link(obj);obj.hide_render=False;obj.hide_viewport=False
            obj.location.x=len(catalogue)*5.
            bake(obj)
            if obj.name=='tree_small_02_LOD1' and opt.get('intermediate'):
                bake(middle_tree(b,out,obj))
                for far in (False,True):bake(landscape_tree(b,out,obj,far))
    if len(catalogue)<2:raise ValueError("没有读到树木与下层枝叶")
    for db in list(b.data.user_map()):
        if db.library_weak_reference and not db.library:
            duplicate=db.copy();db.user_remap(duplicate)
    for im in b.data.images:
        if im.source=='FILE' and im.users and not im.packed_file:
            name=Path(im.filepath.replace('\\','/')).name
            im.filepath=str(folder/'textures'/name);im.reload();im.pack()
            im.filepath='//textures/'+name
    (out/'index.json').write_text(json.dumps(catalogue,ensure_ascii=False,indent=2),encoding='utf8')


def landscape_tree(b,out,detail,distant):
    """Aggregate local leaf sprays in 3-D scan cells. Nothing is aligned to the camera."""
    import numpy as np, math
    tag='tree_small_02_grove' if distant else 'tree_small_02_avenue'
    pitch=.457 if distant else .264
    gen=np.random.default_rng(1020+int(distant))
    src=np.load(out/'tree_small_02_LOD1_1.npz')['v']
    x=src[:,:3].astype('f8')
    _,cell,count=np.unique(np.floor(x/pitch).astype('i4'),axis=0,return_inverse=True,return_counts=True)
    cell=cell.reshape(-1)
    centers=np.array([np.bincount(cell,weights=x[:,i])/count for i in range(3)]).T
    base=centers.mean(axis=0);vs=[];faces=[];tex=[];slots=[]
    # Simplify just the solid wood, using Blender's non-destructive quadric collapse.
    for slot,quota in [(0,255 if distant else 710),(2,392 if distant else 1210)]:
        shape=np.load(out/f'tree_small_02_LOD1_{slot}.npz')
        vertices=shape['v'];tri=shape['i'].reshape(-1,3)
        xyz,inv=np.unique(vertices[:,:3].round(5),axis=0,return_inverse=True)
        triangles=inv.reshape(-1)[tri]
        valid=np.all(np.diff(np.sort(triangles,axis=1),axis=1)>0,axis=1)
        if slot==0:
            # Hundreds of disconnected 2 mm twigs stop a single Decimate at 10k triangles.
            # Retain complete major branches (not random triangles) before simplification.
            labels=np.arange(len(xyz))
            while True:
                ids=labels[triangles]
                roots=ids.min(1)[:,None]
                if np.all(ids==roots):break
                np.minimum.at(labels,triangles,roots)
                labels=labels[labels]
            low=np.full_like(xyz,np.inf);high=-low.copy()
            np.minimum.at(low,labels,xyz);np.maximum.at(high,labels,xyz)
            spans=np.linalg.norm(np.maximum(high-low,0.),axis=1)
            keep=np.argsort(spans)[-(11 if distant else 34):]
            valid&=np.isin(labels[triangles[:,0]],keep)
        selected=triangles[valid]
        idx,subset=np.unique(selected.reshape(-1),return_inverse=True)
        selected_xyz=xyz[idx]
        temp=b.data.meshes.new(tag+' segment')
        temp.from_pydata(selected_xyz.tolist(),[],subset.reshape(-1,3).tolist())
        layer=temp.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',vertices[tri[valid].ravel(),6:8].astype('f4').ravel())
        temp.update()
        probe=b.data.objects.new(tag+' segment',temp)
        b.context.scene.collection.objects.link(probe)
        try:
            reduce=probe.modifiers.new('母版简化','DECIMATE')
            reduce.ratio=min(1.,quota/len(selected))
            reduce.use_collapse_triangulate=True
            deps=b.context.evaluated_depsgraph_get()
            reduced=probe.evaluated_get(deps).data;reduced.calc_loop_triangles()
            offset=len(vs)
            vs.extend(tuple(p.co) for p in reduced.vertices)
            uv=reduced.uv_layers.active.data
            for t in reduced.loop_triangles:
                faces.append([offset+i for i in t.vertices])
                tex.extend([tuple(uv[li].uv) for li in t.loops]);slots.append(slot)
        finally:
            b.data.objects.remove(probe,do_unlink=True)
            b.data.meshes.remove(temp)
    unit=lambda v:v/max(1e-8,float(np.linalg.norm(v)))
    directions=[np.array([0.,0.,1.]),np.array([1.,0.,0.])]
    for j,c in enumerate(centers):
        # Preserve sparse tips. Each fan's tilt and span follows its position and local leaf density.
        if count[j]<(32 if distant else 12):continue
        density=min(1.,(count[j]/(870. if distant else 279.))**.346)
        radius=pitch*(.343+.239*density)
        radial=unit(c-base)
        n0=unit(.6*radial+.55*gen.normal(size=3)+[0,0,.217])
        r=unit(np.cross(n0,directions[1 if abs(n0[2])>.92 else 0]))
        for copy in range(1+int(count[j]>596) if distant else 1+int(count[j]>132)):
            axis=unit(n0*(1.-copy)+r*copy+.19*gen.normal(size=3))
            up=unit(np.cross(axis,r+.831*gen.normal(size=3)))
            right=np.cross(up,axis)
            at=c+gen.uniform(-.17,.17,3)*pitch
            offset=len(vs)
            width=radius*gen.uniform(.866,1.204)
            height=radius*gen.uniform(.823,1.106)
            clips=[(.029,.056,.486,.937),(.053,.257,.682,.969),(.121,.378,.834,.968)]
            left,bottom,right0,top=clips[int(gen.integers(0,3))]
            for a,d in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                vs.append(tuple(at+right*a*width+up*d*height+axis*(a*d)*.16*radius))
            uv=[(left,bottom),(right0,bottom),(right0,top),(left,top)]
            for inds in [(0,1,2),(2,3,0)]:
                faces.append([offset+i for i in inds])
                slots.append(1);tex.extend([uv[i] for i in inds])
    geo=b.data.meshes.new('林冠 • 远景枝群' if distant else '行道树 • 空间枝群')
    geo.from_pydata(vs,[],faces)
    for j in range(3):geo.materials.append(detail.data.materials[j])
    geo.polygons.foreach_set('material_index',np.asarray(slots,'i4'))
    geo.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(tex,'f4').ravel())
    geo.update()
    obj=b.data.objects.new(tag,geo);b.context.scene.collection.objects.link(obj)
    obj.location.x=-17 if distant else -10
    return obj

