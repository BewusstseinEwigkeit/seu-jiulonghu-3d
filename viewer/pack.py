"""Compile one offline HTML with no fetch, external runtime, CDN or installed node requirement."""
from pathlib import Path
from io import BytesIO
import base64, gzip, hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'modules'))
from campus import scans
ROOT=Path(__file__).resolve().parent
def encode_plants(where,assets):
    where.mkdir(parents=True,exist_ok=True)
    result={}
    for n,name in enumerate(['tree_small_02_leaves','shrub_02','shrub_04','grass_medium_01','shrub_01','potted_plant_02_leaves','periwinkle_plant']):
        key='leaf'+str(n)
        tex=assets/'textures'
        file=where/(name+'.webp')
        if not file.exists():
            source=next(tex.glob(name+'_diff_1k.*'))
            im=Image.open(source).convert('RGBA')
            alpha=np.array(Image.open(tex/(name+('_opacity' if name=='periwinkle_plant' else '_alpha')+'_1k.png')))
            if alpha.dtype!=np.uint8:alpha=(alpha/257.).astype('u1')
            if alpha.ndim==3:alpha=alpha[:,:,0]
            im.putalpha(Image.fromarray(alpha));im.save(file,'WEBP',quality=91,method=4,exact=True)
        result[key]=file
    return result
def scan(source,folder,assets):
    index=json.loads((source/'index.json').read_text(encoding='utf8'))
    header={};data=bytearray()
    for key in scans.PROPS:index[key]=[None,None,[(key,0,0)]]
    for key,(lo,hi,rows) in index.items():
        for name,nt,idx in rows:
            if key in scans.PROPS:v,vi=scans.raw(assets,key)
            else:
                s=np.load(source/(key+'_'+str(idx)+'.npz'))
                v=s['v'];vi=s['i'].reshape(-1)
            # Compact, per-channel quantisation. Positions retain submillimetre accuracy.
            vals=v[:,[0,1,2,6,7]]
            mi=vals.min(0);scale=(vals.max(0)-mi).clip(min=1e-6)
            packed=np.rint((vals-mi)*65535./scale).clip(0,65535).astype('<u2')
            unit=(v[:,3:6].clip(-1,1)*127).round().astype('i1')
            wide=len(v)>65534
            ident=key+':'+str(idx)
            header[ident]=[len(data),len(v),len(vi),wide,mi.tolist(),scale.tolist()]
            data.extend(packed.T.copy().tobytes());data.extend(unit.T.copy().tobytes())
            data.extend(b'\0'*(-len(data)%4));data.extend(vi.astype('<u4' if wide else '<u2').tobytes())
            data.extend(b'\0'*(-len(data)%4))
    (folder/'forest.json').write_text(json.dumps(header,separators=(',',':')),encoding='utf8')
    (folder/'forest.gz').write_bytes(gzip.compress(data,compresslevel=4,mtime=0))
def encode(root,assets):
    folder=root/'package';folder.mkdir(exist_ok=True)
    stamp=hashlib.sha256((root/'botany/index.json').read_bytes()+Path(__file__).read_bytes()+Path(scans.__file__).read_bytes()).hexdigest()
    if not (folder/'forest.version').exists() or (folder/'forest.version').read_text()!=stamp:
        scan(root/'botany',folder,assets)
        (folder/'forest.version').write_text(stamp)
    files=encode_plants(folder,assets)
    from transfer import cached
    baked=cached(root)
    if not baked:raise ValueError('静态光照已经过期，请运行 library.py walk 补算')
    files['patch'],files['patchInfo']=baked
    for j,name in enumerate(['granite_tile_03','dirty_concrete','concrete_floor_02','oak_veneer_01','asphalt_02','grass_ground',
                             'leafy_grass','wood_floor_deck','terrazzo_tiles','japanese_camphor_bark','concrete_wall_006']):
        files['tex'+str(j)]=assets/(name+'_diff_1k.jpg')
    for j,name in enumerate(['grass_ground','asphalt_02','oak_veneer_01']):files['tex'+str(11+j)]=assets/(name+'_nor_gl_1k.jpg')
    from irradiance import build as irradiance
    irradiance(root)
    files['field']=folder/'light.gz'
    from footprints import build as contact
    files['contact']=contact(root)
    files['scroll']=ROOT.parent/'assets'/'丝路长卷.png'
    files['projected']=ROOT.parent/'assets'/'讲堂投影.webp'
    files['leaves']=ROOT.parent/'assets'/'水墨册页.png'
    files['stationery']=ROOT.parent/'assets'/'文房器物.png'
    files['figures']=ROOT.parent/'assets'/'人物四景.png'
    files['album']=ROOT.parent/'assets'/'书画小品.png'
    files['inkpaper']=ROOT.parent/'assets'/'江南六景.png'
    files['memory']=ROOT.parent/'assets'/'学习书房展板.png'
    files['fresco']=ROOT.parent/'assets'/'丝路壁画.png'
    files['evening']=assets/'kloppenheim_06_2k.hdr'
    files['tex14']=assets/'textures/tree_small_02_diff_1k.jpg'
    files['tex15']=assets/'textures/rock_moss_set_01_diff_1k.jpg'
    files['tex16']=assets/'textures/potted_plant_02_pot_diff_1k.jpg'
    files['tex17']=assets/'oak_veneer_01_rough_1k.jpg'
    files['tex18']=assets/'terrazzo_tiles_rough_1k.jpg'
    for j,key in enumerate(('leaves_nor_gl','leaves_rough','pot_nor_gl','pot_rough')):
        files['tex'+str(19+j)]=assets/'textures'/('potted_plant_02_'+key+'_1k.jpg')
    files.update(signs=root/'full_sign.png',forest=folder/'forest.gz',header=folder/'forest.json',sky=assets/'derelict_airfield_01_2k.hdr')
    return files
def worker(root,assets,dest,modules):
    folder=root/'package'
    files=encode(root,assets)
    files['geometry']=folder/'full.gz'
    files['geometry'].write_bytes(gzip.compress((root/'full.json').read_bytes(),compresslevel=5,mtime=0))
    subprocess.run(['node',str(ROOT/'bundle.cjs'),str(modules),str(folder/'app.js')],cwd=ROOT,check=True,
                   creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    html=(ROOT/'walk.html').read_text(encoding='utf8')
    script=(folder/'app.js').read_text(encoding='utf8').replace('</script','<\\/script')
    license_=(modules/'three/LICENSE').read_text(encoding='utf8')
    head,tail=html.split('<!--BUNDLE-->')
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix('.partial.html')
    with tmp.open('wb') as f:
        f.write((head+'\n<!--\n'+license_+'\n-->\n').encode('utf8'))
        for k,p in files.items():
            f.write(('<script id="data-'+k+'" type="application/octet-stream">').encode())
            f.write(base64.b64encode(p.read_bytes()))
            f.write(b'</script>\n')
        f.write(('<script>'+script+'</script>'+tail).encode('utf8'))
    os.replace(tmp,dest)
    print(dest,round(dest.stat().st_size/1048576,2),'MiB')
if __name__=='__main__':
    root=Path(sys.argv[1]);assets=Path(os.environ['STUDIO_ASSETS'])
    if len(sys.argv)<3:encode(root,assets)
    else:worker(root,assets,Path(sys.argv[2]),Path(os.environ.get('STUDIO_NODE',root.parent/'node_modules')))

