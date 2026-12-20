"""Minimal typed accessor reader for our fixed, local, licensed glTF asset list."""
from pathlib import Path
import json
from functools import lru_cache
import numpy as np

@lru_cache(maxsize=4)
def source(folder,asset):
    doc=json.loads((folder/(asset+'_1k.gltf')).read_text(encoding='utf8'))
    return doc,(folder/(asset+'.bin')).read_bytes()
def geometry(folder,asset,i,scale=1,offset=0):
    doc,raw=source(folder,asset)
    node=doc['nodes'][i]
    p=doc['meshes'][node['mesh']]['primitives'][0]
    def arr(ident):
        info=doc['accessors'][ident]
        view=doc['bufferViews'][info['bufferView']]
        tp={5126:'<f4',5123:'<u2',5125:'<u4'}[info['componentType']]
        n={'VEC2':2,'VEC3':3,'SCALAR':1}[info['type']]
        return np.frombuffer(raw,dtype=tp,count=info['count']*n,
                             offset=view.get('byteOffset',0)+info.get('byteOffset',0)).reshape(-1,n)
    xyz=arr(p['attributes']['POSITION']).copy()
    no=arr(p['attributes']['NORMAL']).copy()
    uv=arr(p['attributes']['TEXCOORD_0']).copy()
    if asset=='potted_plant_02':xyz+=np.array(node.get('translation',[0,0,0]))
    elif 'rock' in asset:xyz[:,1]-=xyz[:,1].min()
    xyz=xyz[:,[0,2,1]];xyz[:,1]*=-1;xyz*=scale;xyz[:,2]+=offset
    no=no[:,[0,2,1]];no[:,1]*=-1
    uv[:,1]=1.-uv[:,1]
    return np.hstack([xyz,no,uv]).astype('<f4'),arr(p['indices']).reshape(-1).astype('<u4')
PROPS={
    '石甲':['rock_moss_set_01',0,.453,-.042,'moss'],
    '石乙':['rock_moss_set_01',1,.446,-.024,'moss'],
    '石丙':['rock_moss_set_01',3,.536,-.059,'moss'],
    '石丁':['rock_moss_set_01',4,.527,-.059,'moss'],
    '盆':['potted_plant_02',0,1.33,0,'claypot'],
    '蕨':['potted_plant_02',1,1.33,0,'pothos'],
    '花甲':['periwinkle_plant',0,1.27,0,'bloom'],
    '花乙':['periwinkle_plant',1,1.65,0,'bloom']}
def raw(folder,key):
    a,i,s,z,m=PROPS[key]
    v,ix=geometry(folder,a,i,s,z)
    return naturalise(v,ix) if key=='蕨' else (v,ix)
def expand(data,folder):
    for name,g in data['lib'].items():
        for key in g.get('props',[]):
            v,ix=raw(folder,key)
            g['surface'].append([PROPS[key][4],v[:,:3].tolist(),ix.reshape(-1,3).tolist(),v[:,6:8].tolist()])


def naturalise(v,index):
    """Preserve petiole attachments and the measured cultivar's silhouette.
    Separate botanical islands, bend the blades along their own vein fields,
    and assign a repeat tile for variation in pigments and sheen."""
    parent=list(range(len(v)))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    for i,j,k in index.reshape(-1,3):
        root=find(i)
        for t in (j,k):parent[find(t)]=root
    ids=np.array([find(i) for i in range(len(v))])
    leaves=[i for i in sorted(set(ids)) if np.ptp(v[ids==i,6])>.12]
    if len(leaves)!=21:raise ValueError('扫描植物的叶片与原始模型不一致')
    stems=v[~np.isin(ids,leaves),:3].astype('f')
    rng=np.random.default_rng(61357)
    # Anchor at the nearest stem. Keep the first 17 mm of every joint intact.
    for j,key in enumerate(leaves):
        hit=np.flatnonzero(ids==key)
        xyz=v[hit,:3];uv=v[hit,6:].copy()
        nearest=np.full(len(hit),1e6)
        for part in range(0,len(stems),192):
            d=xyz[:,None,:]-stems[None,part:part+192,:]
            nearest=np.minimum(nearest,np.einsum('ijk,ijk->ij',d,d).min(axis=1))
        root=xyz[nearest.argmin()]
        extent=np.ptp(uv,axis=0)
        a,b=((uv-uv.min(axis=0))/extent).T
        u=2.*a-1.
        radius=np.linalg.norm(xyz-root,axis=1)
        strength=np.clip((radius-.017)/(radius.max()-.017),0.,1.)
        r,s,t,h=rng.uniform(-1.,1.,4)
        tag=1+(j*13)%21
        # The petioles do not all carry mature, fully spread blades.
        # Roll a young blade about its midrib, preserving the rooted portion.
        axes=np.linalg.lstsq(np.stack((np.ones_like(a),a,b),axis=-1),xyz,rcond=None)[0]
        vein=axes[2]/np.linalg.norm(axes[2])
        across=axes[1]-vein*np.dot(axes[1],vein)
        across/=np.linalg.norm(across)
        normal=np.cross(vein,across)
        span=(xyz-root)@across
        rate={17:1.64,14:.67,19:-.47,2:.335,10:.661,13:-.22}.get(tag,.224*s)
        if abs(rate)>.03:
            k=2.*rate/max(.01,np.ptp(span))
            angle=span*k
            fade=np.clip((radius-.014)/.034,0.,1.)
            xyz+=((np.sin(angle)/k-span)*fade)[:,None]*across
            xyz+=(((1.-np.cos(angle))/k)*fade)[:,None]*normal
        rotate={17:.56,19:-.207,14:.26,13:-.092}.get(tag,.091*r)
        side=xyz-root
        rot=rotate*np.clip((radius-.014)/.067,0.,1.)
        xyz[:,0]=root[0]+side[:,0]*np.cos(rot)-side[:,1]*np.sin(rot)
        xyz[:,1]=root[1]+side[:,0]*np.sin(rot)+side[:,1]*np.cos(rot)
        curve=(.036*r*strength**2+.018*s*u**2+.011*t*u*b)
        flutter=.0029*np.sin(13.41*b+17.7*u+32.*r)*np.abs(u)
        fold=radius.max()*(.061*r+.041*s*np.sin(4.*b+1.2))*(u**2)
        xyz+=(strength*(curve+flutter+fold))[:,None]*v[hit,3:6]
        xyz[:,2]-=strength**1.71*(.012+h*.034)
        xyz[:,:2]+=(xyz-root)[:,:2]*strength[:,None]*(.111*s+.035*(b-.5))[:,None]
        v[hit,:3]=xyz
        # Warp the original UV islands in their interior, holding alpha boundaries and joints.
        fade=16.*a*(1.-a)*b*(1.-b)*np.clip(strength*6.,0.,1.)
        uv[:,0]+=fade*(.024*h*np.cos(6.12*b)+.017*s)*extent[0]
        uv[:,1]+=fade*(.043*r*np.sin(4.741*b+.83)+.021*t*u)*extent[1]
        # Age is independent of size. Store it as a repeat index, never an atlas seam.
        tile={17:2,2:17,14:7,7:14,13:16,16:13,21:9,9:21}.get(tag,tag)
        uv[:,0]=np.clip(uv[:,0],.00051,.99949)+tile
        v[hit,6:]=uv
    # Reconstruct smooth lighting normals, keeping the orientation of the original.
    f=index.reshape(-1,3);xyz=v[:,:3]
    nf=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]])
    nn=np.zeros_like(xyz)
    for side in range(3):np.add.at(nn,f[:,side],nf)
    norm=np.maximum(1.e-13,np.linalg.norm(nn,axis=1))
    present=np.isin(ids,leaves)&(norm>1.e-10)
    nn/=norm[:,None]
    nn[np.sum(nn*v[:,3:6],axis=1)<0]*=-1
    v[present,3:6]=nn[present]
    return v,index

