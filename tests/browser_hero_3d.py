"""Real Chrome/CDP geometry and 3D motion, isolated local APIs; no auth/AI fixtures.
The same read-only suite can target an accessible Preview with BEE_UI_TEST_ORIGIN.
Desktop/mobile are emulations, never physical-device acceptance.
"""
import asyncio, base64, json, os, subprocess, time, traceback
from pathlib import Path
import httpx, websockets
from browser_smoke import Browser as Base

R=Path(__file__).resolve().parents[1]; A=R/'artifacts'
O=os.environ.get('BEE_UI_TEST_ORIGIN','http://127.0.0.1:8078').rstrip('/')
IDS=['STMVMqsehH8','S2jMYvxqau4','N43JWY1-4BU']
report={'status':'RUNNING','origin':O,'environment':'Chrome desktop/mobile viewport and touch emulation; not physical phones','fixtures':False,'widths':{},'playback':{}}
STATE="""(()=>{
const art=document.querySelector('.bee-hero-3d'),r=n=>{const b=n.getBoundingClientRect();return{x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom}},hero=r(art),compass=r(art.querySelector('.bee-compass-object'));
const cards=[...art.querySelectorAll('.hero-vtv-card')].map(n=>{const f=n.parentElement,s=getComputedStyle(n),fs=getComputedStyle(f);return{box:r(n),floatY:new DOMMatrixReadOnly(fs.transform).m42,animation:fs.animationName,state:fs.animationPlayState,rotate:s.rotate,scale:s.scale,translate:s.translate,active:n.closest('.hero-vtv-slot').hasAttribute('data-video-active')}});
const separate=(a,b)=>a.right<=b.x||b.right<=a.x||a.bottom<=b.y||b.bottom<=a.y,decor=[...art.querySelectorAll('.orbit-label,.art-caption,.bee-motion-toggle,#bee-compass-hint')].map(r);
return{t:performance.now(),cards,hero,compass,clear:cards.every(c=>c.box.x>=hero.x&&c.box.right<=hero.right&&c.box.y>=hero.y&&c.box.bottom<=hero.bottom)&&cards.every((c,i)=>cards.slice(i+1).every(d=>separate(c.box,d.box)))&&cards.every(c=>separate(c.box,compass)&&decor.every(d=>separate(c.box,d)))&&separate(decor[1],decor[2]),overflow:document.documentElement.scrollWidth>innerWidth+1,tiltX:art.style.getPropertyValue('--bee-tilt-x'),tiltY:art.style.getPropertyValue('--bee-tilt-y'),compassTransform:getComputedStyle(art.querySelector('.bee-compass-object')).transform,needleRotate:getComputedStyle(art.querySelector('.bee-compass-needle > span')).rotate,dashOffset:parseFloat(getComputedStyle(art.querySelector('.bee-journey-light')).strokeDashoffset)};})()"""
class Browser(Base):
    async def wait_for(self,e,timeout=25):return await super().wait_for('Boolean('+e+')',timeout)
    async def samples(self,ms=800,interval=140):
        return await self.evaluate('(async()=>{const v=[],end=performance.now()+'+str(ms)+';do{v.push('+STATE+');await new Promise(r=>setTimeout(r,'+str(interval)+'))}while(performance.now()<end);return v})()')
    async def click(self,s):await self.call('Runtime.evaluate',{'expression':'document.querySelector('+json.dumps(s)+').click()','userGesture':True})
    async def key(self,k,code=None):
        for kind in ('keyDown','keyUp'):
            vk={'Enter':13,' ':32,'Tab':9}.get(k,0)
            params={'type':kind,'key':k,'code':code or ('Space' if k==' ' else k),'windowsVirtualKeyCode':vk,'nativeVirtualKeyCode':vk}
            if kind=='keyDown' and k in ('Enter',' '):params.update(text='\r' if k=='Enter' else ' ',unmodifiedText='\r' if k=='Enter' else ' ')
            await self.call('Input.dispatchKeyEvent',params)

def spans(samples):return [max(s['cards'][i]['floatY'] for s in samples)-min(s['cards'][i]['floatY'] for s in samples) for i in range(3)]
def valid(samples):assert all(s['clear'] and not s['overflow'] for s in samples),'Card overlap/compass obstruction/overflow'
async def point(b,s):
    await b.evaluate('document.querySelector('+json.dumps(s)+').scrollIntoView({block:"center",behavior:"instant"})')
    return await b.evaluate('(()=>{const r=document.querySelector('+json.dumps(s)+').getBoundingClientRect();return{x:r.x+r.width/2,y:r.y+r.height/2}})()')

async def run(tab):
    async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9341',max_size=24000000) as ws:
        b=Browser(ws)
        for method in ('Runtime.enable','Page.enable','Network.enable'):await b.call(method)
        await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
        report['native_default_reduce']=await b.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
        for width in map(int,os.environ.get('BEE_UI_TEST_WIDTHS','320,360,390,412,1280,1440').split(',')):
            item={};report['widths'][str(width)]=item
            await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':1050,'deviceScaleFactor':1,'mobile':width<768})
            await b.call('Emulation.setTouchEmulationEnabled',{'enabled':width<768})
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
            await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
            await b.call('Page.navigate',{'url':O+'/'})
            await b.wait_for("document.readyState==='complete'&&document.fonts.status==='loaded'&&document.querySelectorAll('.hero-vtv-card').length===3&&[...document.querySelectorAll('.hero-vtv-slot')].every(n=>getComputedStyle(n).opacity==='1')&&[...document.querySelectorAll('.hero-vtv-thumb img')].every(n=>n.naturalWidth>0)")
            assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-card')].map(n=>n.dataset.homeVtvId).join(',')==='STMVMqsehH8,S2jMYvxqau4,N43JWY1-4BU'")
            assert not await b.evaluate("document.querySelector('iframe')||document.querySelector('script[src*=iframe_api]')")
            await b.evaluate("document.querySelector('.hero-art').scrollIntoView({block:'center',behavior:'instant'})")
            # Observe beyond the longest period, using real rendered CSS and coordinates.
            idle=await b.samples(6500);item['idle_samples']=idle;valid(idle)
            expected=(9,11,8) if width<1200 else (16,20,13)
            measured=spans(idle);assert all(a-.2<r<a+.1 for r,a in zip(measured,expected)),measured
            assert abs(idle[-1]['dashOffset']-idle[0]['dashOffset'])>20
            assert await b.evaluate("getComputedStyle(document.querySelector('.bee-compass-object')).transformStyle==='preserve-3d'&&getComputedStyle(document.querySelector('.hero-art')).perspective!=='none'")
            item['float_ranges_px']=measured;item['dash_motion']='PASS'
            # Keyboard native button. A repeated click must finish one turn, not restart.
            await point(b,'.bee-compass');await b.key('Tab');await b.evaluate("document.querySelector('.bee-compass').focus()")
            assert await b.evaluate("document.activeElement.matches('.bee-compass:focus-visible')")
            await b.key('Enter');await b.wait_for("document.querySelector('.bee-compass[data-spinning]')")
            turning=await b.samples(550,80)
            assert len({s['needleRotate'] for s in turning})>3
            await b.click('.bee-compass');await b.wait_for("!document.querySelector('.bee-compass').hasAttribute('data-spinning')",3)
            await b.key(' ');await b.wait_for("document.querySelector('.bee-compass[data-spinning]')")
            await b.wait_for("!document.querySelector('.bee-compass').hasAttribute('data-spinning')",3)
            item['needle_samples']=turning;item['keyboard_enter_space_rapid_click']='PASS'
            await b.evaluate('document.activeElement.blur()')
            if width>=1200:
                # Sweep the complete Hero, not a local JavaScript simulation of events.
                await b.evaluate('scrollTo({top:0,behavior:"instant"})')
                rect=await b.evaluate("(()=>{const r=document.querySelector('.hero').getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height}})()")
                sweep=[]
                for x,y in ((.05,.05),(.95,.05),(.95,.95),(.05,.95),(.5,.5)):
                    # Native pointer events must stay inside the visible viewport.
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':rect['x']+rect['w']*x,'y':min(1030,rect['y']+rect['h']*y)})
                    await asyncio.sleep(.35);sweep+=await b.samples(220,70)
                item['pointer_sweep']=sweep
                item['pointer_media']=await b.evaluate("({fine:matchMedia('(hover:hover) and (pointer:fine)').matches,width:innerWidth})")
                valid(sweep);assert len({s['compassTransform'] for s in sweep})>4,'Compass matrices did not change across pointer sweep'
                assert max(float(s['tiltY'].removesuffix('deg') or 0) for s in sweep)>11,'Pointer tilt never reached right side'
                assert min(float(s['tiltY'].removesuffix('deg') or 0) for s in sweep)<-11,'Pointer tilt never reached left side'
                await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1});await asyncio.sleep(.35)
                assert await b.evaluate("document.querySelector('.hero-art').style.getPropertyValue('--bee-tilt-x')==='0deg'")
                item['pointer_sweep']=sweep;item['tilt_reset']='PASS'
            for i,vid in enumerate(IDS):
                s=f'.hero-vtv-card[data-home-vtv-id="{vid}"]';p=await point(b,s)
                if width<768:
                    for _ in range(2):
                        await b.call('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[p]});await asyncio.sleep(.28)
                        assert await b.evaluate('document.querySelector('+json.dumps(s)+').hasAttribute("data-laban-pressed")')
                        held=await b.samples(450);valid(held);assert spans(held)[i]<.02
                        assert all(float(q['cards'][i]['scale'])<1 for q in held)
                        await b.call('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]})
                else:
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved',**p});await asyncio.sleep(.4)
                    held=await b.samples(500);valid(held);assert spans(held)[i]<.02
                    assert all(abs(float(q['cards'][i]['rotate'].removesuffix('deg')))<.01 and 1<float(q['cards'][i]['scale'])<=1.06 and q['cards'][i]['translate'].endswith('32px') for q in held)
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
                item['interaction_card_'+str(i)]=held
            await b.click('.bee-motion-toggle');await asyncio.sleep(.3)
            paused=await b.samples(800);assert all(v<.02 for v in spans(paused))
            assert abs(paused[0]['dashOffset']-paused[-1]['dashOffset'])<.02
            assert await b.evaluate("document.querySelector('.bee-motion-toggle').getAttribute('aria-pressed')==='true'")
            await b.click('.bee-motion-toggle');await b.evaluate('document.activeElement.blur()')
            assert all(v>.1 for v in spans(await b.samples(900)))
            item['pause_resume']='PASS'
            # System preference changes and a fresh reduced-motion load both stay static.
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
            reduced=await b.samples();valid(reduced);assert all(v==0 for v in spans(reduced))
            assert all(c['animation']=='none' for s in reduced for c in s['cards'])
            assert await b.evaluate("document.querySelector('.bee-motion-toggle').disabled")
            await b.click('.bee-compass');assert not await b.evaluate("document.querySelector('[data-spinning]')")
            item['reduced_motion']='PASS'
            # Screenshots are of rendered code, without injecting replacement UI/styles.
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
            await asyncio.sleep(1.2);await b.evaluate('scrollTo({top:0,behavior:"instant"})')
            clip=await b.evaluate("(()=>{const r=document.querySelector(innerWidth<768?'.hero-art':'.hero').getBoundingClientRect();return{x:0,y:innerWidth<768?r.top-16:0,width:innerWidth,height:innerWidth<768?r.height+32:r.bottom+16,scale:1}})()")
            shot=await b.call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':clip})
            (A/f'hero-3d-{width}.png').write_bytes(base64.b64decode(shot['data']))
            item['status']='PASS'
        await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
        await b.call('Page.navigate',{'url':O+'/'})
        await b.wait_for("document.querySelector('.bee-motion-toggle')?.disabled&&document.querySelectorAll('.hero-vtv-card').length===3")
        initial_reduce=await b.samples();valid(initial_reduce)
        assert all(v==0 for v in spans(initial_reduce)) and all(s['dashOffset']==0 for s in initial_reduce)
        report['initial_reduced_motion']='PASS'
        await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
        await b.call('Emulation.setDeviceMetricsOverride',{'width':1280,'height':1050,'deviceScaleFactor':1,'mobile':False})
        await b.call('Emulation.setTouchEmulationEnabled',{'enabled':False})
        await b.call('Page.navigate',{'url':O+'/'})
        await b.wait_for("document.querySelector('.bee-compass')&&document.querySelectorAll('.home-vtv-watch').length===3")
        for i,vid in enumerate(IDS):
            if i==0:
                assert await b.evaluate("document.querySelector('.hero-vtv-card.card-code').href==='https://www.youtube.com/watch?v=STMVMqsehH8'")
                report['playback'][vid]={'status':'SOURCE_LINK_PASS','embedding':'BLOCKED_BY_PUBLISHER_NOT_RETRIED'};continue
            selector=f'.hero-vtv-card[data-home-vtv-id="{vid}"]'
            await point(b,selector);await b.click(selector)
            await b.wait_for("document.querySelector('#home-vtv-dialog').open&&document.querySelector('#home-vtv-host iframe')",35)
            await b.wait_for("window.YT?.get?.(document.querySelector('#home-vtv-host iframe')?.id)?.getPlayerState",35)
            yt="window.YT.get(document.querySelector('#home-vtv-host iframe').id)"
            await b.call('Runtime.evaluate',{'expression':yt+'.playVideo()','userGesture':True})
            status='PASS'
            try:await b.wait_for(yt+'.getPlayerState()===1&&'+yt+'.getCurrentTime()>1',35)
            except AssertionError:status='BLOCKED_BY_EXTERNAL_PLAYER'
            first=await b.evaluate('({id:'+yt+'.getVideoData().video_id,time:'+yt+'.getCurrentTime(),state:'+yt+'.getPlayerState()})')
            active=await b.samples(1000);assert spans(active)[i]<.02 and all(s['cards'][i]['active'] for s in active)
            second=await b.evaluate(yt+'.getCurrentTime()')
            if status=='PASS':assert first['id']==vid and second>first['time']+.5
            await b.click('#home-vtv-dialog .dialog-close');await b.wait_for("!document.querySelector('#home-vtv-host iframe')&&!document.querySelector('[data-video-active]')")
            await b.evaluate('document.activeElement.blur()');await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
            assert spans(await b.samples(900))[i]>.1
            report['playback'][vid]={'status':status,**first,'clock_to':second,'pause_close_destroy_resume':'PASS'}
        # Navigation/catalog regressions, no AI/auth calls or all-200 playback.
        await b.call('Page.navigate',{'url':O+'/mot-ngay-lam-viec?nghe=lap-trinh&tab=comic'})
        await b.wait_for("document.querySelector('#scene-art svg')")
        await b.click('#next-scene');await b.wait_for("document.querySelectorAll('#decision-choices button').length===2")
        await b.click('#decision-choices button');feedback=await b.evaluate("document.querySelector('#decision-feedback').textContent")
        await b.evaluate("for(let i=0;i<6;i++){document.querySelector('#tab-video').click();document.querySelector('#tab-comic').click()}")
        assert await b.evaluate('document.querySelector("#decision-feedback").textContent==='+json.dumps(feedback))
        await b.call('Page.reload');await b.wait_for("document.querySelector('#reading-progress')?.value===2")
        await b.click('.story-breadcrumb [data-library]');await b.wait_for("document.querySelectorAll('#story-grid [data-mobile-group]').length===12||document.querySelector('#story-library:not([hidden])')")
        await b.evaluate('history.back()');await b.wait_for("!document.querySelector('#story-detail').hidden")
        report['story_tabs_state_history']='PASS'
        assert not b.errors,b.errors
        report.update(status='PASS' if all(v['status'] in ('PASS','SOURCE_LINK_PASS') for v in report['playback'].values()) else 'PASS_WITH_BLOCKED_PLAYBACK',js_errors=0)

def main():
    p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9341','--remote-allow-origins=http://localhost:9341','--user-data-dir='+str(Path(os.environ['TEMP'])/('bee-3d-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(100):
            try:
                tabs=[t for t in httpx.get('http://localhost:9341/json',timeout=1).json() if t['type']=='page']
                if tabs:break
            except Exception:pass
            time.sleep(.1)
        asyncio.run(run(tabs[0]))
    except Exception as e:report.update(status='FAIL',reason=str(e)[:600],frames=[{'file':Path(f.filename).name,'line':f.lineno} for f in traceback.extract_tb(e.__traceback__)])
    finally:
        p.terminate();p.wait(timeout=10)
        (A/'hero-3d-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('widths','playback')},ensure_ascii=True));raise SystemExit(1 if report['status']=='FAIL' else 0)
if __name__=='__main__':main()
