"""Guest/Member fresh/existing cases using real local PG and synthetic Firebase/model."""
import asyncio,json,websockets
import browser_bee_experience as h
import browser_optional_survey as smoke
from browser_smoke import Browser
from career_library import catalog
C1,C2=catalog().careers[:2]

async def run(tab,out):
 await smoke.run(tab,out)
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}',max_size=26000000) as ws:
  b=Browser(ws)
  for m in ('Page.enable','Runtime.enable','Network.enable'):await b.call(m)
  names={C1.career_id:C1.name,C2.career_id:C2.name}
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT+"\nwindow.qaEntry={prompt_ready_ms:null};const qaNames="+json.dumps(names)+";const qaCareer=new URL(location.href).searchParams.get('career_id');const qaTimer=setInterval(()=>{const input=document.querySelector('#message-input'),name=qaNames[qaCareer];if(input&&name&&!input.disabled&&input.value.includes(name)&&qaEntry.prompt_ready_ms===null){qaEntry.prompt_ready_ms=performance.now();clearInterval(qaTimer);}},25);setTimeout(()=>clearInterval(qaTimer),20000);"})
  await b.call('Emulation.setDeviceMetricsOverride',{'width':390,'height':1000,'deviceScaleFactor':1,'mobile':True})
  out['matrix']={}
  async def entry(label,career,extra):
   await h.navigate(b,'/ai-career-advisor?mode=career_exploration&career_id='+career.career_id+extra)
   await b.wait_for("document.body.dataset.surveyStage==='chat'&&!document.querySelector('#message-input').disabled&&document.querySelector('#message-input').value.includes("+json.dumps(career.name)+")",50)
   await b.wait_for('qaEntry.prompt_ready_ms!==null')
   # Drafts are editable before the owned session finishes initialization.
   # Server-backed survey/send interactions still wait for readiness.
   await b.wait_for("document.body.dataset.chatPhase==='idle'&&!document.querySelector('#open-survey').disabled")
   result=await b.evaluate("({prompt_ready_ms:qaEntry.prompt_ready_ms,requests:qa.requests,quota:document.querySelector('#guest-quota-text').textContent,survey_hidden:document.querySelector('#career-survey').hidden,posts:qa.requests.filter(r=>r.path==='/api/ai/sessions'&&r.method==='POST').length,detail_calls:qa.requests.filter(r=>r.path==="+json.dumps('/api/career-library/'+career.career_id)+").length,journey_puts:qa.requests.filter(r=>r.path.endsWith('/exploration')).length,auto_sends:qa.requests.filter(r=>r.path==='/api/ai/chat').length})")
   assert result['survey_hidden'] and result['auto_sends']==0 and result['detail_calls']==1,result
   out['matrix'][label]=result
   await h.shot(b,'approved-'+label+'.png')
  async def send_once():
   await b.evaluate("document.querySelector('#message-input').value='QA: một câu hỏi tổng hợp để kiểm tra hội thoại.';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
   await b.wait_for("qa.requests.some(r=>r.path==='/api/ai/chat')&&document.querySelector('#thinking').hidden&&!document.querySelector('#message-input').disabled",40)
   assert await b.evaluate("document.querySelectorAll('.message-row.user').length===1")
  await entry('guest-new',C1,'&fixture_no_firebase=1')
  assert out['matrix']['guest-new']['posts']==1 and out['matrix']['guest-new']['journey_puts']==0
  await send_once()
  await b.evaluate("document.querySelector('#message-input').value='Bản nháp riêng Guest';document.querySelector('#message-input').dispatchEvent(new Event('input'))")
  await entry('guest-existing',C2,'&fixture_no_firebase=1')
  assert out['matrix']['guest-existing']['posts']==0 and '7/8' in out['matrix']['guest-existing']['quota']
  await b.evaluate("document.querySelector('#restore-previous-draft').click()")
  assert await b.evaluate("document.querySelector('#message-input').value==='Bản nháp riêng Guest'")
  await b.call('Page.reload');await asyncio.sleep(.2);await b.wait_for("document.querySelector('#message-input').value==='Bản nháp riêng Guest'&&!document.querySelector('#message-input').disabled")
  await entry('member-new',C1,'&qa_member=fresh')
  assert out['matrix']['member-new']['posts']==1 and out['matrix']['member-new']['journey_puts']==0
  assert await b.evaluate("!document.querySelector('#message-input').value.includes('Bản nháp riêng Guest')")
  await send_once()
  await entry('member-existing',C2,'&qa_member=fresh')
  assert out['matrix']['member-existing']['posts']==0
  out['checks'].append('Guest/Member fresh/existing handoff matrix PASS; no survey gate/auto-send/account crossover, existing sessions reused')
  # Four-size visual comparison of every survey stage, on this user's existing chat.
  await b.evaluate("document.querySelector('#open-survey').click()")
  for w in (360,390,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':1000,'deviceScaleFactor':1,'mobile':w<768})
   assert await b.evaluate("(()=>{const a=document.querySelector('.bee-survey-visual').getBoundingClientRect(),c=document.querySelector('.compass-shadow').getBoundingClientRect(),f=document.querySelector('.bee-choice-foot').getBoundingClientRect();return c.top>=a.top&&c.bottom<=a.bottom&&f.bottom<=a.bottom&&document.querySelector('#chat-main').scrollWidth<=document.querySelector('#chat-main').clientWidth})()")
   await h.shot(b,f'approved-product-choice-{w}.png')
  await b.evaluate("document.querySelector('#survey-consent').checked=true;document.querySelector('#choose-survey').click()")
  await b.wait_for("document.body.dataset.surveyStage==='questions'&&!document.querySelector('#survey-next').disabled")
  await b.evaluate("document.querySelector('#survey-suggestions input').click();document.querySelector('#survey-answer').value='Bản nháp khảo sát đang tạm dừng';document.querySelector('#survey-answer').dispatchEvent(new Event('input'));document.querySelector('#skip-during-survey').click()")
  await b.wait_for("document.body.dataset.surveyStage==='chat'&&!document.querySelector('#message-input').disabled")
  await b.call('Page.reload');await asyncio.sleep(.2)
  await b.wait_for("document.body.dataset.surveyStage==='chat'&&!document.querySelector('#message-input').disabled")
  await b.wait_for("document.body.dataset.chatPhase==='idle'&&!document.querySelector('#open-survey').disabled")
  await b.evaluate("document.querySelector('#open-survey').click();document.querySelector('#survey-consent').checked=true;document.querySelector('#choose-survey').click()")
  await b.wait_for("document.body.dataset.surveyStage==='questions'&&!document.querySelector('#survey-next').disabled")
  assert await b.evaluate("document.querySelector('#survey-answer').value==='Bản nháp khảo sát đang tạm dừng'&&document.querySelector('#survey-suggestions input').checked")
  out['checks'].append('Pause incomplete survey -> chat -> reload -> resume preserves selected choice/open draft PASS')
  for w in (360,390,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':1000,'deviceScaleFactor':1,'mobile':w<768})
   assert await b.evaluate("document.querySelectorAll('#survey-suggestions input').length===6&&document.querySelector('#chat-main').scrollWidth<=document.querySelector('#chat-main').clientWidth")
   await h.shot(b,f'approved-product-survey-{w}.png')
  for i in range(5):await b.evaluate("document.querySelector('#survey-suggestions input').click();document.querySelector('#survey-answer').value='Ý kiến tổng hợp, không có dữ liệu học sinh thật.';document.querySelector('#survey-answer').dispatchEvent(new Event('input'));document.querySelector('#career-survey').requestSubmit()")
  await b.wait_for("document.body.dataset.surveyStage==='rating'")
  for w in (360,390,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':1000,'deviceScaleFactor':1,'mobile':w<768})
   await h.shot(b,f'approved-product-rating-{w}.png')
  await b.evaluate("document.querySelector('#rating-finish').click()")
  await b.wait_for("document.body.dataset.surveyStage==='chat'&&document.querySelector('#thinking').hidden&&!document.querySelector('#message-input').disabled",40)
  for w in (360,390,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':1000,'deviceScaleFactor':1,'mobile':w<768})
   assert await b.evaluate("document.querySelector('#chat-main').scrollWidth<=document.querySelector('#chat-main').clientWidth&&document.querySelector('.composer-area').getBoundingClientRect().bottom<=visualViewport.height+1&&!document.querySelector('.chat-header')")
   await h.shot(b,f'approved-product-chat-{w}.png')
  out['analysis_fixture']=await b.evaluate("fetch('/__qa/optional-survey').then(r=>r.json())")
  assert out['analysis_fixture']['analysis']==2,out['analysis_fixture']
  await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
  assert await b.evaluate("getComputedStyle(document.querySelector('.compass-shadow')).animationName==='none'")
  assert not b.errors,b.errors
  out.update(status='PASS',js_errors=0,environment='Real disposable local PostgreSQL, synthetic Firebase/model, Chrome157 viewport emulation; NOT Neon/DeepSeek LIVE or physical devices',research='Awaiting separate schema/consent/manager approval; no public read/export route')
h.run=run
