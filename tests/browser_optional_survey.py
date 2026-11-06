"""Approved-demo UI regression, synthetic identity/model on loopback only."""
import asyncio,json,websockets,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import browser_bee_experience as h
from browser_smoke import Browser
from career_library import catalog
CAREER=catalog().careers[0]

async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}',max_size=24000000) as ws:
  b=Browser(ws)
  for m in ('Page.enable','Runtime.enable','Network.enable'):await b.call(m)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT})
  out['checks']=[];out['widths']={}
  for w in (360,390,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':1000,'deviceScaleFactor':1,'mobile':w<768})
   await b.call('Emulation.setTouchEmulationEnabled',{'enabled':w<768})
   await h.navigate(b,'/');await b.wait_for("document.querySelectorAll('[data-mobile-group]').length===12&&document.fonts.status==='loaded'")
   await b.evaluate("Promise.allSettled([...document.querySelectorAll('[data-mobile-group]')].flatMap(n=>n.getAnimations()).map(a=>a.finished))")
   order=await b.evaluate('[...document.querySelectorAll("[data-mobile-group]")].map(n=>n.dataset.mobileGroup)')
   for index in (0,5):
    await b.evaluate(f'document.querySelectorAll("[data-mobile-group]")[{index}].scrollIntoView({{block:"center",behavior:"instant"}});document.querySelectorAll("[data-mobile-group]")[{index}].focus()')
    if w<768:
     center=await b.evaluate(f'(()=>{{const r=document.querySelectorAll("[data-mobile-group]")[{index}].getBoundingClientRect();return{{x:r.x+r.width/2,y:r.y+r.height/2}}}})()')
     await asyncio.sleep(.15)
     center=await b.evaluate(f'(()=>{{const r=document.querySelectorAll("[data-mobile-group]")[{index}].getBoundingClientRect();return{{x:r.x+r.width/2,y:r.y+r.height/2}}}})()')
     assert await b.evaluate(f'Boolean(document.elementFromPoint({center["x"]},{center["y"]})?.closest("[data-mobile-group]"))'),center
     await b.evaluate("window.tapProbe=[];for(const type of ['pointerdown','pointerup','touchstart','touchend','click'])document.addEventListener(type,e=>tapProbe.push({type:e.type,tag:e.target.tagName,group:e.target.closest('[data-mobile-group]')?.dataset.mobileGroup,x:e.clientX,y:e.clientY}),{once:true,capture:true})")
     await b.call('Input.synthesizeTapGesture',{**center,'duration':120,'gestureSourceType':'touch'})
     await asyncio.sleep(.5)
     out['touch_probe']=await b.evaluate('({events:tapProbe,viewport:{x:visualViewport.offsetLeft,y:visualViewport.offsetTop,scale:visualViewport.scale}})')
     # Chrome157 headless emits no compatibility click even on an isolated plain
     # button (native-tap-diagnostic.json: touch=0, mouse=1). Do not call touch
     # activation PASS; check functional activation by pointer separately.
     out['touch_activation']='BLOCKED: synthetic touch has no compatibility click on plain control; physical device NOT TESTED'
     await b.call('Input.dispatchMouseEvent',{'type':'mousePressed',**center,'button':'left','clickCount':1})
     await b.call('Input.dispatchMouseEvent',{'type':'mouseReleased',**center,'button':'left','clickCount':1})
    else:
     await b.call('Input.dispatchKeyEvent',{'type':'keyDown','key':'Enter','code':'Enter','text':'\r','unmodifiedText':'\r','windowsVirtualKeyCode':13,'nativeVirtualKeyCode':13});await b.call('Input.dispatchKeyEvent',{'type':'keyUp','key':'Enter','code':'Enter','windowsVirtualKeyCode':13,'nativeVirtualKeyCode':13})
    await b.wait_for("document.querySelector('#career-status').dataset.loading==='false'&&document.querySelector('[data-mobile-back]')!==null")
    state=await b.evaluate('(()=>{const back=document.querySelector("[data-mobile-back]"),slot=back.parentElement;return{index:[...slot.parentElement.children].indexOf(slot),height:back.getBoundingClientRect().height,overflow:document.documentElement.scrollWidth>innerWidth}})()')
    assert state['index']==index and state['height']<(101 if w>760 else 90) and not state['overflow'],state
    if index==5:await h.shot(b,f'approved-product-back-sixth-{w}.png','#careers')
    await b.evaluate('document.querySelector("[data-mobile-back]").click()')
    await b.evaluate('new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
    assert await b.evaluate('[...document.querySelectorAll("[data-mobile-group]")].map(n=>n.dataset.mobileGroup).join(",")==='+json.dumps(','.join(order)))
   out['widths'][str(w)]=state
  out['checks'].append('12 real groups; selected slot0/5, back89/100px, order, four widths PASS')
  await h.navigate(b,'/ai-career-advisor');await b.wait_for("document.body.dataset.chatState==='ready'&&!document.querySelector('#skip-survey').disabled")
  await h.shot(b,'approved-product-choice-1440.png')
  await b.evaluate("document.querySelector('#skip-survey').click()")
  await b.wait_for("document.body.dataset.surveyStage==='chat'&&!document.querySelector('#message-input').disabled")
  assert await b.evaluate("!document.querySelector('.chat-header,.assistant-identity')&&document.querySelector('.chat-site-header .brand')!==null")
  # Editing is intentionally available before the authenticated session is ready.
  # Starting a server-backed survey still requires its enabled control.
  await b.wait_for("document.body.dataset.chatPhase==='idle'&&!document.querySelector('#open-survey').disabled")
  await b.evaluate("document.querySelector('#message-input').value='Bản nháp đang nhập';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#open-survey').click();document.querySelector('#survey-consent').checked=true;document.querySelector('#choose-survey').click()")
  await b.wait_for("document.body.dataset.surveyStage==='questions'&&!document.querySelector('#survey-next').disabled")
  for i in range(5):
   await b.evaluate(f'document.querySelectorAll("#survey-suggestions input")[{i%6}].click();document.querySelector("#survey-answer").value="Ý kiến riêng câu {i+1}";document.querySelector("#survey-answer").dispatchEvent(new Event("input"))')
   if i==1:
    await b.evaluate("document.querySelector('#survey-back').click()")
    assert await b.evaluate("document.querySelector('#survey-answer').value==='Ý kiến riêng câu 1'")
    await b.evaluate("document.querySelector('#career-survey').requestSubmit()")
    assert await b.evaluate("document.querySelector('#survey-answer').value==='Ý kiến riêng câu 2'")
   await b.evaluate("document.querySelector('#career-survey').requestSubmit()")
  await b.wait_for("document.body.dataset.surveyStage==='rating'")
  await b.evaluate("document.querySelector('#survey-stars button:nth-child(4)').click();document.querySelector('#survey-feedback').value='Góp ý tổng hợp kiểm thử';document.querySelector('#survey-feedback').dispatchEvent(new Event('input'))")
  await b.call('Page.reload');await asyncio.sleep(.2);await b.wait_for("document.body.dataset.surveyStage==='rating'")
  assert await b.evaluate("document.querySelector('#survey-feedback').value==='Góp ý tổng hợp kiểm thử'&&document.querySelector('#survey-stars button:nth-child(4)').getAttribute('aria-pressed')==='true'")
  await h.shot(b,'approved-product-rating-1440.png')
  await b.evaluate("document.querySelector('#rating-finish').click()")
  await b.wait_for("document.body.dataset.surveyStage==='chat'&&document.querySelector('#thinking').hidden&&!document.querySelector('#message-input').disabled",40)
  assert await b.evaluate("document.querySelector('#message-input').value==='Bản nháp đang nhập'")
  count=await b.evaluate('qa.requests.filter(r=>r.method==="POST"&&r.path==="/api/ai/sessions").length')
  await b.evaluate("document.querySelector('#new-chat').click();document.querySelectorAll('[data-prompt]')[0].click()")
  await b.wait_for("document.body.dataset.surveyStage==='chat'&&!document.querySelector('#message-input').disabled")
  assert await b.evaluate("document.querySelector('#survey-choice').hidden&&document.querySelector('#career-survey').hidden")
  out['checks'].append('Skip -> chat, survey later, all5 real choices/open opinions, Back/reload/rating/comments, no repeat survey PASS')
  # Exact real career handoff: no survey, no auto-send, one public detail fetch.
  await h.navigate(b,'/ai-career-advisor?mode=career_exploration&career_id='+CAREER.career_id)
  await b.wait_for("document.body.dataset.surveyStage==='chat'&&document.querySelector('#message-input').value.includes("+json.dumps(CAREER.name)+")&&!document.querySelector('#message-input').disabled",40)
  assert await b.evaluate("document.querySelector('#career-survey').hidden&&qa.requests.filter(r=>r.path==='/api/ai/chat').length===0")
  out['handoff']=await b.evaluate("({public_detail_calls:qa.requests.filter(r=>r.path==="+json.dumps('/api/career-library/'+CAREER.career_id)+").length,session_posts:qa.requests.filter(r=>r.path==='/api/ai/sessions'&&r.method==='POST').length,exploration_writes:qa.requests.filter(r=>r.path.endsWith('/exploration')).length})")
  await h.shot(b,'approved-product-career-chat-1440.png')
  assert out['handoff']['public_detail_calls']==1 and out['handoff']['exploration_writes']<=1,out['handoff']
  out['checks'].append('Existing Member career prompt, no survey gate/auto-send, one detail fetch and at most one required journey PUT PASS')
  assert not b.errors,b.errors
  out.update(status='PASS',js_errors=0,live_services='NOT_TESTED_IN_FIXTURE')
h.run=run
if __name__=='__main__':h.main()
