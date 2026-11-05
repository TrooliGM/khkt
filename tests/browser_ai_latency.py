"""Chrome navigation timing with controlled500ms config/detail latency; not LIVE."""
import os,sys,json,asyncio,websockets
from pathlib import Path
from urllib.parse import quote
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ['PYTHON_DOTENV_DISABLED']='1';os.environ['LABAN_TEST_PG_BIN']='D:/khkt/artifacts/postgres-tools/pgsql/bin'
import browser_bee_experience as h
from postgres_fixture import LocalPostgres
from browser_smoke import Browser
async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}') as ws:
  b=Browser(ws)
  for m in ('Page.enable','Runtime.enable','Network.enable'):await b.call(m)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT+"\nconst originalFetch=fetch;fetch=async(...a)=>{if(/^\\/api\\/ai\\/sessions\\/[a-f0-9-]{36}$/.test(String(a[0])))await new Promise(r=>setTimeout(r,500));return originalFetch(...a);};window.qaOwned=null;const ownerProbe=setInterval(()=>{if(document.querySelector('#messages .message-row.user')?.textContent.includes('QA: owned-history-latency')&&!document.querySelector('#message-input').disabled&&qaOwned===null){qaOwned=performance.now();clearInterval(ownerProbe)}},25);setTimeout(()=>clearInterval(ownerProbe),20000);"})
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':"window.qaRender={body:null,dom:null,two_raf:null};const bodyJSON=Response.prototype.json;Response.prototype.json=async function(...args){const d=await bodyJSON.apply(this,args);if(this.url.endsWith('/api/ai/chat'))qaRender.body=performance.now();return d};new MutationObserver(()=>{if(qaRender.body!==null&&qaRender.dom===null&&document.querySelector('#messages')?.textContent.includes('DỮ LIỆU KIỂM THỬ TỔNG HỢP')){qaRender.dom=performance.now();requestAnimationFrame(()=>requestAnimationFrame(()=>qaRender.two_raf=performance.now()))}}).observe(document,{childList:true,subtree:true});"})
  await h.navigate(b,'/ai-career-advisor?mode=career_exploration&career_id=lap-trinh');await b.wait_for("document.body.dataset.surveyStage==='chat'&&!document.querySelector('#message-input').disabled")
  await b.evaluate("document.querySelector('#message-input').value='QA: owned-history-latency';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
  await b.wait_for("qa.requests.some(r=>r.path==='/api/ai/chat')&&!document.querySelector('#message-input').disabled")
  await b.wait_for('qaRender.two_raf!==null')
  out['frontend_render']=await b.evaluate('({body_to_dom_ms:qaRender.dom-qaRender.body,body_to_two_raf_ms:qaRender.two_raf-qaRender.body,scope:"Synthetic long reply, actual JSON parse-to-DOM; two requestAnimationFrame opportunities, not physical screen measurement"})')
  target=await b.evaluate('location.pathname+location.search')
  out['owned_navigation']=[]
  for width in (390,390,390,360,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':900,'deviceScaleFactor':1,'mobile':width<768})
   await h.navigate(b,target);await b.wait_for('window.qaOwned!==null',30)
   row=await b.evaluate('({ready_ms:qaOwned,requests:qa.requests,overflow:document.documentElement.scrollWidth>innerWidth})');row['width']=width;assert not row['overflow']
   out['owned_navigation'].append(row)
  assert not b.errors
  out.update(status='PASS',environment='Chrome157 viewport emulation, synthetic Firebase/model, real disposable PG; config/detail each delayed500ms; NOT LIVE or physical phone',js_errors=0)
h.run=run
with LocalPostgres() as pg:
 schema=pg.schema();os.environ['BEE_TEST_POSTGRES_URL']=pg.url+'?options='+quote('-c search_path='+schema.schema_name)
 h.main()
