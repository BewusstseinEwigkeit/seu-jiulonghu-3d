"""End-to-end offline acceptance. Real GPU, browser keys and pointers, no mocked renderer."""
import os, sys, time, json, math, re
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from viewer.measure import measurement

def run(src,root,full=True):
    folder=root/'walkthrough';folder.mkdir(exist_ok=True,parents=True)
    result={'size_mib':round(src.stat().st_size/2**20,2),'errors':[],'warnings':[],'requests':[],'path':[]}
    def note(t,entry):
        s=str(entry)[:1800]
        if t=='warnings' and re.search(r'GL_INVALID_|WebGL: too many errors|context lost|Shader Error|X3595',s,re.I):
            t='errors'
        if len(result[t])<40:result[t].append(s)
    with measurement(result,folder,ram=2530,vram=1310),sync_playwright() as p:
        b=p.chromium.launch(headless=True,channel='chrome',args=['--no-proxy-server','--enable-webgl','--enable-unsafe-swiftshader','--disable-background-networking'])
        ctx=b.new_context(offline=True,viewport={'width':1440,'height':855},accept_downloads=True)
        page=ctx.new_page()
        page.on('console',lambda m:note('warnings' if m.type=='warning' else 'errors',m.text) if m.type in ('warning','error') else None)
        page.on('pageerror',lambda er:note('errors',er))
        page.on('request',lambda req:note('requests',req.url.split('?')[0]) if not req.url.startswith(('file:','blob:','data:')) else None)
        t=time.monotonic()
        page.goto(src.as_uri()+'#check')
        page.wait_for_function("document.body.dataset.ready==='1'",timeout=48000)
        state=lambda:page.evaluate("check.stats")
        key=page.keyboard
        def press(k,ms=188):
            key.press(k);page.wait_for_timeout(ms)
        def shot(label):
            page.wait_for_timeout(285)
            page.screenshot(path=str(folder/(label+'.png')))
            return state()
        result.update(load=round(time.monotonic()-t,3),startup=state())
        assert not result['errors'],result['errors'][:1]
        page.wait_for_timeout(526)
        shot('01初始')
        page.mouse.move(684,465);page.mouse.down();page.mouse.move(796,429,steps=6);page.mouse.up()
        assert abs(state()['yaw']-result['startup']['yaw'])>.06,'拖动没有改变朝向'
        page.click('#fly');key.down('e');page.wait_for_timeout(693);key.up('e')
        assert state()['mode']=='fly' and state()['pos'][2]>-1.51,'飞行升高失败'
        page.click('#orbit');page.mouse.move(700,431);page.wait_for_timeout(236);before=state()['pos'];page.mouse.wheel(0,-180);page.wait_for_timeout(233)
        assert state()['mode']=='orbit' and math.dist(state()['pos'],before)>1,'环绕缩放失败'
        shot('02环绕')
        page.click('#drawer');shot('03地点')
        page.click('button[data-id="4"]');page.wait_for_timeout(300)
        assert state()['mode']=='walk'
        for j,z in enumerate([-5.56,0,4.91,9.9,14.88]):
            press(str(j+1),135)
            assert abs(state()['pos'][2]-1.643-z)<.1
        shot('04高层')
        names=page.evaluate("check.views.map(v=>v[0])")
        sites=page.locator('#links button').all_text_contents()
        assert sorted(sites)==sorted(names) and len(set(names))==len(names)
        result['destinations']=len(names)
        page.evaluate("location.hash='view=55&night=1'")
        page.wait_for_function("check.stats.title==='饭牛草堂'&&check.stats.night")
        shot('05书画室')
        # A shadow-comparison texture is first allocated at the studio desk.
        # Approach, turn, switch light modes and leave it again in the same page.
        page.keyboard.press('n')
        page.wait_for_function("!check.stats.night")
        result['gallery']=[]
        for i in [57,60,63,61,64,65,56,58,66,62,59,55]:
            page.evaluate('x=>check.go(x)',i)
            page.wait_for_function("check.stats.sample>=8",timeout=20000)
            s=state()
            assert s['title']==names[i] and s['pos'][2]>14.9 and s['mode']=='walk'
            result['gallery'].append([i,s['title'],s['draws'],s['triangles']])
            if i in (57,60,61,66,58):shot('05'+names[i])
            assert not result['errors'],result['errors'][:1]
        page.evaluate('check.go(57)')
        page.click('#quality');page.wait_for_timeout(400)
        assert page.locator('#quality').inner_text()=='流畅'
        shot('05流畅展台')
        page.click('#quality')
        page.wait_for_function("check.stats.sample>=8",timeout=20000)
        assert not result['errors'],result['errors'][:1]
        page.evaluate("location.hash='view=二楼会议室'")
        page.wait_for_function("check.stats.title==='二楼会议室'&&!check.stats.night")
        page.evaluate("location.hash='view=9999'")
        page.wait_for_function("check.stats.title==='南广场'")
        press('5',156)
        press('n',365);assert state()['night'] and page.locator('#evening').get_attribute('aria-pressed')=='true'
        shot('04高层夜景');page.click('#evening');page.wait_for_timeout(276);assert not state()['night']
        press('h')
        assert page.locator('body').evaluate("el=>el.classList.contains('clean')")
        with page.expect_download(timeout=7500) as dl:press('p')
        dl.value.save_as(folder/'05拍照.png')
        assert (folder/'05拍照.png').stat().st_size>34000
        press('h');page.click('#quality');page.wait_for_timeout(333)
        page.click('#quality');page.wait_for_timeout(363)
        page.click('#help');shot('06帮助');page.keyboard.press('Escape')
        page.keyboard.press('r')
        if full:
            # A real held key along the central axis. This gives a continuous collision/navigation test.
            page.evaluate("check.pose([0,-69.88,-3.917],[0,4,-3.917])")
            page.evaluate("""()=>{let prev;window.framesMS=[];window.tracing=true
                 const tick=t=>{if(!tracing)return;if(prev)framesMS.push(t-prev);prev=t;requestAnimationFrame(tick)}
                 requestAnimationFrame(tick)}""")
            started=state()['submissions']
            key.down('Shift');key.down('w')
            last=-80;t=time.monotonic();stamp=t
            def strafe(action,axis,target,sign,limit=5300):
                key.down(action)
                try:
                    page.wait_for_function("a=>a[2]*(check.stats.pos[a[0]]-a[1])>=0",arg=[axis,target,sign],timeout=limit)
                finally:key.up(action)
                result['path'].append([round(v,3) for v in state()['pos']]+[state()['frameTime']])
            passed=False
            while time.monotonic()-t<43:
                a=state();x,y,z=a['pos']
                if y>=last+4.6:
                    result['path'].append([round(v,3) for v in (x,y,z,a['frameTime'])])
                    last=y;stamp=time.monotonic()
                if not passed and y>=60.52:
                    key.up('w')
                    strafe('d',0,7.758,1);strafe('w',1,69.139,1);strafe('a',0,.099,-1)
                    assert abs(state()['pos'][0])<1.047,'书墙背面偏离北梯中心'
                    passed=True;key.down('w');stamp=time.monotonic()
                if y>99.976:break
                if time.monotonic()-stamp>4.5:break
                page.wait_for_timeout(144)
            key.up('w');key.up('Shift');page.wait_for_timeout(236)
            samples=sorted(page.evaluate('()=>{tracing=false;return framesMS.slice(3,-3)}'))
            assert len(samples)>30
            result['motion']={k:round(value,2) for k,value in [('raf_hz',1000*len(samples)/sum(samples)),('render_submissions',state()['submissions']-started),('frames',len(samples)),('median_ms',samples[len(samples)//2]),('p95_ms',samples[int(.95*len(samples))])]}
            result['end']=shot('07北门')
            print('walk',result['end']['pos'],len(result['path']),flush=True)
            assert passed and y>99.0 and min(abs(a[2]-1.643) for a in result['path'])<.1 and abs(z+3.917)<.12,'中轴未走通'
            page.evaluate("check.pose([0,101,-3.917],[0,145,-3.917])")
            key.down('Shift');key.down('w');page.wait_for_timeout(1365);key.up('w');key.up('Shift')
            assert 105.7<state()['pos'][1]<107.45,'景池碰撞缺失'
        page.set_viewport_size({'width':390,'height':844})
        page.wait_for_timeout(455);shot('08窄屏')
        result['final']=state()
        if full:
            ctx.close()
            ctx=b.new_context(viewport={'width':393,'height':851},offline=True,has_touch=True,is_mobile=True,device_scale_factor=1.0)
            page=ctx.new_page()
            page.on('pageerror',lambda ex:note('errors',ex))
            page.on('console',lambda m:note('errors',m.text) if m.type=='error' else None)
            page.on('request',lambda req:note('requests',req.url.split('?')[0]) if not req.url.startswith(('file:','blob:','data:')) else None)
            page.goto(src.as_uri()+'#check')
            page.wait_for_function("document.body.dataset.ready==='1'",timeout=38000)
            page.wait_for_timeout(620)
            page.tap('#drawer');page.tap('button[data-id="29"]')
            page.wait_for_timeout(359)
            initial=state()['pos']
            pad=page.locator('#touch').bounding_box()
            assert pad and pad['width']>0,'触屏摇杆没有出现'
            dev=ctx.new_cdp_session(page)
            def touch(kind,dx=0.,dy=0.):
                point={'x':pad['x']+pad['width']*.5+dx,'y':pad['y']+pad['height']*.5+dy}
                dev.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[point] if kind!='touchEnd' else []})
            touch('touchStart');touch('touchMove',0,-41);page.wait_for_timeout(873);touch('touchEnd')
            result['touch']={'from':initial,'to':state()['pos']}
            assert initial[0]-state()['pos'][0]>.725,'触屏未能沿西廊前行'
            shot('09触控西廊')
        assert not result['requests'] and not result['errors'],result['errors'][:1]
        b.close()
    print(result['resources'],result.get('motion'),flush=True)
    previous=folder/('stats.json' if full else 'smoke.json')
    if previous.exists():
        prev=json.loads(previous.read_text(encoding='utf8'))
        result['changes']={k:round(result[k]-prev[k],3) for k in ('size_mib','load')}
        for group,keys in [('resources',('card_delta_mib','rss_peak_mib')),('motion',('raf_hz','p95_ms'))]:
            for k in keys:
                a=prev.get(group,{}).get(k);b1=result.get(group,{}).get(k)
                if a and b1:result['changes'][k]=round(b1-a,3)
        stamp=time.strftime('%Y%m%d-%H%M%S')
        (folder/(previous.stem+'-'+stamp+'.json')).write_bytes(previous.read_bytes())
    previous.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('offline pass',result['size_mib'],'MiB',result['load'],'s',len(result['warnings']),'warnings')
if __name__=='__main__':run(Path(sys.argv[1]).resolve(),Path(os.environ['STUDIO_STATE']),'--short' not in sys.argv)

