"""Exercise the published proof page with real, offline Chrome input."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from viewer.plates import OUT
def run(path,captures=None,enter=False):
    errors=[];checks=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True,args=['--disable-background-networking','--no-proxy-server'])
        for mobile in [False,True]:
            ctx=browser.new_context(offline=True,viewport=dict(width=390,height=800) if mobile else dict(width=1400,height=932),has_touch=mobile,is_mobile=mobile)
            page=ctx.new_page()
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
            page.on('request',lambda req:errors.append('尝试联网') if req.url.startswith(('http:','https:')) else None)
            page.goto(path.as_uri())
            page.wait_for_function('after.naturalWidth>0 && before.naturalWidth>0 && split')
            slider=page.locator('#slider')
            rect=slider.bounding_box();box=page.locator('#box').bounding_box()
            assert rect and box
            x=rect['x']+20;y=rect['y']+rect['height']*.43
            page.mouse.move(x,y)
            page.mouse.down()
            page.mouse.move(x-box['width']*.21,y,steps=8)
            page.mouse.up()
            assert abs(float(slider.get_attribute('aria-valuenow'))-29)<2
            if captures:page.screenshot(path=str(captures/('compare-mobile.png' if mobile else 'compare.png')))
            if mobile:page.locator('#compare').tap()
            else:page.keyboard.press('Space')
            assert not slider.is_visible()
            page.keyboard.press('z')
            assert page.locator('#box').bounding_box()['width']>box['width']*2
            page.mouse.move(x,y)
            page.mouse.down();page.mouse.move(x+47,y+18,steps=4);page.mouse.up()
            assert page.evaluate('dx>0')
            page.keyboard.press('Escape')
            assert page.evaluate('scale===1')
            count=page.evaluate('plates.length')
            for i in range(count):
                page.wait_for_function('i=>idx===i&&after.complete&&after.naturalWidth===plates[i].width',arg=i)
                href=page.locator('#visit').get_attribute('href')
                assert page.evaluate('(s)=>s.includes("#view="+plates[idx].id)',href)
                assert page.evaluate('[document.querySelector("nav"),document.querySelector("footer nav")].every(e=>e.getBoundingClientRect().right<=innerWidth+1)')
                if mobile:page.locator('#next').tap()
                else:page.keyboard.press('ArrowRight')
            assert page.evaluate('idx===0')
            if enter and not mobile:
                page.locator('#visit').click()
                page.wait_for_function("document.body.dataset.ready==='1'",timeout=50000)
                assert '#view=57' in page.url
                if captures:page.wait_for_timeout(2000);page.screenshot(path=str(captures/'entered.png'))
            ctx.close()
            checks.append(dict(mobile=mobile,photos=count,entered=enter and not mobile))
        browser.close()
    if errors:raise RuntimeError(errors[:5])
    return checks
if __name__=='__main__':
    cache=os.getenv('STUDIO_STATE')
    print(json.dumps(run(OUT/'室内对照.html',Path(cache) if cache else None,'--enter' in sys.argv)))
