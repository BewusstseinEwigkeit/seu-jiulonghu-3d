"""Exercise live cabinet reflections from two aisles, both ends and a moving eye.
Capture using the viewer's own P action with no colour correction or screen overlays.
"""
from pathlib import Path
import sys,os,json,math,hashlib,time,re
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from viewer.measure import measurement
from viewer.plates import read_image

def gallery(src,folder,views,wide=1440):
    folder.mkdir(exist_ok=True,parents=True)
    high=2*wide//3
    result={'size':[wide,high],'photos':[],'errors':[]}
    def error(x):result['errors'].append(str(x)[:330])
    with measurement(result,folder,ram=2780 if wide<=1500 else 3050,vram=1470 if wide<=1500 else 1660),sync_playwright() as p:
        b=p.chromium.launch(headless=True,channel='chrome',args=['--no-proxy-server','--enable-webgl','--disable-background-networking'])
        ctx=b.new_context(offline=True,viewport=dict(width=wide,height=high),accept_downloads=True)
        page=ctx.new_page()
        page.on('pageerror',error)
        page.on('console',lambda msg:error(msg.text) if msg.type=='error' or msg.type=='warning' and re.search(r'GL_INVALID_|X3595|context lost|too many errors',msg.text,re.I) else None)
        page.on('request',lambda req:error('外部资源') if req.url.startswith(('https:','http:')) else None)
        page.goto(src.as_uri()+'#check')
        page.wait_for_function("document.body.dataset.ready==='1'",timeout=47000)
        page.keyboard.press('h')
        page.wait_for_function("getComputedStyle(document.querySelector('#ui')).opacity==='0'")
        def wait():
            page.wait_for_function('check.stats.sample===8',timeout=15000)
            if result['errors']:raise ValueError(result['errors'][:2])
            return page.evaluate('check.stats')
        def record(tag,face=-1):
            shot=wait()
            if face>=0:
                assert shot['refraction'] and shot['planes'][face]==1,(tag,shot['planes'],shot['refraction'])
            path=folder/(str(tag)+'.png')
            with page.expect_download(timeout=9000) as dl:page.keyboard.press('p')
            dl.value.save_as(path)
            (w,h),digest=read_image(path)
            assert (w,h)==(wide,high)
            result['photos'].append(dict(id=tag,pos=shot['pos'],planes=shot['planes'],refraction=shot['refraction'],sha=digest,
                                        night=shot['night'],draws=shot['draws'],triangles=shot['triangles']))
            print(tag,shot['planes'],shot['refraction'],shot['draws'],digest[:7],flush=True)
        for i in views:
            page.evaluate('i=>check.go(i)',i)
            record(i,{57:0,60:0,63:2,65:1,68:2}.get(i,-1))
        for key,eye,aim,lens,bank in [
               ('west',[22.09,17.395,16.32],[22.91,17.139,15.919],36,2),
               ('east',[33.725,16.741,16.099],[32.929,16.401,15.889],33,2),
               ('north',[25.607,17.988,16.318],[27.141,17.104,15.813],35,1),
               ('south',[25.607,15.588,16.318],[27.141,16.401,15.813],35,0)]:
            page.evaluate("v=>check.pose(v[0],v[1],'fly',v[2])",[eye,aim,lens])
            record(key,bank)
        # The same subject seen from three positions along the public aisle.
        page.evaluate("check.pose([31.04,15.542,16.523],[31.04,16.403,15.838],'walk',37)")
        record('shift0',0)
        for i in (1,2):
            x=page.evaluate('check.stats.pos[0]')
            page.keyboard.down('d')
            try:page.wait_for_function('x=>check.stats.pos[0]-x>.355',arg=x,timeout=4000)
            finally:page.keyboard.up('d')
            record('shift'+str(i),0)
        page.evaluate("check.go(57)")
        page.keyboard.press('n')
        record('night57',0)
        assert result['photos'][-1]['night']
        b.close()
    assert len(result['photos'])==len(set(r['sha'] for r in result['photos']))
    assert not result['errors'],result['errors'][:3]
    result['hash']=hashlib.sha256(src.read_bytes()).hexdigest()
    (folder/'result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf8')
    print(result['resources'])
if __name__=='__main__':
    html=Path(sys.argv[1]).resolve()
    state=Path(os.environ.get('STUDIO_STATE',ROOT/'.runtime/library'))
    gallery(html,state/sys.argv[2],list(map(int,sys.argv[4:])) or range(55,69),int(sys.argv[3]))
