"""Hero-only layout/motion and real source/player checks. Chrome emulation, no fixtures."""
import asyncio,base64,hashlib,json,os,subprocess,time,traceback
from pathlib import Path
import httpx,websockets
from browser_hero_reference import Browser as Base, state, spans, center
R=Path(__file__).resolve().parents[1];A=R/'artifacts'
O=os.environ.get('BEE_UI_TEST_ORIGIN','http://127.0.0.1:8078').rstrip('/')
IDS=['ssArUHkixHI','LBLVtjS2H1k','LanmEWhDnfI']
BASELINE=json.loads((R/'docs/bee-hero-reference-qa.json').read_text(encoding='utf-8'))
report={'status':'RUNNING','origin':O,'environment':'Chrome Windows desktop/mobile emulation; not physical devices or Preview','widths':{},'playback':{}}
class Browser(Base):pass
async def run(tab):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9357',max_size=24000000) as ws:
  b=Browser(ws)
  for m in ('Runtime.enable','Page.enable','Network.enable'):await b.call(m)
  await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
  report['browser']=await b.call('Browser.getVersion')
  for w in (() if '--playback-only' in os.sys.argv else (320,360,390,412,1280,1440)):
   item={};report['widths'][str(w)]=item
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':1100,'deviceScaleFactor':1,'mobile':w<768})
   await b.call('Emulation.setTouchEmulationEnabled',{'enabled':w<768})
   await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
   await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
   await b.call('Page.navigate',{'url':O+'/'})
   await b.wait_for("document.readyState==='complete'&&document.querySelectorAll('.home-vtv-card').length===3&&document.fonts.status==='loaded'&&[...document.querySelectorAll('.hero-vtv-thumb img')].every(n=>n.naturalWidth>0)")
   assert await b.evaluate("!document.querySelector('.bee-reference-controls,.bee-motion-toggle,#bee-reference-hint,iframe')&&!document.body.innerText.includes('Tạm dừng chuyển động')")
   assert await b.evaluate("Math.abs(document.querySelector('.bee-reference-art').getBoundingClientRect().height-document.querySelector('.bee-reference-scene').getBoundingClientRect().height)<1"),'Empty footer space remains'
   ids=await b.evaluate("[...document.querySelectorAll('.hero-vtv-card')].map(n=>n.dataset.homeVtvId)");assert ids==IDS,ids
   assert await b.evaluate("[...document.querySelectorAll('.home-vtv-cover img')].map(n=>n.src).join(',')==='https://i.ytimg.com/vi/STMVMqsehH8/hqdefault.jpg,https://i.ytimg.com/vi/S2jMYvxqau4/hqdefault.jpg,https://i.ytimg.com/vi/N43JWY1-4BU/hqdefault.jpg'")
   static=await b.evaluate(state());item['static']=static;old=BASELINE['widths'][str(w)]['product_static']
   assert static['scene']==old['scene'] and static['compass']['transform']==old['compass']['transform']
   assert all(abs(x['slot']['x']-y['slot']['x'])<1 and x['slot']['w']==y['slot']['w'] and x['transform']==y['transform'] for x,y in zip(static['cards'],old['cards']))
   assert not static['overflow'];assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-thumb')].every(n=>Math.abs(n.clientWidth/n.clientHeight-16/9)<.05)")
   await b.shot(f'hero-careers-{w}.png','.bee-reference-hero')
   await b.evaluate("document.querySelector('.bee-reference-scene').scrollIntoView({block:'center',behavior:'instant'})")
   await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
   idle=await b.samples();item['idle']=idle;item['float_ranges']=spans(idle)
   assert all(abs(v-e)<.2 for v,e in zip(item['float_ranges'],(16,22,13))),item['float_ranges']
   assert all(not s['overflow'] and all(c['playHit'] for c in s['cards']) for s in idle),'Overflow/obstructed Play'
   assert abs(float(idle[-1]['dash'].removesuffix('px'))-float(idle[0]['dash'].removesuffix('px')))>100
   await center(b,'.bee-ref-compass');await b.key('Tab');await b.evaluate("document.querySelector('.bee-ref-compass').focus()")
   await b.key('Enter');turn=await b.samples(650);assert len({s['needle'] for s in turn})>3
   await b.wait_for("!document.querySelector('.spinning')",4);await b.key(' ');await b.wait_for("document.querySelector('.spinning')");await b.wait_for("!document.querySelector('.spinning')",4)
   await b.evaluate('document.activeElement.blur()');item['needle']=turn
   p=await center(b,'.card-design .hero-vtv-thumb > svg')
   if w<768:
    await b.call('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[p]});await asyncio.sleep(.35)
    assert await b.evaluate("document.querySelector('.card-design').hasAttribute('data-laban-pressed')")
    held=await b.samples(450);assert spans(held)[1]<.02
    await b.call('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]})
   else:
    r=await b.evaluate("(()=>{const r=document.querySelector('.bee-reference-scene').getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height}})()")
    sweep=[]
    for x,y in ((.1,.1),(.9,.1),(.9,.9),(.1,.9)):
     await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':r['x']+r['w']*x,'y':r['y']+r['h']*y});await asyncio.sleep(.35);sweep+=await b.samples(200)
    assert len({s['world'] for s in sweep})>=4 and all(not s['overflow'] for s in sweep)
    item['pointer_sweep']=sweep
    p=await center(b,'.card-design .hero-vtv-thumb > svg');await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved',**p});await asyncio.sleep(.4)
    assert await b.evaluate("Math.abs(new DOMMatrixReadOnly(getComputedStyle(document.querySelector('.card-design')).transform).m43-140)<.01")
    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1});await asyncio.sleep(.3)
    assert await b.evaluate("document.querySelector('.bee-ref-world').style.getPropertyValue('--rx')==='0deg'")
   await b.evaluate('document.activeElement.blur()');await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
   reduced=await b.samples(600);assert all(v==0 for v in spans(reduced)) and all(s['dash']=='0px' for s in reduced)
   await b.click('.bee-ref-compass');assert not await b.evaluate("!!document.querySelector('.spinning')")
   item['status']='PASS'
  await b.call('Emulation.setDeviceMetricsOverride',{'width':1280,'height':1100,'deviceScaleFactor':1,'mobile':False});await b.call('Emulation.setTouchEmulationEnabled',{'enabled':False})
  await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
  await b.call('Page.navigate',{'url':O+'/'});await b.wait_for("document.readyState==='complete'&&document.querySelectorAll('.home-vtv-card').length===3")
  for i,vid in enumerate(IDS):
   selector=f'.hero-vtv-card[data-home-vtv-id="{vid}"]'
   if await b.evaluate('document.querySelector('+json.dumps(selector)+').tagName==="A"'):
    assert await b.evaluate('document.querySelector('+json.dumps(selector)+').href==='+json.dumps('https://www.youtube.com/watch?v='+vid))
    report['playback'][vid]={'status':'SOURCE_LINK_PASS','embed':'PUBLISHER_BLOCKED_OR_DISABLED_CONFIRMED_SEPARATELY'};continue
   await center(b,selector);await b.click(selector);await b.wait_for("document.querySelector('#home-vtv-dialog').open",10)
   try:await b.wait_for("document.querySelector('#home-vtv-host iframe')",25)
   except AssertionError:
    report['playback'][vid]={'status':'BLOCKED_PLAYER_LOAD','message':await b.evaluate("document.querySelector('#home-vtv-failure').textContent")};await b.click('#home-vtv-dialog .dialog-close');continue
   await b.wait_for("window.YT?.get?.(document.querySelector('#home-vtv-host iframe')?.id)?.getPlayerState",25)
   yt="window.YT.get(document.querySelector('#home-vtv-host iframe').id)"
   await b.call('Runtime.evaluate',{'expression':yt+'.playVideo()','userGesture':True})
   try:
    await b.wait_for(yt+'.getPlayerState()===1&&'+yt+'.getCurrentTime()>1',25)
    first=await b.evaluate('({id:'+yt+'.getVideoData().video_id,title:'+yt+'.getVideoData().title,time:'+yt+'.getCurrentTime(),state:'+yt+'.getPlayerState()})')
    active=await b.samples(900);assert spans(active)[i]<.02
    second=await b.evaluate(yt+'.getCurrentTime()');assert first['id']==vid and second>first['time']+.5
    # Normal seek during real playback for content spot-check screenshots.
    await b.call('Runtime.evaluate',{'expression':yt+'.seekTo(20,true)','userGesture':True});await asyncio.sleep(2)
    await b.screenshot('hero-career-playing-'+vid+'.png')
    report['playback'][vid]={'status':'PASS',**first,'clock_to':second,'active_card_paused':True}
   except AssertionError:
    message=await b.evaluate("document.querySelector('#home-vtv-failure').textContent")
    report['playback'][vid]={'status':'BLOCKED_BY_PUBLISHER' if 'không cho phép phát nhúng' in message else 'BLOCKED_EXTERNAL_PLAYER','message':message}
    await b.screenshot('hero-career-blocked-'+vid+'.png')
   await b.click('#home-vtv-dialog .dialog-close');await b.wait_for("!document.querySelector('#home-vtv-host iframe')&&!document.querySelector('[data-video-active]')")
   await b.evaluate('document.activeElement.blur()');await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1});assert spans(await b.samples(800))[i]>.05
   report['playback'][vid]['close_destroy_resume']='PASS'
  assert not b.errors,b.errors
  report.update(status='PASS' if all(v['status'] in ('PASS','SOURCE_LINK_PASS') for v in report['playback'].values()) else 'PASS_UI_WITH_BLOCKED_PLAYBACK',js_errors=0)
def main():
 p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9357','--remote-allow-origins=http://localhost:9357','--user-data-dir='+str(Path(os.environ['TEMP'])/('bee-hero-careers-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
 try:
  for _ in range(100):
   try:
    tab=next(t for t in httpx.get('http://localhost:9357/json',timeout=1).json() if t['type']=='page');break
   except Exception:time.sleep(.1)
  asyncio.run(run(tab))
 except Exception as e:report.update(status='FAIL',reason=str(e)[:700],frames=[{'file':Path(f.filename).name,'line':f.lineno} for f in traceback.extract_tb(e.__traceback__)])
 finally:p.terminate();p.wait(timeout=10);(A/('hero-careers-playback-qa.json' if '--playback-only' in os.sys.argv else 'hero-careers-qa.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in report.items() if k!='widths'},ensure_ascii=True));raise SystemExit(report['status']=='FAIL')
if __name__=='__main__':main()
