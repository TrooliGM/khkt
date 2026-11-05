"""Fresh conversation startup: real local PG/auth-cookie, synthetic Firebase.
Controlled config500ms + POST-session500ms. No AI messages or quota reset.
"""
import os,sys,json,asyncio,websockets
from pathlib import Path
from urllib.parse import quote
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));os.environ['PYTHON_DOTENV_DISABLED']='1';os.environ['LABAN_TEST_PG_BIN']='D:/khkt/artifacts/postgres-tools/pgsql/bin'
import browser_bee_experience as h
from postgres_fixture import LocalPostgres
from browser_smoke import Browser
async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}') as ws:
  b=Browser(ws)
  for m in ('Page.enable','Runtime.enable','Network.enable'):await b.call(m)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT+"\nconst fpost=fetch;fetch=async(...a)=>{if(String(a[0])==='/api/ai/sessions'&&a[1]?.method==='POST')await new Promise(r=>setTimeout(r,500));return fpost(...a);};window.qaFresh=null;const probe=setInterval(()=>{const n=document.querySelector('#message-input');if(n&&!n.disabled&&n.value.includes('Lập trình viên')&&qaFresh===null){qaFresh=performance.now();clearInterval(probe)}},25);setTimeout(()=>clearInterval(probe),20000);"})
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':"const recoverFetch=fetch;fetch=async(...a)=>{if(String(a[0])==='/api/ai/config'&&sessionStorage.getItem('__qa_fail_config')==='1'){sessionStorage.removeItem('__qa_fail_config');await new Promise(r=>setTimeout(r,100));return new Response(JSON.stringify({detail:'Lỗi tổng hợp kiểm thử cấu hình'}),{status:503,headers:{'content-type':'application/json'}})}return recoverFetch(...a)};"})
  out['cases']=[]
  for actor,extra in [('Guest','&fixture_no_firebase=1'),('Member','')]:
   for i in range(3):
    previous=await b.evaluate('performance.timeOrigin')
    await h.navigate(b,'/ai-career-advisor?mode=career_exploration&career_id=lap-trinh'+extra)
    await b.wait_for(f'performance.timeOrigin!=={previous}&&window.qaFresh!==null&&window.qaFresh!==undefined',35)
    row=await b.evaluate("({ready_ms:qaFresh,posts:qa.requests.filter(r=>r.path==='/api/ai/sessions'&&r.method==='POST').length,auto_send:qa.requests.filter(r=>r.path==='/api/ai/chat').length,quota:document.querySelector('#guest-quota-text').textContent})")
    assert row['posts']==1 and row['auto_send']==0;row.update(actor=actor,iteration=i+1);out['cases'].append(row)
    await b.evaluate("document.querySelector('#new-chat').click()")
  if h.LABEL.endswith('after'):
   await b.evaluate("sessionStorage.setItem('__qa_fail_config','1')")
   await h.navigate(b,'/ai-career-advisor?mode=career_exploration&career_id=lap-trinh')
   await b.wait_for("qa.requests.some(r=>r.path==='/api/ai/sessions'&&r.method==='POST'&&r.status===201)")
   staged=await b.evaluate("JSON.parse(sessionStorage.getItem('laban.active-journey.v1'))?.id")
   assert staged
   previous=await b.evaluate('performance.timeOrigin');await b.call('Page.reload')
   await b.wait_for(f'performance.timeOrigin!=={previous}&&window.qaFresh!==null&&window.qaFresh!==undefined',35)
   assert await b.evaluate("new URL(location.href).searchParams.get('conversation')==="+json.dumps(staged)+"&&qa.requests.filter(r=>r.path==='/api/ai/sessions'&&r.method==='POST').length===0")
   out['config_failure_after_post']='PASS: reload reused owner-verified created session, zero new POST; no lost career prompt'
  assert not b.errors;out.update(status='PASS',js_errors=0,environment='Chrome157 synthetic Firebase, actual local Guest cookie + disposable local PG, both config and create delayed500ms; NOT LIVE/physical')
h.run=run
with LocalPostgres() as pg:
 schema=pg.schema();os.environ['BEE_TEST_POSTGRES_URL']=pg.url+'?options='+quote('-c search_path='+schema.schema_name);h.main()
