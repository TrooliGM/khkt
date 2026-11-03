"""Read live Chrome animation/geometry over time; no product fixtures or service writes."""
import asyncio,base64,json,os,subprocess,sys,time,traceback
from pathlib import Path
import httpx,websockets
from browser_smoke import Browser as BaseBrowser

R=Path(__file__).resolve().parents[1];A=R/'artifacts';A.mkdir(exist_ok=True)
O=os.environ.get('BEE_UI_TEST_ORIGIN','http://127.0.0.1:8078').rstrip('/')
IDS=['STMVMqsehH8','S2jMYvxqau4','N43JWY1-4BU']
report={'status':'RUNNING','origin':O,'environment':'Chrome desktop/mobile emulation; not physical phones','fixtures':False,'widths':{},'playback':{}}
ENTRY="""window.__heroEntry={samples:[],starts:[]};
addEventListener('animationstart',e=>{if(e.animationName==='bee-hero-enter')window.__heroEntry.starts.push({t:performance.now(),slot:e.target.className})});
let first;function observe(t){const slots=[...document.querySelectorAll('.hero-vtv-slot')];if(slots.length===3&&getComputedStyle(slots[0]).animationName==='bee-hero-enter'){first??=t;if(!window.__heroEntry.samples.length||t-window.__heroEntry.samples.at(-1).t>70)window.__heroEntry.samples.push({t,opacity:slots.map(n=>+getComputedStyle(n).opacity),y:slots.map(n=>new DOMMatrixReadOnly(getComputedStyle(n).transform).m42),frame:window.__heroMotionRead()});if(t-first>1500)return;}requestAnimationFrame(observe)}requestAnimationFrame(observe);"""
STATE="""(()=>{
const hero=document.querySelector('.hero-art'),h=hero.getBoundingClientRect(),box=n=>{const r=n.getBoundingClientRect();return{x:r.x-h.x,y:r.y-h.y,w:r.width,h:r.height}};
const rectPoly=r=>[{x:r.x,y:r.y},{x:r.x+r.w,y:r.y},{x:r.x+r.w,y:r.y+r.h},{x:r.x,y:r.y+r.h}];
function quad(n){let m=new DOMMatrix();for(let p=n;p&&p!==hero;p=p.parentElement){const s=getComputedStyle(p),t=new DOMMatrix(s.transform),sc=s.scale==='none'?[1,1]:s.scale.split(' ').map(Number),local=new DOMMatrix().rotate(parseFloat(s.rotate)||0).scale(sc[0],sc[1]??sc[0]).multiply(t);m=local.multiply(m)}const s=getComputedStyle(n),r=box(n),cx=r.x+r.w/2,cy=r.y+r.h/2,w=parseFloat(s.width)/2,hh=parseFloat(s.height)/2;return[[-w,-hh],[w,-hh],[w,hh],[-w,hh]].map(([x,y])=>({x:cx+m.a*x+m.c*y,y:cy+m.b*x+m.d*y}))}
function separate(a,b){for(const poly of [a,b])for(let i=0;i<poly.length;i++){const p=poly[i],q=poly[(i+1)%poly.length],axis={x:-(q.y-p.y),y:q.x-p.x},ap=a.map(v=>v.x*axis.x+v.y*axis.y),bp=b.map(v=>v.x*axis.x+v.y*axis.y);if(Math.max(...ap)<=Math.min(...bp)||Math.max(...bp)<=Math.min(...ap))return true}return false}
const cards=[...hero.querySelectorAll('.hero-vtv-card')],polys=cards.map(quad);
const decor=[...hero.querySelectorAll('.journey-map g[transform]>rect,.journey-map g[transform="translate(106 377)"] circle,.orbit-label,.art-caption')].map(n=>rectPoly(box(n)));
return {t:performance.now(),cards:cards.map((n,i)=>{const s=getComputedStyle(n),f=n.closest('.hero-vtv-slot')?.querySelector('.hero-vtv-float'),fs=f&&getComputedStyle(f);return{box:box(n),quad:polys[i],rotate:s.rotate,scale:s.scale,translate:s.translate,opacity:s.opacity,filter:fs?.filter,floatY:fs?new DOMMatrixReadOnly(fs.transform).m42:null,floatAnimation:fs?.animationName,floatPlayState:fs?.animationPlayState,floatDuration:fs?.animationDuration,floatDelay:fs?.animationDelay,animationStates:f?.getAnimations().map(a=>a.playState),active:n.closest('.hero-vtv-slot')?.hasAttribute('data-video-active')}}),clear:polys.every(poly=>poly.every(p=>p.x>=0&&p.y>=0&&p.x<=h.width&&p.y<=h.height))&&polys.every((a,i)=>polys.slice(i+1).every(b=>separate(a,b)))&&polys.every(a=>decor.every(d=>separate(a,d))),overflow:document.documentElement.scrollWidth>innerWidth+1};})()"""

class Browser(BaseBrowser):
    async def wait_for(self,expression,timeout=25):return await super().wait_for('Boolean('+expression+')',timeout)
    async def click(self,selector):await self.call('Runtime.evaluate',{'expression':'document.querySelector('+json.dumps(selector)+').click()','userGesture':True})
    async def samples(self,duration=650,interval=130):
        return await self.evaluate('(async()=>{const values=[],end=performance.now()+'+str(duration)+';do{values.push('+STATE+');await new Promise(r=>setTimeout(r,'+str(interval)+'))}while(performance.now()<end);return values})()')

def still(samples,index):return max(s['cards'][index]['floatY'] for s in samples)-min(s['cards'][index]['floatY'] for s in samples)<.02
def valid(samples):assert all(s['clear'] and not s['overflow'] for s in samples),'Overlap or overflow during motion'

async def run(tab):
    async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9311',max_size=20000000) as ws:
        b=Browser(ws)
        for name in ('Runtime.enable','Page.enable','Network.enable'):await b.call(name)
        await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
        if '--baseline' not in sys.argv:await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':'window.__heroMotionRead=()=>'+STATE+';'+ENTRY})
        widths=(390,1440) if '--baseline' in sys.argv else tuple(map(int,os.environ.get('BEE_UI_TEST_WIDTHS','320,360,390,412,1280,1440').split(',')))
        for width in widths:
            item={};report['widths'][str(width)]=item
            await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':1000,'deviceScaleFactor':1,'mobile':width<768})
            await b.call('Emulation.setTouchEmulationEnabled',{'enabled':width<768})
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
            await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
            await b.call('Page.navigate',{'url':O+'/'})
            await b.wait_for("document.querySelectorAll('.hero-vtv-card').length===3&&document.fonts.status==='loaded'")
            if '--baseline' in sys.argv:
                await b.wait_for("document.readyState==='complete'&&getComputedStyle(document.querySelector('.hero-vtv-card')).rotate==='-5deg'")
                samples=await b.samples(1100,220);item['samples']=samples
                assert all(c.get('floatAnimation') is None for s in samples for c in s['cards'])
                assert all(max(s['cards'][i]['box']['y'] for s in samples)-min(s['cards'][i]['box']['y'] for s in samples)<.02 for i in range(3))
                item['stationary_reproduced']=True;continue
            await b.wait_for("window.__heroEntry.samples.length>10&&window.__heroEntry.starts.length===3")
            entry=await b.evaluate('window.__heroEntry');starts=[n['t'] for n in entry['starts']]
            item['entrance']=entry
            # CSS animation events can be delivered together after a long browser task.
            # Actual stagger is asserted from simultaneous rendered opacity samples below.
            assert starts==sorted(starts),starts
            assert any(s['opacity'][0]>s['opacity'][1]+.04 and s['opacity'][1]>s['opacity'][2]+.04 for s in entry['samples'])
            assert any(.01<s['opacity'][0]<.99 and s['y'][0]>0 for s in entry['samples'])
            valid([s['frame'] for s in entry['samples']])
            item['entrance']=entry
            await b.wait_for("[...document.querySelectorAll('.hero-vtv-slot')].every(n=>getComputedStyle(n).opacity==='1')")
            await b.wait_for("[...document.querySelectorAll('.hero-vtv-thumb img')].every(n=>n.naturalWidth>0)")
            samples=await b.samples(6350,140);item['idle_samples']=samples;valid(samples)
            ranges=[]
            for i,amplitude in enumerate((8,9,7) if width<1200 else (10,12,9)):
                values=[s['cards'][i]['floatY'] for s in samples];span=max(values)-min(values);ranges.append(span)
                assert amplitude-.15<span<amplitude+.05,(width,i,span)
                angles=[float(s['cards'][i]['rotate'].removesuffix('deg')) for s in samples];base=(-5,4,-3)[i];rock=.6 if width<1200 else 1
                assert all(base-rock-.02<=v<=base+rock+.02 for v in angles)
                assert max(angles)-min(angles)>2*rock-.12,(width,i,min(angles),max(angles))
                assert len({s['cards'][i]['filter'] for s in samples})>10
                assert all(s['cards'][i]['floatAnimation']=='bee-hero-float' and s['cards'][i]['floatPlayState']=='running' for s in samples)
                assert all(4<=float(s['cards'][i]['floatDuration'].removesuffix('s'))<=6 for s in samples)
                centers=[s['cards'][i]['box']['y']+s['cards'][i]['box']['h']/2 for s in samples]
                assert amplitude-.15<max(centers)-min(centers)<amplitude+.05
            item['measured_float_ranges_px']=ranges
            amplitudes=(8,9,7) if width<1200 else (10,12,9)
            assert any(max(s['cards'][i]['floatY']/amplitudes[i] for i in range(3))-min(s['cards'][i]['floatY']/amplitudes[i] for i in range(3))>.2 for s in samples)
            assert not await b.evaluate("!!document.querySelector('#home-vtv-host iframe')||!!document.querySelector('script[src*=iframe_api]')")
            for i,vid in enumerate(IDS):
                selector=f'.hero-vtv-card[data-home-vtv-id="{vid}"]';js='document.querySelector('+json.dumps(selector)+')'
                await b.evaluate(js+'.scrollIntoView({behavior:"instant",block:"center"})')
                point=await b.evaluate('(()=>{const r='+js+'.getBoundingClientRect();return{x:r.x+r.width/2,y:r.y+r.height/2}})()')
                if width<768:
                    for _ in range(3):
                        await b.call('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point]});await asyncio.sleep(.22)
                        assert await b.evaluate(js+'.hasAttribute("data-laban-pressed")')
                        await b.wait_for('(()=>{const s=getComputedStyle('+js+');return Math.abs(parseFloat(s.translate.split(" ").at(-1))+1)<.001&&Math.abs(parseFloat(s.scale)-.985)<.001})()',2)
                        active=await b.samples(320,100);item['last_touch_samples']=active;item['last_touch_card']=i;valid(active);assert still(active,i)
                        assert all(abs(float(s['cards'][i]['translate'].split()[-1].removesuffix('px'))+1)<.01 and .98<=float(s['cards'][i]['scale'])<1 for s in active),'Touch feedback not settled'
                        await b.call('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]})
                else:
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved',**point});await asyncio.sleep(.25)
                    await b.wait_for('(()=>{const s=getComputedStyle('+js+');return Math.abs(parseFloat(s.rotate))<.001&&Math.abs(parseFloat(s.translate.split(" ").at(-1))+8)<.001})()',2)
                    active=await b.samples();valid(active);assert still(active,i)
                    assert all(abs(float(s['cards'][i]['rotate'].removesuffix('deg')))<.02 and abs(float(s['cards'][i]['translate'].split()[-1].removesuffix('px'))+8)<.01 and float(s['cards'][i]['scale'])<=1.0401 for s in active),'Hover feedback not settled'
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
                resumed=await b.samples(650);assert not still(resumed,i);valid(resumed)
            item['hover_or_touch_pause_and_resume']='PASS'
            # Keyboard focus pauses float independently of the card's focus transform.
            await b.call('Input.dispatchKeyEvent',{'type':'keyDown','key':'Tab','code':'Tab','windowsVirtualKeyCode':9})
            await b.call('Input.dispatchKeyEvent',{'type':'keyUp','key':'Tab','code':'Tab','windowsVirtualKeyCode':9})
            await b.evaluate("document.querySelector('.hero-vtv-card.card-design').focus()")
            await asyncio.sleep(.25);focused=await b.samples();valid(focused);assert still(focused,1)
            assert await b.evaluate("document.querySelector('.hero-vtv-card.card-design').matches(':focus-visible')")
            await b.evaluate('document.activeElement.blur()')
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
            reduced=await b.samples();valid(reduced)
            assert all(still(reduced,i) for i in range(3))
            assert all(c['floatAnimation']=='none' and c['floatY']==0 and c['rotate']==('-5deg','4deg','-3deg')[i] for s in reduced for i,c in enumerate(s['cards']))
            item['reduced_motion_samples']=reduced;item['keyboard_focus']='PASS'
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
            await asyncio.sleep(1.1)
            if width in (390,1440):
                # Capture from document origin so offscreen fixed skip links stay clipped.
                await b.evaluate('window.scrollTo({top:0,behavior:"instant"})')
                clip=await b.evaluate("(()=>{const r=document.querySelector(innerWidth<768?'.hero-art':'.hero').getBoundingClientRect();return{x:0,y:innerWidth<768?scrollY+r.top-16:0,width:innerWidth,height:innerWidth<768?r.height+32:scrollY+r.bottom+16,scale:1}})()")
                shot=await b.call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':clip});(A/f'hero-depth-{width}.png').write_bytes(base64.b64decode(shot['data']))
            item['status']='PASS'
        if '--baseline' in sys.argv:
            report.update(status='STATIONARY_REPRODUCED',js_errors=len(b.errors));return
        # Initial reduced-motion page load must not hide cards behind an entrance delay.
        await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
        await b.call('Page.navigate',{'url':O+'/'});await b.wait_for("document.querySelectorAll('.hero-vtv-card').length===3")
        initial_reduce=await b.samples();assert all(s['cards'][i]['floatY']==0 for s in initial_reduce for i in range(3))
        assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-slot')].every(n=>getComputedStyle(n).opacity==='1'&&getComputedStyle(n).animationName==='none')")
        report['initial_reduced_motion']='PASS'
        await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]});await asyncio.sleep(1.1)
        for i,vid in enumerate(IDS):
            if i==0:
                assert await b.evaluate("document.querySelector('.hero-vtv-card.card-code').href==='https://www.youtube.com/watch?v=STMVMqsehH8'&&document.querySelector('.hero-vtv-card.card-code').tagName==='A'")
                report['playback'][vid]={'status':'SOURCE_LINK_PASS','embed':'BLOCKED_BY_PUBLISHER_NOT_RETRIED'};continue
            selector=f'.hero-vtv-card[data-home-vtv-id="{vid}"]'
            await b.evaluate('document.querySelector('+json.dumps(selector)+').scrollIntoView({block:"center",behavior:"instant"})')
            await b.evaluate('document.querySelector('+json.dumps(selector)+').focus()')
            await b.click(selector);await b.wait_for("document.querySelector('#home-vtv-dialog').open&&document.querySelector('#home-vtv-host iframe')",35)
            await b.wait_for("window.YT?.get?.(document.querySelector('#home-vtv-host iframe')?.id)?.getPlayerState",35)
            expr="window.YT.get(document.querySelector('#home-vtv-host iframe').id)"
            await b.call('Runtime.evaluate',{'expression':expr+'.playVideo()','userGesture':True})
            await b.wait_for(expr+'.getPlayerState()===1&&'+expr+'.getCurrentTime()>1',40)
            first=await b.evaluate('({id:'+expr+'.getVideoData().video_id,time:'+expr+'.getCurrentTime(),state:'+expr+'.getPlayerState()})')
            active=await b.samples(1100,140);valid(active);assert still(active,i) and all(s['cards'][i]['active'] for s in active)
            assert all(not still(active,j) for j in range(3) if j!=i)
            second=await b.evaluate(expr+'.getCurrentTime()');assert first['id']==vid and second>first['time']+.5
            await b.click('#home-vtv-dialog .dialog-close');await b.wait_for("!document.querySelector('#home-vtv-dialog').open&&!document.querySelector('#home-vtv-host iframe')")
            # Focus correctly returns to the trigger and keeps it still until keyboard focus leaves.
            assert await b.evaluate("document.activeElement.classList.contains('hero-vtv-card')&&!document.querySelector('[data-video-active]')")
            await b.evaluate('document.activeElement.blur()');await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
            resumed=await b.samples(900);assert not still(resumed,i);valid(resumed)
            report['playback'][vid]={'status':'PASS','actual_id':first['id'],'live_state':first['state'],'clock_from':first['time'],'clock_to':second,'active_card_stopped':True,'other_cards_continued':True,'close_destroyed_frame_and_resumed':True,'paused_samples':active,'resumed_samples':resumed}
        assert not b.errors,b.errors
        report.update(status='PASS',js_errors=0)

def main():
    p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9311','--remote-allow-origins=http://localhost:9311','--user-data-dir='+str(Path(os.environ['TEMP'])/('bee-motion-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(100):
            try:
                tabs=[t for t in httpx.get('http://localhost:9311/json',timeout=1).json() if t['type']=='page']
                if tabs:break
            except Exception:pass
            time.sleep(.1)
        asyncio.run(run(tabs[0]))
    except Exception as e:report.update(status='FAIL',reason=str(e)[:500],frames=[{'file':Path(x.filename).name,'line':x.lineno} for x in traceback.extract_tb(e.__traceback__)])
    finally:
        p.terminate();p.wait(timeout=10)
        (A/('hero-depth-before.json' if '--baseline' in sys.argv else 'hero-depth-qa.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('widths','playback')},ensure_ascii=True))
    raise SystemExit(0 if report['status'] in ('PASS','STATIONARY_REPRODUCED') else 1)
if __name__=='__main__':main()
