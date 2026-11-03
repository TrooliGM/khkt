"""Activate actual Hero source links with native mouse/touch, then Back to Bee."""
import asyncio,json,os,subprocess,time,traceback
from pathlib import Path
import httpx,websockets
from browser_hero_reference import Browser,center
R=Path(__file__).resolve().parents[1];A=R/'artifacts';O=os.environ.get('BEE_UI_TEST_ORIGIN','http://127.0.0.1:8078').rstrip('/')
IDS=['ssArUHkixHI','LBLVtjS2H1k','LanmEWhDnfI'];report={'status':'RUNNING','environment':'Chrome native mouse/touch in emulated desktop/mobile; not physical phones','checks':[]}
async def run(tab):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9359',max_size=16000000) as ws:
  b=Browser(ws)
  for m in ('Runtime.enable','Page.enable'):await b.call(m)
  await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
  for width in (1440,390):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':1000,'deviceScaleFactor':1,'mobile':width<768})
   await b.call('Emulation.setTouchEmulationEnabled',{'enabled':width<768})
   await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
   for vid in IDS:
    await b.call('Page.navigate',{'url':O+'/'})
    await b.wait_for("document.readyState==='complete'&&document.querySelectorAll('.home-vtv-card').length===3")
    selector=f'.hero-vtv-card[data-home-vtv-id="{vid}"] .hero-vtv-thumb > svg'
    p=await center(b,selector)
    if width<768:
     await b.call('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[p]});await asyncio.sleep(.12)
     await b.call('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    else:
     await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved',**p});await asyncio.sleep(.4)
     p=await center(b,selector)
     for kind in ('mousePressed','mouseReleased'):await b.call('Input.dispatchMouseEvent',{'type':kind,'button':'left','clickCount':1,**p})
    await b.wait_for("location.hostname.endsWith('youtube.com')&&new URL(location.href).searchParams.get('v')==="+json.dumps(vid),30)
    item={'width':width,'video_id':vid,'source_url':await b.evaluate("location.origin+location.pathname+'?v='+new URL(location.href).searchParams.get('v')"),'native_activation':'touch' if width<768 else 'mouse','status':'PASS'}
    await b.evaluate('history.back()');await b.wait_for("location.origin==="+json.dumps(O)+"&&document.querySelectorAll('.hero-vtv-card').length===3",30)
    assert await b.evaluate("!document.querySelector('#home-vtv-dialog').open&&!document.querySelector('#home-vtv-host iframe')")
    item['same_tab_back']='PASS';report['checks'].append(item)
  # Provider page internals are not application regressions; record any observed exceptions.
  report.update(status='PASS',observed_browser_exceptions=len(b.errors),source_playback='Not asserted; embedding denial is recorded separately')
p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9359','--remote-allow-origins=http://localhost:9359','--user-data-dir='+str(Path(os.environ['TEMP'])/('bee-source-links-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
try:
 for _ in range(100):
  try:
   tab=next(t for t in httpx.get('http://localhost:9359/json',timeout=1).json() if t['type']=='page');break
  except Exception:time.sleep(.1)
 asyncio.run(run(tab))
except Exception as e:report.update(status='FAIL',reason=str(e)[:900])
finally:p.terminate();p.wait(timeout=10);(A/'hero-careers-source-links.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report));raise SystemExit(report['status']!='PASS')
