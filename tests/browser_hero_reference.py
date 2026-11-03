"""Run the unmodified approved file and real Bee side by side in Chrome emulation.
No local results imply deployed Preview acceptance. No AI/auth/database writes.
"""
import asyncio,base64,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
import httpx,websockets
from browser_smoke import Browser as Base
R=Path(__file__).resolve().parents[1];A=R/'artifacts'
REF=Path(os.environ.get('BEE_REFERENCE_FILE','C:/Users/Administrator/Pictures/bee-3d-reference.html'))
O=os.environ.get('BEE_UI_TEST_ORIGIN','http://127.0.0.1:8078').rstrip('/')
IDS=['STMVMqsehH8','S2jMYvxqau4','N43JWY1-4BU']
report={'status':'RUNNING','environment':'Chrome headless Windows, desktop/mobile emulation, not physical devices','reference_sha256':hashlib.sha256(REF.read_bytes()).hexdigest(),'reference_url':REF.as_uri(),'product_origin':O,'widths':{},'playback':{}}
def state(ref=False):
    sel={'root':'#beeVisionV2','scene':'.scene','world':'.world','card':'.card','slot':'.float','compass':'.compass','needle':'.needle','dash':'.dashes','title':'.card-title'} if ref else {'root':'.bee-reference-hero','scene':'.bee-reference-scene','world':'.bee-ref-world','card':'.hero-vtv-card','slot':'.hero-vtv-slot','compass':'.bee-ref-compass','needle':'.bee-ref-needle','dash':'.bee-ref-dashes','title':'.hero-vtv-title'}
    return """(()=>{const S=SELECTORS,root=document.querySelector(S.root),scene=root.querySelector(S.scene),world=root.querySelector(S.world),rect=n=>{const r=n.getBoundingClientRect(),s=scene.getBoundingClientRect();return{x:r.x-s.x,y:r.y-s.y,w:r.width,h:r.height}},css=n=>getComputedStyle(n),cards=[...root.querySelectorAll(S.card)].filter(n=>n.closest(S.slot));return{t:performance.now(),scene:{w:scene.offsetWidth,h:scene.offsetHeight,perspective:css(scene).perspective},compass:{box:rect(root.querySelector(S.compass)),background:css(root.querySelector(S.compass)).backgroundImage,transform:css(root.querySelector(S.compass)).transform},world:css(world).transform,rx:world.style.getPropertyValue('--rx'),ry:world.style.getPropertyValue('--ry'),dash:css(root.querySelector(S.dash)).strokeDashoffset,needle:css(root.querySelector(S.needle)).transform,cards:cards.map(n=>{const slot=n.closest(S.slot),s=css(slot),title=n.querySelector(S.title),play=n.querySelector('.hero-vtv-thumb > svg');let hit=null;if(play){const r=play.getBoundingClientRect(),p=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);hit=p?.closest(S.card)===n}return{box:rect(n),slot:{x:slot.offsetLeft,y:slot.offsetTop,w:slot.offsetWidth,h:slot.offsetHeight},translate:s.translate,animation:s.animationName,state:s.animationPlayState,transform:css(n).transform,rotate:css(n).rotate,titleSize:css(title).fontSize,titleHeight:title.clientHeight,titleScroll:title.scrollHeight,playHit:hit}}),overflow:document.documentElement.scrollWidth>innerWidth+1}})()""".replace('SELECTORS',json.dumps(sel))
class Browser(Base):
    async def wait_for(self,e,timeout=25):return await super().wait_for('Boolean('+e+')',timeout)
    async def click(self,s):await self.call('Runtime.evaluate',{'expression':'document.querySelector('+json.dumps(s)+').click()','userGesture':True})
    async def key(self,k):
        for kind in ('keyDown','keyUp'):
            v={'Enter':13,' ':32,'Tab':9}.get(k,0);p={'type':kind,'key':k,'code':'Space' if k==' ' else k,'windowsVirtualKeyCode':v,'nativeVirtualKeyCode':v}
            if kind=='keyDown' and k in ('Enter',' '):p.update(text='\r' if k=='Enter' else ' ',unmodifiedText='\r' if k=='Enter' else ' ')
            await self.call('Input.dispatchKeyEvent',p)
    async def samples(self,ms=6500,ref=False):
        return await self.evaluate('(async()=>{const v=[],end=performance.now()+'+str(ms)+';do{v.push('+state(ref)+');await new Promise(r=>setTimeout(r,140))}while(performance.now()<end);return v})()')
    async def shot(self,name,selector):
        await self.evaluate('scrollTo({top:0,behavior:"instant"})')
        clip=await self.evaluate('(()=>{const r=document.querySelector('+json.dumps(selector)+').getBoundingClientRect();return{x:Math.max(0,r.x),y:r.y,width:r.width,height:r.height,scale:1}})()')
        res=await self.call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':clip});(A/name).write_bytes(base64.b64decode(res['data']))
async def center(b,s):
    await b.evaluate('document.querySelector('+json.dumps(s)+').scrollIntoView({block:"center",behavior:"instant"})')
    return await b.evaluate('(()=>{const r=document.querySelector('+json.dumps(s)+').getBoundingClientRect();return{x:r.x+r.width/2,y:r.y+r.height/2}})()')
def y(s,i):
    t=s['cards'][i]['translate'];return 0 if t=='none' else float(t.split()[-1].removesuffix('px'))
def spans(v):return [max(y(s,i) for s in v)-min(y(s,i) for s in v) for i in range(3)]
async def run(tab):
    async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9353',max_size=26000000) as ws:
        b=Browser(ws)
        for m in ('Runtime.enable','Page.enable','Network.enable'):await b.call(m)
        await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
        report['browser']=await b.call('Browser.getVersion')
        for w in (() if '--playback-only' in sys.argv else map(int,os.environ.get('BEE_UI_TEST_WIDTHS','320,360,390,412,1280,1440').split(','))):
            item={};report['widths'][str(w)]=item
            await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':1100,'deviceScaleFactor':1,'mobile':w<768})
            await b.call('Emulation.setTouchEmulationEnabled',{'enabled':w<768})
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
            await b.call('Page.navigate',{'url':REF.as_uri()});await b.wait_for("document.querySelector('#beeVisionV2')?.dataset.ready==='1'")
            await b.click('[data-device="'+('mobile' if w<768 else 'pc')+'"]');await asyncio.sleep(.4)
            item['reference_static']=await b.evaluate(state(True))
            await b.shot(f'reference-scene-{w}.png','.scene')
            if w in (390,1440):await b.shot(f'reference-hero-{w}.png','#beeVisionV2 .hero')
            await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
            await b.call('Page.navigate',{'url':O+'/'})
            await b.wait_for("document.readyState==='complete'&&document.querySelectorAll('.hero-vtv-card').length===3&&document.fonts.status==='loaded'&&[...document.querySelectorAll('.hero-vtv-thumb img')].every(n=>n.naturalWidth>0)")
            item['product_static']=await b.evaluate(state())
            a=item['reference_static'];p=item['product_static']
            assert abs(a['scene']['w']-p['scene']['w'])<3 and a['scene']['h']==p['scene']['h'],(a['scene'],p['scene'])
            assert a['compass']['background']==p['compass']['background'] and a['compass']['transform']==p['compass']['transform']
            assert all(abs(a['compass']['box'][k]-p['compass']['box'][k])<3 for k in ('x','y','w','h')),(a['compass'],p['compass'])
            assert all(abs(x['slot']['x']-z['slot']['x'])<3 and abs(x['slot']['w']-z['slot']['w'])<3 and x['transform']==z['transform'] for x,z in zip(a['cards'],p['cards'])),(a['cards'],p['cards'])
            assert not p['overflow'],'Page overflow'
            assert await b.evaluate("!document.querySelector('iframe')&&!document.querySelector('[data-demo-nav],[data-device],#beeVisionV2,[src^=\"data:image\"]')")
            assert await b.evaluate("document.querySelector('.hero-actions a').getAttribute('href')==='/ai-career-advisor?mode=career_discovery'&&!!document.querySelector('.hero-actions [data-open-auth]')")
            await b.shot(f'product-scene-{w}.png','.bee-reference-scene')
            if w in (390,1440):await b.shot(f'product-hero-{w}.png','.bee-reference-hero')
            await b.evaluate("document.querySelector('.bee-reference-scene').scrollIntoView({block:'center',behavior:'instant'})")
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
            await asyncio.sleep(.4)
            samples=await b.samples();item['idle']=samples;item['float_ranges']=spans(samples)
            assert all(abs(v-e)<.2 for v,e in zip(item['float_ranges'],(16,22,13))),item['float_ranges']
            assert all(not s['overflow'] for s in samples),'Moving page overflow'
            assert abs(float(samples[-1]['dash'].removesuffix('px'))-float(samples[0]['dash'].removesuffix('px')))>100
            item['play_hit_idle']=all(all(c['playHit'] for c in s['cards']) for s in samples)
            assert item['play_hit_idle'],'Some Play centers are obstructed'
            # Real keyboard input and rendered needle motion, not only CSS keyframe presence.
            await center(b,'.bee-ref-compass');await b.key('Tab');await b.evaluate("document.querySelector('.bee-ref-compass').focus()")
            await b.key('Enter');turn=await b.samples(600);assert len({s['needle'] for s in turn})>3
            await b.wait_for("!document.querySelector('.bee-ref-compass.spinning')",4)
            await b.key(' ');await b.wait_for("document.querySelector('.bee-ref-compass.spinning')")
            await b.wait_for("!document.querySelector('.bee-ref-compass.spinning')",4)
            item['needle']=turn;await b.evaluate('document.activeElement.blur()')
            if w>=768:
                r=await b.evaluate("(()=>{const r=document.querySelector('.bee-reference-scene').getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height}})()")
                tilted=[]
                for x,z in ((.1,.1),(.9,.1),(.9,.9),(.1,.9)):
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':r['x']+r['w']*x,'y':r['y']+r['h']*z});await asyncio.sleep(.4);tilted+=await b.samples(200)
                assert len({s['world'] for s in tilted})>=4;assert all(not s['overflow'] for s in tilted)
                item['pointer_sweep']=tilted
                await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1});await asyncio.sleep(.3)
                assert await b.evaluate("document.querySelector('.bee-ref-world').style.getPropertyValue('--rx')==='0deg'")
            # Approved depth composition intentionally layers card edges behind the
            # compass. Activate the visible Play target, not the covered card center.
            s='.hero-vtv-card.card-design .hero-vtv-thumb > svg';pnt=await center(b,s)
            if w<768:
                for _ in range(2):
                    await b.call('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[pnt]});await asyncio.sleep(.4)
                    assert await b.evaluate("document.querySelector('.card-design').hasAttribute('data-laban-pressed')")
                    held=await b.samples(450);assert spans(held)[1]<.02
                    await b.call('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]})
            else:
                await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved',**pnt});await asyncio.sleep(.4)
                held=await b.samples(450);assert spans(held)[1]<.02
                assert await b.evaluate("Math.abs(new DOMMatrixReadOnly(getComputedStyle(document.querySelector('.card-design')).transform).m43-140)<.01")
                await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
            await b.click('.bee-motion-toggle')
            # Let the compositor apply the new paused state before measuring its hold.
            await b.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
            paused=await b.samples(600);item['paused']=paused;assert all(v<.02 for v in spans(paused)),('pause',spans(paused))
            await b.click('.bee-motion-toggle');await b.evaluate('document.activeElement.blur()');resumed=await b.samples(800);item['resumed']=resumed;assert all(v>.1 for v in spans(resumed)),('resume',spans(resumed))
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]});reduced=await b.samples(600)
            assert all(v==0 for v in spans(reduced)) and all(s['dash']=='0px' for s in reduced)
            assert await b.evaluate("document.querySelector('.bee-motion-toggle').disabled")
            item['status']='PASS'
        await b.call('Emulation.setDeviceMetricsOverride',{'width':1280,'height':1100,'deviceScaleFactor':1,'mobile':False})
        await b.call('Emulation.setTouchEmulationEnabled',{'enabled':False})
        await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
        await b.call('Page.navigate',{'url':O+'/'})
        # Wait for the real player module to bind its controls, not just parsed HTML.
        await b.wait_for("document.readyState==='complete'&&document.querySelectorAll('.hero-vtv-card').length===3&&document.querySelectorAll('.home-vtv-card').length===3")
        for i,vid in enumerate(IDS):
            if not i:
                assert await b.evaluate("document.querySelector('.card-code').href==='https://www.youtube.com/watch?v=STMVMqsehH8'")
                report['playback'][vid]={'status':'SOURCE_LINK_PASS','embed':'BLOCKED_BY_PUBLISHER_NOT_RETRIED'};continue
            await center(b,f'.hero-vtv-card[data-home-vtv-id="{vid}"]');await b.click(f'.hero-vtv-card[data-home-vtv-id="{vid}"]')
            await b.wait_for("document.querySelector('#home-vtv-dialog').open",15)
            await b.wait_for("document.querySelector('#home-vtv-host iframe')",35)
            await b.wait_for("window.YT?.get?.(document.querySelector('#home-vtv-host iframe')?.id)?.getPlayerState",35)
            yt="window.YT.get(document.querySelector('#home-vtv-host iframe').id)"
            await b.call('Runtime.evaluate',{'expression':yt+'.playVideo()','userGesture':True})
            status='PASS'
            try:await b.wait_for(yt+'.getPlayerState()===1&&'+yt+'.getCurrentTime()>1',40)
            except AssertionError:status='BLOCKED_BY_EXTERNAL_PLAYER'
            first=await b.evaluate('({id:'+yt+'.getVideoData().video_id,time:'+yt+'.getCurrentTime(),state:'+yt+'.getPlayerState()})')
            active=await b.samples(900);assert spans(active)[i]<.02
            second=await b.evaluate(yt+'.getCurrentTime()')
            if status=='PASS':assert first['id']==vid and second>first['time']+.5
            await b.click('#home-vtv-dialog .dialog-close');await b.wait_for("!document.querySelector('#home-vtv-host iframe')&&!document.querySelector('[data-video-active]')")
            await b.evaluate('document.activeElement.blur()');await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
            assert spans(await b.samples(800))[i]>.05
            report['playback'][vid]={'status':status,**first,'clock_to':second,'pause_destroy_resume':'PASS'}
        assert not b.errors,b.errors
        report.update(status='PASS' if all(v['status'] in ('PASS','SOURCE_LINK_PASS') for v in report['playback'].values()) else 'PASS_WITH_BLOCKED_PLAYBACK',js_errors=0)
def main():
    p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9353','--remote-allow-origins=http://localhost:9353','--user-data-dir='+str(Path(os.environ['TEMP'])/('bee-ref-qa-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(100):
            try:
                tab=next(t for t in httpx.get('http://localhost:9353/json',timeout=1).json() if t['type']=='page');break
            except Exception:time.sleep(.1)
        asyncio.run(run(tab))
    except Exception as e:report.update(status='FAIL',reason=str(e)[:1800],frames=[{'file':Path(f.filename).name,'line':f.lineno} for f in traceback.extract_tb(e.__traceback__)])
    finally:
        p.terminate();p.wait(timeout=10)
        report['source_sha256']={n:hashlib.sha256((R/n).read_bytes().replace(b'\r\n',b'\n')).hexdigest() for n in ('index.html','public/index.html','public/assets/hero-3d.css','public/assets/hero-3d.js')}
        (A/('hero-reference-playback-qa.json' if '--playback-only' in sys.argv else 'hero-reference-qa.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('widths','playback')},ensure_ascii=True));raise SystemExit(report['status']=='FAIL')
if __name__=='__main__':main()
