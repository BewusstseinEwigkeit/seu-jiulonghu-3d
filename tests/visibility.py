"""A/B opaque coverage in the real WebGL pipeline, including the same reflections."""
import sys,os,json,time
from pathlib import Path
import numpy as np,cv2
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from viewer.measure import measurement

def evaluate(path,views,folder,wide=1100):
    results={'resolution':[wide,round(.60*wide)],'views':[],'errors':[]}
    folder.mkdir(exist_ok=True,parents=True)
    errors=results['errors']
    # 1100x660 single context. Fuller assembly 2335 MiB includes Python, net loss of system RAM 2067 MiB.
    # Keep a further 10% on the incremental peak. Larger viewports use the walkthrough envelope.
    import psutil
    reserved=max(0,psutil.Process().memory_info().rss//2**20)
    ram=max(2480,round(2335*1.1)-reserved) if wide<=1100 else 2590
    with measurement(results,folder,ram=ram,vram=1250),sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking','--no-proxy-server','--enable-webgl'])
        ctx=b.new_context(offline=True,viewport={'width':wide,'height':round(.60*wide)})
        page=ctx.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)[:1123]))
        page.on('console',lambda m:errors.append(m.text[:1123]) if m.type=='error' or m.type=='warning' and any(k in m.text for k in ('GL_INVALID_', 'too many errors','X3595','CONTEXT_LOST')) else None)
        page.goto(path.as_uri()+'#check')
        page.wait_for_function("document.body.dataset.ready==='1'",timeout=42000)
        page.keyboard.press('h')
        page.wait_for_function("getComputedStyle(document.querySelector('#start')).opacity==='0'&&getComputedStyle(document.querySelector('#ui')).opacity==='0'")
        if errors:raise ValueError(errors[:2])
        titles=page.evaluate('check.views.map(row=>row[0])')
        if not views:views=range(len(titles))
        for view in views:
            frames=[]
            obs=dict(id=view,name=titles[view])
            for enabled,label in ((False,'baseline'),(True,'culled')):
                t=time.perf_counter()
                page.evaluate('([i,b])=>{check.visibility(b);check.go(i)}',[view,enabled])
                page.wait_for_function("check.stats.sample>=8",timeout=14000)
                stat=page.evaluate('check.stats')
                obs[label]=[stat['triangles'],stat['draws'],stat.get('occluded'),round(time.perf_counter()-t,4)]
                shot=page.screenshot(path=str(folder/(label+str(view)+'.png')))
                frames.append(cv2.imdecode(np.frombuffer(shot,np.uint8),cv2.IMREAD_COLOR))
            delta=cv2.absdiff(frames[0],frames[1])
            obs.update(mae=round(float(np.mean(delta)),6),changed=round(float(np.mean(delta.max(axis=2)>12)),7),
                       savings=round(1-obs['culled'][0]/max(1,obs['baseline'][0]),4))
            results['views'].append(obs)
            print(view,obs['name'],'三角面减少',obs['savings'],'平均色差',obs['mae'],'差异像素比例',obs['changed'],flush=True)
        b.close()
    (folder/'summary.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
    print(results['resources'])
    if errors:raise AssertionError(errors[:2])
    if any(row['changed']>.0005 and (row['id'] in (3,4,15,18,19,26,29,31,32,35,36,38,40,41,44,45) or row['id']>=46) for row in results['views']):
        raise AssertionError('室内有明显像素差异，请看对应机位截图并核查几何遮挡。')
if __name__=='__main__':
    html=Path(sys.argv[1]).resolve()
    root=Path(os.environ.get('STUDIO_STATE',html.parent))
    evaluate(html,list(map(int,sys.argv[2:])),root/'visibility')

