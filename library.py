"""One metre-scale source, two offline products. Rebuild dependencies in order."""
import argparse, os, json, subprocess, sys, hashlib
from pathlib import Path
from assets.fetch import ensure
from pipeline.resources import exclusive

ROOT=Path(__file__).resolve().parent
RAW=ROOT/'assets'
def write(path,data):
    raw=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()
    if not path.exists() or raw!=path.read_bytes():
        tmp=path.with_suffix('.partial')
        tmp.write_bytes(raw);os.replace(tmp,path)
def run(*args):
    cmd=[str(s) for s in args]
    with subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                      text=True,encoding='utf8',errors='replace',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as child:
        for line in child.stdout:print(line,end='',flush=True)
        if child.wait():raise SystemExit(child.returncode)
def stock(cache,src,restore):
    required=[]
    with exclusive():
        for name in ('CC0.json','全馆素材.json'):
            manifest=RAW/name
            ensure(src,restore,manifest)
            required.extend(src/i['name'] for i in json.loads(manifest.read_text(encoding='utf8')))
    return required
def native(module,dst,opts,inputs,slot,asset=False,force=False):
    args=[sys.executable,'studio.py','build','modules/'+module+'.py',dst,'--options',opts,'--slot',slot]
    for f in sorted(set(inputs)):args.extend(['--input',f])
    if asset:args+=['--kind','asset']
    if force:args+=['--force']
    run(*args)
def prepare(cache,src,required):
    species=['tree_small_02','shrub_04','shrub_01','shrub_02','grass_medium_01']
    scans=cache/'botany';trees=cache/'植物源.blend'
    write(cache/'scans.json',dict(asset_root=str(src),garden=str(scans),species=species,intermediate=True))
    inputs=[x for x in required if x.name.startswith(tuple(species))]
    def complete():
        index=scans/'index.json'
        if not index.is_file():return False
        catalogue=json.loads(index.read_text(encoding='utf8'))
        return all((scans/(k+'_'+str(i)+'.npz')).is_file() for k,(_,_,rows) in catalogue.items() for _,_,i in rows)
    native('garden_scans',trees,cache/'scans.json',inputs,'植物母版',True,not complete())
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def layout(cache,force=False):
    # Do not serialize the full scene after an HTML-only edit; never silently ship a stale layout.
    modules=ROOT/'modules'
    inputs=[modules/'site_plan.py',RAW/'九龙湖场地.json',RAW/'校园远景.json',RAW/'门额轮廓.json']
    inputs.extend(p for k in ('campus','portico') for p in sorted((modules/k).glob('*.py')) if p.name!='native.py')
    source={str(p.relative_to(ROOT)):digest(p) for p in inputs}
    font=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/msyhbd.ttc'
    for f in (font,font.with_name('simkai.ttf')):
        if f.is_file():source[f.name]=digest(f)
    stamp=cache/'layout.check.json'
    def snapshot():
        return dict(source=source,result={p.name:digest(p) for p in (cache/'full.json',cache/'full_sign.png') if p.exists()})
    try:old=json.loads(stamp.read_text(encoding='utf8'))
    except (OSError,ValueError):old={}
    with exclusive():
        if force or old!=snapshot() or len(old.get('result',{}))<2:
            run(sys.executable,'modules/site_plan.py',cache,'--stage','full')
        run('node','viewer/paths.mjs',cache/'full.json')
        write(stamp,snapshot())
def scene(cache,src,required,dst,zone='full'):
    from viewer.transfer import GALLERY
    opts=cache/(zone+'.opts')
    zones={'reading':['01 ','02 ','03 ','04 ','05 ','06 ','07 ','2'],
           'gallery':list(GALLERY),
           'fifth':['01 ','02 ','03 ','04 ','05 ','06 ','07 ','20 室内照明/5F','25 '],
           'first':['01 ','02 ','03 ','04 ','05 ','06 ','07 ','20 室内照明/1F','21 '],
           'outside':['0','1','20 ','22 ','26 '],
           'west':['01 ','02 ','03 ','04 ','05 ','06 ','07 ','20 ','22 ','26 '],
           'study':['01 南入口/中空蓝灰玻璃','01 南入口/成对翼柱','01 南入口/悬挑石柱','05 楼层结构/2F','05 楼层结构/3F','06 垂直交通/东侧','20 室内照明/2F','22 馆舍/A201','22 馆舍/南门横厅','22 馆舍/二层服务大厅'],
           'full':[]}
    main={'gallery':'饭牛草堂','fifth':'饭牛草堂','first':'朗读亭','reading':'西廊','outside':'东配楼','west':'展览中心','study':'学习书房','full':'全馆鸟瞰'}[zone]
    write(opts,dict(asset_root=str(src),layout=str(cache/'full.json'),main=main,zone=zone,load=zones[zone],
        sky='derelict_airfield_01_2k.hdr',detail='4k',turn=109,ev=.62,wb=5310 if zone in ('gallery','fifth') else 7060,
        garden=str(cache),signs=str(cache/'full_sign.png')))
    inputs=[cache/f for f in ['full.json','full_sign.png','植物源.blend','botany/index.json']]
    inputs.extend(required)
    for name in ['campus','portico']:inputs.extend((ROOT/'modules'/name).glob('*.py'))
    inputs.extend([ROOT/'modules/site_plan.py',RAW/'门额轮廓.json',RAW/'丝路壁画.png',RAW/'丝路长卷.png',RAW/'学习书房展板.png',RAW/'江南六景.png',RAW/'书画小品.png',RAW/'文房器物.png',RAW/'水墨册页.png',RAW/'人物四景.png',RAW/'讲堂投影.webp',RAW/'九龙湖场地.json',RAW/'校园远景.json',RAW/'全馆素材.json',RAW/'CC0.json'])
    native('campus_scene',dst,opts,inputs,'全馆' if zone=='full' else '校区分区_'+zone)
def browser(cache,dst):
    with exclusive():run(sys.executable,'viewer/pack.py',cache,dst)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',choices=['all','assets','prepare','layout','native','walk','check'])
    p.add_argument('--cache',type=Path,default=Path(os.getenv('STUDIO_STATE',ROOT/'.runtime/library')))
    p.add_argument('--source',type=Path,default=Path(os.getenv('STUDIO_ASSETS',RAW/'CC0')))
    p.add_argument('--blend',type=Path)
    p.add_argument('--zone',choices=['full','reading','outside','west','study','first','fifth','gallery'],default='full',help='native 可独立加载馆舍、外景、一楼、二楼、五楼、学习书房或全馆')
    p.add_argument('--html',type=Path)
    p.add_argument('--fetch',action='store_true',help='仅在重建缺少原始资产时按摘要补齐源文件')
    a=p.parse_args();cache=a.cache.resolve();src=a.source.resolve();cache.mkdir(exist_ok=True,parents=True)
    os.environ.update(STUDIO_STATE=str(cache),STUDIO_ASSETS=str(src),PYTHONUTF8='1')
    os.environ.setdefault('STUDIO_NODE',str(ROOT/'viewer/node_modules'))
    if a.zone!='full' and a.target!='native':p.error('--zone 只用于 native 单独分区')
    html=(a.html or cache/'live.html').resolve();dst=(a.blend or cache/(a.zone+'.blend')).resolve()
    if a.target in ('all','assets','prepare','native','walk'):required=stock(cache,src,a.fetch)
    if a.target in ('all','prepare'):prepare(cache,src,required)
    if a.target in ('all','layout','walk','native'):layout(cache,a.target=='layout')
    if a.target in ('all','native'):scene(cache,src,required,dst,a.zone)
    if a.target in ('all','walk'):
        from viewer.transfer import cached,generate,EDGE,SAMPLES
        if not cached(cache):
            scene(cache,src,required,cache/'gallery.blend','gallery')
            generate(cache,EDGE,SAMPLES)
        browser(cache,html)
    if a.target in ('all','check'):
        run('node','viewer/paths.mjs',cache/'full.json')
        run(sys.executable,'tests/walk_browser.py',html)

if __name__=='__main__':main()
