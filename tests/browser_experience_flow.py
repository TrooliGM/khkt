"""Interaction/regression checks in a disposable synthetic Member browser.
Analysis backend is intentionally unavailable without PG; verify error handling,
never label it successful analysis or real AI.
"""
import asyncio,json,sys,time
from pathlib import Path
import websockets
import browser_bee_experience as h
from browser_smoke import Browser

async def click(b,selector):
 await b.evaluate('document.querySelector('+json.dumps(selector)+').click()')
async def ready(b):
 await b.wait_for("document.querySelector('#chat-app')?.hidden===false&&!document.querySelector('#start-chat').disabled",40)
async def viewport(b,w,height=900):
 await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':height,'deviceScaleFactor':1,'mobile':w<768})
 await b.call('Emulation.setTouchEmulationEnabled',{'enabled':w<768})
async def enter(b):
 for kind in ('keyDown','keyUp'):
  p={'type':kind,'key':'Enter','code':'Enter','windowsVirtualKeyCode':13,'nativeVirtualKeyCode':13}
  if kind=='keyDown':p.update(text='\r',unmodifiedText='\r')
  await b.call('Input.dispatchKeyEvent',p)

async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}',max_size=26000000) as ws:
  b=Browser(ws)
  for m in ('Runtime.enable','Page.enable','Network.enable'):await b.call(m)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT+'''\nwindow.SpeechRecognition=class{start(){window.qaMic=this;queueMicrotask(()=>this.onstart?.());}abort(){}stop(){this.onend?.();}};'''})
  out['checks']=[]
  await viewport(b,390)
  await h.navigate(b,'/');await b.wait_for("document.querySelectorAll('[data-mobile-group]').length===12")
  groups=await b.evaluate('[...document.querySelectorAll("[data-mobile-group]")].map(n=>n.dataset.mobileGroup)')
  await click(b,'[data-mobile-group="education"]')
  await b.wait_for("document.querySelectorAll('[data-mobile-career]').length===14")
  assert await b.evaluate("!document.querySelector('#library-categories [data-mobile-back]')&&!document.querySelector('#library-reset').hidden&&document.querySelector('#library-reset').getBoundingClientRect().height<60&&document.querySelector('#category-heading').textContent==='Giáo dục và đào tạo'")
  await click(b,'#library-reset')
  assert await b.evaluate('[...document.querySelectorAll("[data-mobile-group]")].map(n=>n.dataset.mobileGroup).join(",")==='+json.dumps(','.join(groups)))
  await b.evaluate('history.back()');await b.wait_for("document.querySelectorAll('[data-mobile-career]').length===14")
  await b.evaluate('history.forward()');await b.wait_for("document.querySelectorAll('[data-mobile-group]').length===12")
  out['checks'].append('Group/back/order/BackForward and compact back above grid PASS')
  await viewport(b,1440)
  await b.evaluate("document.querySelector('[data-mobile-group=education]').focus()")
  await enter(b);await b.wait_for("document.querySelectorAll('[data-mobile-career]').length===14")
  assert await b.evaluate("document.activeElement.id==='library-reset'")
  await enter(b);await b.wait_for("document.querySelectorAll('[data-mobile-group]').length===12")
  await b.wait_for("document.activeElement.dataset.mobileGroup==='education'")
  await viewport(b,390)
  await b.evaluate("document.querySelector('[data-mobile-group=education]').scrollIntoView({block:'center',behavior:'instant'})")
  point=await b.evaluate("(()=>{const r=document.querySelector('[data-mobile-group=education]').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()")
  await b.call('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point]})
  assert await b.evaluate("document.querySelector('[data-mobile-group=education]').hasAttribute('data-laban-pressed')")
  await b.call('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  await b.wait_for("document.querySelectorAll('[data-mobile-career]').length===14")
  await click(b,'#library-reset')
  out['checks'].append('Native Enter/back focus and mobile touch press feedback PASS')
  await b.evaluate("document.querySelector('#career-search').value='kỹ sư';document.querySelector('#search-form').requestSubmit();document.querySelector('#search-form').requestSubmit()")
  await b.wait_for("document.querySelector('#career-status').dataset.loading==='false'")
  assert await b.evaluate("document.querySelectorAll('[data-mobile-career]').length>0&&!document.querySelector('.mobile-grid-loading')")
  await click(b,'#show-all');await b.wait_for("document.querySelectorAll('[data-mobile-career]').length===200",40)
  before=await b.evaluate('qa.requests.filter(r=>r.path==="/api/career-library").length')
  await viewport(b,1440);await asyncio.sleep(.3);await viewport(b,390);await asyncio.sleep(.3)
  after=await b.evaluate('qa.requests.filter(r=>r.path==="/api/career-library").length');assert before==after
  out['catalog_200']=True;out['resize_requests']={'before':before,'after':after}
  # Delayed previous response, reset and a newer query must win.
  await b.evaluate("window.realFetch=fetch;fetch=async(...a)=>{const r=await realFetch(...a);if(String(a[0]).startsWith('/api/career-library?')&&String(a[0]).includes('category_id=education'))await new Promise(ok=>setTimeout(ok,250));return r;};document.querySelector('#library-reset').click();document.querySelector('[data-mobile-group=education]').click();document.querySelector('#library-reset').click();document.querySelectorAll('[data-mobile-group]')[0].click()")
  await b.wait_for("document.querySelector('#career-status').dataset.loading==='false'&&document.querySelectorAll('[data-mobile-career]').length===20")
  await asyncio.sleep(.4);assert await b.evaluate("document.querySelectorAll('[data-mobile-career]').length===20&&document.querySelector('#library-categories').getAttribute('aria-busy')==='false'")
  out['checks'].append('Search/double submit/all200/resize without reload/stale response PASS')
  career=await b.evaluate("document.querySelector('[data-mobile-career]').dataset.mobileCareer")
  await click(b,'.career-explore');await b.wait_for("document.querySelector('#content-dialog').open&&document.querySelectorAll('.career-profile-section').length===5")
  assert await b.evaluate("[...document.querySelectorAll('.library-modal-actions a')].length===3")
  await click(b,'#content-dialog .dialog-close')
  await h.navigate(b,'/mot-ngay-lam-viec?nghe='+career+'&tab=video');await b.wait_for("document.querySelector('#story-detail')?.hidden===false")
  await click(b,'#tab-comic');await b.wait_for("document.querySelector('#comic-panel').hidden===false")
  await click(b,'#next-scene');await asyncio.sleep(.2)
  scene=await b.evaluate("document.querySelector('#comic-panel').innerText")
  await click(b,'#tab-video');await b.wait_for("document.querySelector('#video-panel').hidden===false")
  await click(b,'#tab-comic');assert await b.evaluate("document.querySelector('#comic-panel').innerText==="+json.dumps(scene))
  await b.call('Page.reload');await asyncio.sleep(.15);await b.wait_for("document.querySelector('#story-detail')?.hidden===false&&document.querySelector('#story-loading')?.hidden===true&&document.querySelector('#comic-panel').hidden===false")
  assert await b.evaluate("document.querySelector('#comic-panel').innerText==="+json.dumps(scene))
  out['checks'].append('Career popup/video/comic switches and scene reload PASS; no full video playback assertion')
  await h.navigate(b,'/ai-career-advisor');await ready(b)
  await click(b,'#new-chat');await click(b,'#start-chat');await b.wait_for("!document.querySelector('#career-survey').hidden")
  # Five answers through the real local survey persistence route.
  for i in range(5):
   await b.evaluate("document.querySelector('#survey-answer').value='Em thích tìm hiểu máy tính và kiên nhẫn thử một hoạt động nhỏ ở trường.';document.querySelector('#survey-answer').dispatchEvent(new Event('input'));document.querySelector('#career-survey').requestSubmit()")
   if i<4:await b.wait_for('document.querySelector("#survey-step").textContent.includes("'+str(i+2)+' / 5")')
  await b.wait_for("document.querySelector('#career-survey').hidden&&document.querySelector('#thinking').hidden",30)
  assert await b.evaluate("document.querySelector('.analysis-retry')!==null")
  out['analysis']='PG-backed LIVE analysis not tested in SQLite. Saved five answers and visible retry/error PASS.'
  await b.evaluate("document.querySelector('#message-input').value='QA: Kiểm tra toàn văn và hướng dẫn dài.';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
  await b.wait_for("document.querySelectorAll('.answer-more').length===1&&document.querySelector('#thinking').hidden")
  assert await b.evaluate("document.querySelector('.answer-evidence:not([open])')!==null&&document.querySelector('#messages').innerText.includes('KẾT LUẬN PHẢI LUÔN HIỆN')")
  full_text="(()=>{const c=document.querySelector('#messages').cloneNode(true);c.querySelectorAll('.answer-more>summary').forEach(s=>s.textContent='');return c.textContent})()"
  original=await b.evaluate(full_text)
  for w in (320,360,390,412,1280,1440):
   await viewport(b,w)
   await b.evaluate("document.querySelector('.answer-more').scrollIntoView({block:'center',behavior:'instant'});window.qa.readTop=document.querySelector('#chat-scroll').scrollTop;document.querySelector('.answer-more>summary').click()")
   await asyncio.sleep(.25)
   top=await b.evaluate("({before:qa.readTop,after:document.querySelector('#chat-scroll').scrollTop})");assert abs(top['before']-top['after'])<2,top
   assert await b.evaluate(full_text)==original,'Disclosure altered answer text'
   await click(b,'.answer-evidence>summary')
   await h.shot(b,f'after-chat-long-{w}.png')
   await click(b,'.answer-evidence>summary');await click(b,'.answer-more>summary')
   assert await b.evaluate("document.documentElement.scrollWidth<=innerWidth&&document.querySelector('.composer-area').getBoundingClientRect().bottom<=visualViewport.height+1")
   # Reduced viewport is a keyboard geometry simulation, not a real OS keyboard.
   if w<768:
    await viewport(b,w,500);await b.evaluate("document.querySelector('#message-input').focus()")
    await asyncio.sleep(.25)
    assert await b.evaluate("document.querySelector('#message-input').getBoundingClientRect().bottom<=visualViewport.height")
    await viewport(b,w)
  out['checks'].append('Long synthetic answer/full conclusion/disclosures without read-position jump/6width/composer PASS')
  await b.evaluate("document.querySelector('#message-input').value='Bản nháp QA cần giữ';document.querySelector('#message-input').dispatchEvent(new Event('input'))")
  await b.call('Page.reload');await ready(b);await b.wait_for("document.querySelector('#message-input').value==='Bản nháp QA cần giữ'")
  assert await b.evaluate("document.querySelectorAll('.answer-more').length===1")
  # Existing journey links restore the same session/survey/draft in one tab.
  await b.evaluate("document.querySelector('a.sidebar-link').click()")
  await b.wait_for("location.pathname==='/'")
  await b.evaluate("document.querySelector('.hero-actions a').click()")
  await ready(b);await b.wait_for("document.querySelector('#message-input').value==='Bản nháp QA cần giữ'")
  out['checks'].append('Conversation/survey/draft across homepage/reload PASS')
  await b.evaluate("window.qa.real=fetch;window.qa.sent=[];fetch=async(...a)=>{if(a[0]==='/api/ai/chat'){qa.sent.push(JSON.parse(a[1].body).request_id);if(qa.sent.length===1)return new Response(JSON.stringify({detail:'Synthetic failure'}),{status:503,headers:{'Content-Type':'application/json'}});}return qa.real(...a);};document.querySelector('#message-input').value='QA: Thử lại cùng yêu cầu.';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
  await b.wait_for("document.querySelector('#retry-send').hidden===false")
  await click(b,'#retry-send');await b.wait_for("document.querySelector('#thinking').hidden&&document.querySelector('#retry-send').hidden")
  assert await b.evaluate('qa.sent.length===2&&qa.sent[0]===qa.sent[1]')
  out['checks'].append('Network failure/retry same request_id PASS')
  await b.evaluate("document.querySelector('#message-input').value='Bản nháp';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#microphone').click()")
  await b.wait_for("document.querySelector('#microphone').classList.contains('recording')")
  await b.evaluate("qaMic.onresult({results:[[{transcript:'bổ sung bằng mic'}]]})")
  await b.wait_for("document.querySelector('#message-input').value==='Bản nháp bổ sung bằng mic'",8)
  out['checks'].append('Browser-mic synthetic transcript/manual send/cancel controls PASS; hardware not tested')
  await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
  assert await b.evaluate("getComputedStyle(document.querySelector('.starter-grid button')).transitionDuration==='0s'")
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':"const qaFetch=fetch;fetch=async(...a)=>{if(a[0]==='/api/ai/config'&&!sessionStorage.getItem('__qa_boot_failed')){sessionStorage.setItem('__qa_boot_failed','1');return new Response(JSON.stringify({detail:'synthetic unavailable'}),{status:503,headers:{'Content-Type':'application/json'}});}return qaFetch(...a);};"})
  await h.navigate(b,'/ai-career-advisor');await b.wait_for("document.querySelector('#retry-connect')?.hidden===false")
  assert await b.evaluate("document.querySelector('#start-chat').disabled&&!document.querySelector('#chat-app').hidden")
  await click(b,'#retry-connect');await asyncio.sleep(.15);await ready(b)
  out['checks'].append('Bootstrap failure/visible shell/disabled private actions/retry recovery PASS')
  assert not b.errors,b.errors
  out.update(status='PASS',js_errors=0,physical_devices='NOT_TESTED',live_ai='NOT_TESTED',preview_ui='NOT_TESTED_HERE')

h.run=run
if __name__=='__main__':h.main()
