"""Repeatable before/after browser timings and responsive inspection.

Optional controlled delays are QA-only, never product delays or LIVE AI timings.
"""
import asyncio,base64,json,os,subprocess,sys,time,traceback
from pathlib import Path
import httpx,websockets
from browser_smoke import Browser

R=Path(__file__).resolve().parents[1];A=R/'artifacts/experience';A.mkdir(parents=True,exist_ok=True)
O=os.environ.get('BEE_EXPERIENCE_ORIGIN','http://127.0.0.1:8084')
LABEL=sys.argv[1] if len(sys.argv)>1 else 'before'
PORT=9363
INIT=r'''
window.qa={requests:[],shell:null,ready:null};
const f=fetch;window.fetch=async(...args)=>{const path=String(args[0]),start=performance.now();
// Identical controlled slow authentication/config conditions in both revisions.
if(location.hostname==='127.0.0.1'&&['/api/auth/config','/api/ai/config'].includes(path))await new Promise(r=>setTimeout(r,500));
try{const r=await f(...args);if(path.startsWith('/api/'))qa.requests.push({path:path.split('?')[0],method:args[1]?.method||'GET',ms:performance.now()-start,status:r.status,timing:r.headers.get('server-timing')});return r;}
catch(e){qa.requests.push({path:path.split('?')[0],error:e.name});throw e;}};
const observe=()=>{const shell=document.querySelector('#chat-app');
if(shell&&!shell.hidden&&qa.shell===null)qa.shell=performance.now();
if(shell&&!shell.hidden&&!document.querySelector('#start-chat')?.disabled&&qa.ready===null)qa.ready=performance.now();};
new MutationObserver(observe).observe(document,{subtree:true,attributes:true,childList:true});
if(location.hostname==='127.0.0.1')sessionStorage.setItem('__fixture_login','1');
'''

async def shot(b,name,selector=None):
 await asyncio.sleep(.2)
 p={'format':'png','captureBeyondViewport':True}
 if selector:
  await b.evaluate('document.querySelector('+json.dumps(selector)+').scrollIntoView({block:"start",behavior:"instant"})')
  clip=await b.evaluate('(()=>{const r=document.querySelector('+json.dumps(selector)+').getBoundingClientRect();return{x:Math.max(0,r.x),y:Math.max(0,r.y+scrollY),width:r.width,height:r.height,scale:1}})()');p['clip']=clip
 result=await b.call('Page.captureScreenshot',p);(A/name).write_bytes(base64.b64decode(result['data']))

async def navigate(b,path):
 await b.call('Page.navigate',{'url':O+path});await b.wait_for("document.readyState==='complete'",40)

async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{PORT}',max_size=24000000) as ws:
  b=Browser(ws)
  for m in ('Runtime.enable','Page.enable','Network.enable'):await b.call(m)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':INIT})
  await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
  out['browser']=await b.call('Browser.getVersion')
  out['timings']=[];out['widths']={}
  for iteration in range(3):
   await navigate(b,'/ai-career-advisor');await b.wait_for("!document.querySelector('#chat-app')?.hidden&&!document.querySelector('#start-chat').disabled",40)
   await asyncio.sleep(.2)
   p=await b.evaluate('({shell:qa.shell,ready:qa.ready,requests:qa.requests,resources:performance.getEntriesByType("resource").filter(r=>/\\.(js|css)(\\?|$)/.test(r.name)).map(r=>({path:new URL(r.name).pathname,start:r.startTime,ms:r.duration,bytes:r.transferSize})),navigation:performance.getEntriesByType("navigation").map(r=>({ttfb:r.responseStart,dom:r.domContentLoadedEventEnd,load:r.loadEventEnd}))})')
   await b.evaluate("window.qa.createAt=performance.now();document.querySelector('#start-chat').click()")
   await b.wait_for("!document.querySelector('#career-survey').hidden&&!document.querySelector('#survey-next').disabled")
   p['create_ready_ms']=await b.evaluate('performance.now()-qa.createAt');p['create_requests']=await b.evaluate('qa.requests.filter(r=>r.method==="POST")');out['timings'].append(p)
   await b.evaluate("document.querySelector('#new-chat').click()")
  for width in (320,360,390,412,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':900,'deviceScaleFactor':1,'mobile':width<768})
   await b.call('Emulation.setTouchEmulationEnabled',{'enabled':width<768})
   await navigate(b,'/');await b.wait_for("document.querySelectorAll('[data-mobile-group]').length===12&&document.fonts.status==='loaded'",40)
   await shot(b,f'{LABEL}-careers-{width}.png','#careers');await shot(b,f'{LABEL}-about-{width}.png','#about')
   state=await b.evaluate('({overflow:document.documentElement.scrollWidth>innerWidth,about:[...document.querySelectorAll(".about-visual,.about-big,.about-copy")].map(n=>({class:n.className,w:n.getBoundingClientRect().width,scroll:n.scrollWidth,client:n.clientWidth})),groups:document.querySelectorAll("[data-mobile-group]").length})')
   await b.evaluate("document.querySelectorAll('[data-mobile-group]')[2].click()")
   await b.wait_for("document.querySelector('#career-status').dataset.loading==='false'&&document.querySelectorAll('[data-mobile-career]').length>0")
   state['selected']=await b.evaluate('({count:document.querySelectorAll("[data-mobile-career]").length,back:document.querySelector("[data-mobile-back]")?.getBoundingClientRect().height,loading:document.querySelectorAll(".mobile-grid-loading").length,requests:qa.requests.filter(r=>r.path==="/api/career-library").length})')
   await shot(b,f'{LABEL}-selected-{width}.png','#careers')
   await navigate(b,'/ai-career-advisor');await b.wait_for("!document.querySelector('#chat-app')?.hidden&&!document.querySelector('#start-chat').disabled",40)
   await b.evaluate("document.querySelector('#new-chat').click()")
   await shot(b,f'{LABEL}-chat-{width}.png')
   state['chat']=await b.evaluate('({overflow:document.documentElement.scrollWidth>innerWidth,main:document.querySelector("#chat-main").clientWidth,composerBottom:document.querySelector(".composer-area").getBoundingClientRect().bottom,viewport:visualViewport.height})')
   out['widths'][str(width)]=state
  out['js_errors']=b.errors;out['status']='PASS'

def main():
 env={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','PATH','PATHEXT','TEMP','TMP','PROGRAMFILES','PROGRAMFILES(X86)','LOCALAPPDATA','APPDATA','USERPROFILE','COMSPEC'}}
 env.update(PYTHON_DOTENV_DISABLED='1',PYTHONUTF8='1',AI_DEMO_MODE='true',DATABASE_URL='sqlite:///'+str(A/f'{LABEL}-{time.time_ns()}.sqlite3'))
 fixture='bee_experience_fixture:app'
 if os.environ.get('BEE_TEST_POSTGRES_URL'):
  from urllib.parse import urlparse
  database=os.environ['BEE_TEST_POSTGRES_URL'];assert urlparse(database).hostname=='127.0.0.1','QA accepts loopback only'
  env['DATABASE_URL']=database;fixture='bee_optional_survey_fixture:app'
 log=(A/f'{LABEL}-server.log').open('ab')
 server=subprocess.Popen([sys.executable,'-m','uvicorn',fixture,'--app-dir','tests','--host','127.0.0.1','--port','8084'],cwd=R,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
 browser=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server',f'--remote-debugging-port={PORT}',f'--remote-allow-origins=http://localhost:{PORT}','--user-data-dir='+str(A/f'chrome-{time.time_ns()}'),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
 out={'environment':'Local Chrome emulation + synthetic Member/Firebase/AI fixture, fresh SQLite; not LIVE services or physical phones','controlled_delay_ms':{'auth_config':500,'ai_config':500},'label':LABEL}
 if os.environ.get('BEE_TEST_POSTGRES_URL'):out['environment']='Local PostgreSQL real transactions + synthetic Firebase/model, Chrome emulation; NOT Neon or LIVE services'
 try:
  for _ in range(150):
   try:
    tab=next(t for t in httpx.get(f'http://localhost:{PORT}/json',timeout=1).json() if t['type']=='page');httpx.get(O+'/',timeout=1).raise_for_status();break
   except Exception:time.sleep(.15)
  asyncio.run(run(tab,out))
 except Exception as e:out.update(status='FAIL',reason=str(e)[:1600],frames=[{'file':Path(f.filename).name,'line':f.lineno} for f in traceback.extract_tb(e.__traceback__)] )
 finally:
  for p in (browser,server):p.terminate();p.wait(timeout=15)
  log.close();(A/f'{LABEL}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps({k:v for k,v in out.items() if k not in ('widths','browser','timings')},ensure_ascii=True));raise SystemExit(out['status']=='FAIL')
if __name__=='__main__':main()
