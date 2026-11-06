"""Before/after Chrome emulation; synthetic Firebase + real disposable local PG.
No production services, no user data, no claimed Preview speed measurements.
"""
import os,sys,json,asyncio,subprocess,time,traceback
from pathlib import Path
from urllib.parse import quote
import httpx,websockets
sys.path.insert(0,str(Path(__file__).resolve().parent))
from postgres_fixture import LocalPostgres
from browser_smoke import Browser
R=Path(__file__).resolve().parents[1];A=R/'artifacts/chat-opening';A.mkdir(parents=True,exist_ok=True)
LABEL=sys.argv[1] if len(sys.argv)>1 else 'after';PORT=9389;WEB=8093;ORIGIN=f'http://127.0.0.1:{WEB}'
INIT=r'''
window.openQA={calls:[],input:null,view:null,composer:null,history:null,start:performance.now()};
const originalFetch=fetch;window.fetch=async(input,options)=>{
 const url=new URL(typeof input==='string'?input:input.url,location.href),path=url.pathname;
 const start=performance.now();const response=await originalFetch(input,options);
 if(url.origin===location.origin&&path.startsWith('/api/')){
  const row={kind:path==='/api/ai/sessions'?(options?.method==='POST'?'create':'history'):path.startsWith('/api/ai/sessions/')?'session':path==='/api/ai/chat'?'chat':path==='/api/ai/config'?'config':path==='/api/ai/guest/session'?'guest':'other',method:options?.method||'GET',start,headers:performance.now(),status:response.status};openQA.calls.push(row);
  const read=response.json.bind(response);response.json=async()=>{const data=await read();row.complete=performance.now();if(row.kind==='history')openQA.history=row.complete;return data;};
 }return response;
};
const visible=n=>n&&!n.hidden&&n.getBoundingClientRect().width>0&&!n.closest('[hidden]');
const watch=()=>{const field=document.querySelector('#message-input');if(visible(field)&&openQA.composer===null)openQA.composer=performance.now();if(document.querySelector('#chat-app')&&!document.querySelector('#auth-loading')?.hidden===false&&document.body.dataset.chatState!=='connecting'&&openQA.view===null)openQA.view=performance.now();if(visible(field)&&!field.disabled&&openQA.input===null)openQA.input=performance.now();};
new MutationObserver(watch).observe(document,{childList:true,subtree:true,attributes:true});
document.addEventListener('click',e=>{const a=e.target.closest('a');if(a&&new URL(a.href).pathname==='/ai-career-advisor')sessionStorage.setItem('__qa_open_click',String(performance.timeOrigin+performance.now()));},true);
'''
async def navigate(b,path):
 await b.call('Page.navigate',{'url':ORIGIN+path});await b.wait_for("document.readyState==='complete'",40)
async def snapshot(b):
 return await b.evaluate("(()=>{const offset=performance.timeOrigin-Number(sessionStorage.getItem('__qa_open_click')||performance.timeOrigin);return{view_ms:openQA.view===null?null:offset+openQA.view,composer_ms:openQA.composer===null?null:offset+openQA.composer,input_ms:openQA.input===null?null:offset+openQA.input,backend_ready_ms:offset+performance.now(),history_ms:openQA.history===null?null:offset+openQA.history,calls:openQA.calls.map(r=>({...r,start:offset+r.start,headers:offset+r.headers,complete:r.complete===undefined?null:offset+r.complete})),draft_kept:document.querySelector('#message-input').value==='QA opening draft',overflow:document.documentElement.scrollWidth>innerWidth,metrics:window.beeChatOpening?.report?.()||null}})()")
async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{PORT}',max_size=24000000) as ws:
  b=Browser(ws)
  for method in ('Runtime.enable','Page.enable','Network.enable'):await b.call(method)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':INIT})
  out['browser']=await b.call('Browser.getVersion');out['cases']=[]
  last_member=False
  async def open_case(label,width=1440,member=False,career=False,reload=False,type_draft=True):
   nonlocal last_member
   await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':900,'deviceScaleFactor':1,'mobile':width<768})
   if not reload:
    await navigate(b,'/')
    await b.evaluate("sessionStorage.setItem('__fixture_login',"+json.dumps('1' if member else '')+")")
    if member!=last_member:
     # Simulate sign-out's invalidation when switching synthetic actors.
     # Retain cookies/quota and all drafts; do not send another actor's pointer.
     await b.evaluate("sessionStorage.removeItem('laban.active-journey.v1')")
    last_member=member
    target='/ai-career-advisor?mode=career_exploration&career_id=lap-trinh' if career else '/ai-career-advisor?mode=career_discovery'
    await b.evaluate("(()=>{const a=document.querySelector('a[href^=\"/ai-career-advisor\"]');a.href="+json.dumps(target)+";a.click()})()")
   else:
    await b.evaluate("sessionStorage.setItem('__qa_open_click',String(performance.timeOrigin+performance.now()))")
    await b.call('Page.reload')
   await b.wait_for("location.pathname==='/ai-career-advisor'&&!!document.querySelector('#message-input')",30)
   # Click only the existing optional Skip as soon as enabled. No chat messages.
   await b.wait_for("(!document.querySelector('#message-input').disabled&&!document.querySelector('#message-form').hidden)||(!document.querySelector('#survey-choice').hidden&&!document.querySelector('#skip-survey').disabled)",35)
   await b.evaluate("(()=>{const s=document.querySelector('#skip-survey');if(!document.querySelector('#survey-choice').hidden&&!s.disabled)s.click()})()")
   await b.wait_for("!document.querySelector('#message-input').disabled&&!document.querySelector('#message-form').hidden",35)
   if type_draft:await b.evaluate("(()=>{const n=document.querySelector('#message-input');n.value='QA opening draft';n.dispatchEvent(new Event('input',{bubbles:true}));if("+json.dumps(LABEL=='after')+"&&(!/conversation=[a-f0-9-]{36}/i.test(location.search)||['creating','loading'].includes(document.body.dataset.chatPhase)))document.querySelector('#message-form').requestSubmit()})()")
   # The premature submit above must never send while initialization is pending.
   await b.wait_for("/conversation=[a-f0-9-]{36}/i.test(location.search)&&!document.querySelector('#message-input').disabled&&document.body.dataset.chatPhase==='idle'",35)
   row=await snapshot(b);row.update(case=label,width=width,actor='Member fixture' if member else 'Guest cookie',draft_expected=type_draft)
   await b.wait_for('openQA.history!==null',35);row['history_ms']=(await snapshot(b))['history_ms']
   row['chat_posts']=await b.evaluate("openQA.calls.filter(r=>r.kind==='chat').length")
   row['create_posts']=await b.evaluate("openQA.calls.filter(r=>r.kind==='create').length")
   if career:row['career_context_kept']=await b.evaluate("document.querySelector('#session-note').textContent.includes('Lập trình viên')")
   if LABEL=='after':
    assert row['metrics']['marks'].get('session_ready') is not None,row
    assert all(r['status']<400 for r in row['calls']),row
    if career:assert row['career_context_kept'],row
   out['cases'].append(row)
  for width in (1440,390):
   await open_case('guest_first' if width==1440 else 'guest_mobile',width)
   await open_case('guest_existing',width)
   await open_case('guest_reload',width,reload=True)
   await b.evaluate("document.querySelector('#new-chat').click()")
   before=await b.evaluate('performance.now()');await b.evaluate("document.querySelector('#skip-survey').click()")
   await b.wait_for("!document.querySelector('#message-input').disabled&&!document.querySelector('#message-form').hidden",35)
   new_input=await b.evaluate('performance.now()-'+str(before))
   await b.wait_for("document.body.dataset.chatPhase==='idle'&&/conversation=/.test(location.search)",35)
   out['cases'].append({'case':'new_conversation','width':width,'input_ms':new_input,'backend_ready_ms':await b.evaluate('performance.now()-'+str(before)),'chat_posts':await b.evaluate("openQA.calls.filter(r=>r.kind==='chat').length")})
  await open_case('member_history',1440,member=True)
  await open_case('career_entry',390,member=True,career=True)
  await b.evaluate("sessionStorage.clear();localStorage.clear()")
  await open_case('career_prefill',390,career=True,type_draft=False)
  out['errors']=b.errors;out['status']='PASS' if not b.errors else 'FAIL'
  for row in out['cases']:
   assert not row.get('overflow',False)
   if LABEL=='after' and row.get('draft_expected',False):assert row.get('draft_kept',True),'Typed draft was overwritten'
   assert row.get('chat_posts',0)==0,'Opening must not auto-send any chat'
  await b.screenshot('opening-'+LABEL+'.png')

def main():
 env={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','PATH','PATHEXT','TEMP','TMP','PROGRAMFILES','PROGRAMFILES(X86)','LOCALAPPDATA','APPDATA','USERPROFILE','COMSPEC'}}
 env.update(PYTHON_DOTENV_DISABLED='1',PYTHONUTF8='1',AI_DEMO_MODE='true')
 out={'label':LABEL,'environment':'Chrome headless emulation, synthetic Firebase/Member + real disposable loopback PostgreSQL; NOT deployed Preview, real provider or physical phone','controlled_delay_ms':{'firebase_init':900,'restore':300,'guest':400,'config':500,'create':1500,'session_get':1100,'history':3000}}
 with LocalPostgres() as pg:
  schema=pg.schema();env['DATABASE_URL']=pg.url+'?options='+quote('-c search_path='+schema.schema_name)
  log=(A/(LABEL+'-server.log')).open('ab')
  server=subprocess.Popen([sys.executable,'-m','uvicorn','bee_opening_fixture:app','--app-dir','tests','--host','127.0.0.1','--port',str(WEB)],cwd=R,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
  browser=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server',f'--remote-debugging-port={PORT}',f'--remote-allow-origins=http://localhost:{PORT}','--user-data-dir='+str(A/('chrome-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
  try:
   for _ in range(150):
    try:tab=next(t for t in httpx.get(f'http://localhost:{PORT}/json',timeout=1).json() if t['type']=='page');httpx.get(ORIGIN+'/',timeout=1).raise_for_status();break
    except Exception:time.sleep(.15)
   asyncio.run(run(tab,out))
  except Exception as error:out.update(status='FAIL',reason=str(error)[:1600],frames=[{'file':Path(f.filename).name,'line':f.lineno} for f in traceback.extract_tb(error.__traceback__)])
  finally:
   for process in (browser,server):process.terminate();process.wait(timeout=15)
   log.close()
 (A/(LABEL+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
 print(json.dumps({k:v for k,v in out.items() if k not in ('cases','browser')},ensure_ascii=True));raise SystemExit(out['status']!='PASS')
if __name__=='__main__':main()
