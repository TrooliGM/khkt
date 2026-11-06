"""Opening state safety: private history, config failure/reload and account change.
Runs only with the excluded loopback fixture, never real accounts/services.
"""
import asyncio,json,sys
import httpx,websockets
import browser_chat_opening as h
from browser_smoke import Browser
h.LABEL='races'

async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}',max_size=24000000) as ws:
  b=Browser(ws)
  for method in ('Runtime.enable','Page.enable','Network.enable'):await b.call(method)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT})
  seed=httpx.post(h.ORIGIN+'/__qa/opening/seed-member').json();owned=seed['first_id'];out['checks']=[]
  await h.navigate(b,'/ai-career-advisor?mode=career_discovery')
  await b.wait_for("openQA.history!==null&&window.beeChatOpening.report().marks.opening_done!==undefined")
  assert await b.evaluate("document.body.dataset.surveyStage==='choice'&&openQA.calls.filter(r=>r.kind==='create').length===0")
  await b.evaluate("document.querySelector('#skip-survey').click()")
  await b.wait_for("document.body.dataset.chatPhase==='idle'&&/conversation=/.test(location.search)")
  assert await b.evaluate("openQA.calls.filter(r=>r.kind==='create').length===1&&openQA.calls.filter(r=>r.kind==='chat').length===0")
  out['checks'].append('Fresh visit creates no conversation until optional Skip; one creation and zero chat requests after choice')
  await b.call('Emulation.setDeviceMetricsOverride',{'width':390,'height':900,'deviceScaleFactor':1,'mobile':True})
  await h.navigate(b,'/')
  setup="sessionStorage.setItem('__fixture_login','1');sessionStorage.setItem('laban.active-journey.v1',JSON.stringify({uid:'browser-user',id:"+json.dumps(owned)+",at:Date.now()}));sessionStorage.setItem('bee.survey-choice.v2.browser-user',JSON.stringify({skipped:true,at:Date.now()}));"
  await b.evaluate(setup)
  await h.navigate(b,'/ai-career-advisor?conversation='+owned)
  await b.wait_for("!document.querySelector('#message-input').disabled&&!document.querySelector('#message-form').hidden")
  assert await b.evaluate("!window.beeChatOpening.report().marks.auth_ready&&document.querySelectorAll('.history-open').length===0&&document.querySelector('#messages').childElementCount===0")
  await b.evaluate("document.querySelector('#message-input').value='QA member early draft';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
  await b.wait_for("window.beeChatOpening.report().marks.config_ready!==undefined")
  await b.evaluate("document.querySelector('#message-input').value='QA member draft while loading';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
  await b.wait_for("document.body.dataset.chatPhase==='idle'&&!document.querySelector('#send-message').disabled")
  assert await b.evaluate("document.querySelector('#message-input').value==='QA member draft while loading'&&openQA.calls.filter(r=>r.kind==='chat').length===0")
  await b.wait_for("openQA.history!==null&&document.querySelectorAll('.history-open').length>=3")
  report=await b.evaluate('window.beeChatOpening.report()')
  assert report['marks']['session_ready']<report['marks']['history_ready']
  assert 'QA member' not in json.dumps(report) and 'browser-user' not in json.dumps(report) and 'browser-fixture' not in json.dumps(report)
  out['checks'].append('Member history hidden before auth, input editable, no early send, later draft preserved, history independent, report redacted')
  await b.call('Emulation.setDeviceMetricsOverride',{'width':1440,'height':900,'deviceScaleFactor':1,'mobile':False})
  # A successful POST can finish after config fails. Reload must use its verified pointer.
  await h.navigate(b,'/');await b.evaluate("sessionStorage.clear();localStorage.clear();sessionStorage.setItem('__fixture_login','')")
  httpx.post(h.ORIGIN+'/__qa/opening/fail-config-once').raise_for_status()
  await h.navigate(b,'/ai-career-advisor?mode=career_discovery')
  await b.wait_for("!document.querySelector('#skip-survey').disabled")
  await b.evaluate("document.querySelector('#skip-survey').click()")
  await b.wait_for("window.beeChatOpening.report().marks.auth_ready!==undefined")
  await b.evaluate("document.querySelector('#message-input').value='QA retained after config failure';document.querySelector('#message-input').dispatchEvent(new Event('input'))")
  await b.wait_for("openQA.calls.some(r=>r.kind==='create'&&r.status===201&&r.complete)&&openQA.calls.some(r=>r.kind==='config'&&r.status===503)")
  await b.wait_for("Boolean(JSON.parse(sessionStorage.getItem('laban.active-journey.v1'))?.id)")
  await b.call('Page.reload')
  await b.wait_for("document.body?.dataset.chatPhase==='idle'&&/conversation=/.test(location.search)",35)
  assert await b.evaluate("document.querySelector('#message-input').value==='QA retained after config failure'&&openQA.calls.filter(r=>r.kind==='create').length===0&&openQA.calls.filter(r=>r.kind==='chat').length===0")
  out['checks'].append('Known successful creation survives config failure/reload, same owned session, no duplicate create, pending draft restored')
  # Real Back/Forward within the local browser, without sending a question.
  await b.evaluate("document.querySelector('.sidebar-brand a').click()")
  await b.wait_for("location.pathname==='/'&&document.readyState==='complete'")
  history=await b.call('Page.getNavigationHistory');previous=history['entries'][history['currentIndex']-1]['id']
  await b.call('Page.navigateToHistoryEntry',{'entryId':previous})
  await b.wait_for("location.pathname==='/ai-career-advisor'&&document.body.dataset.chatPhase==='idle'",35)
  assert await b.evaluate("document.querySelector('#message-input').value==='QA retained after config failure'")
  out['checks'].append('Back/Forward restores conversation and owner-scoped draft')
  # Switch identity while owned GET is pending: no late private UI adoption.
  await h.navigate(b,'/');await b.evaluate(setup)
  await h.navigate(b,'/ai-career-advisor?conversation='+owned)
  await b.wait_for("window.beeChatOpening.report().marks.config_ready!==undefined")
  await b.evaluate('window.__openingFixtureSignOut()')
  await b.wait_for("location.pathname==='/'&&location.search.includes('login=1')",35)
  assert await b.evaluate("!document.querySelector('.message-row')&&!document.querySelector('.history-open')")
  out['checks'].append('Identity change during initial GET clears private UI; late response is fenced')
  assert not b.errors;out.update(status='PASS',js_errors=0)

h.run=run
if __name__=='__main__':h.main()
