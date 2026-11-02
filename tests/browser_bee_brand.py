"""Six-width branding regression. Real career APIs; auth/chat fixtures ONLY on loopback.
No Firebase/DeepSeek requests, database/quota changes or video playback.
"""
import asyncio,ast,base64,json,subprocess,time,traceback
from pathlib import Path
from urllib.parse import urlsplit
import httpx,websockets
import browser_mobile_layout as fixture
R=Path(__file__).resolve().parents[1];A=R/'artifacts';O='http://127.0.0.1:8078'
TITLE='Bee | La Bàn Hướng Nghiệp';FULL='Bee – La Bàn Hướng Nghiệp'
LEGACY='Hội thoại đã lưu: La Bàn đã cùng em tìm hiểu nghề.'
fixture.SESSIONS[fixture.SID]['title']='Hội thoại La Bàn đã lưu'
fixture.SESSIONS[fixture.SID]['messages'].append({'role':'assistant','content':LEGACY,'request_id':'historic-brand'})
# Reuse the existing comprehensive Firebase stub without importing its test server.
tree=ast.parse((R/'tests/browser_fixture.py').read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='firebase_stub')
fixture.FIREBASE=next(n.value.args[0].value for n in fn.body if isinstance(n,ast.Return)).replace("uid:'browser-user'","uid:'mobile-test-member'")
report={'status':'RUNNING','environment':'Chrome desktop/mobile emulation; not physical devices','auth_chat':'loopback-only fixtures; no live providers','career_data':'real local catalog','widths':{}}
class Browser(fixture.Browser):
    async def fixture(self,p):
        request=p['request'];url=urlsplit(request['url'])
        assert url.hostname=='127.0.0.1','FIXTURES_ONLY_ON_LOOPBACK'
        if url.path=='/api/ai/guest/session' and request['method']=='GET':
            await self.call('Fetch.fulfillRequest',{'requestId':p['requestId'],'responseCode':200,'responseHeaders':[{'name':'Content-Type','value':'application/json'}],'body':base64.b64encode(b'{"user":null}').decode()})
        else:await super().fixture(p)
async def brand(b):
    assert await b.evaluate('document.title==='+json.dumps(TITLE))
    for query,value in [('meta[property="og:site_name"]',FULL),('meta[property="og:title"]',TITLE),('meta[name="twitter:title"]',TITLE)]:
        assert await b.evaluate('document.querySelector('+json.dumps(query)+').content==='+json.dumps(value))
    assert await b.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
    names=await b.evaluate("[...document.querySelectorAll('a.brand')].map(n=>({text:n.innerText,content:n.textContent,visibility:getComputedStyle(n).visibility}))")
    assert all(n['text'].replace('.','').strip()=='Bee' for n in names if n['visibility']!='hidden'),names
async def run(tab):
    groups=httpx.get(O+'/api/career-library/categories').json()['items'];assert len(groups)==12 and sum(g['count'] for g in groups)==200
    async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9303',max_size=20000000) as ws:
        b=Browser(ws)
        for m in ('Runtime.enable','Page.enable','Network.enable'):await b.call(m)
        await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
        await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':"if(location.hostname==='127.0.0.1'&&location.search.includes('bee_fixture_start')){sessionStorage.clear();history.replaceState(null,'','/')}"})
        await b.call('Fetch.enable',{'patterns':[{'urlPattern':O+p} for p in ('/assets/firebase-client.js*','/api/auth/*','/api/ai/*')]})
        for width in (320,360,390,412,1280,1440):
            checks={};report['widths'][str(width)]=checks
            await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':844 if width<=760 else 1000,'deviceScaleFactor':1,'mobile':width<=760})
            await b.call('Page.navigate',{'url':O+'/?bee_fixture_start=1'});await b.wait("document.querySelectorAll('[data-mobile-group]').length===12")
            await brand(b)
            assert await b.evaluate("document.querySelector('.about-copy').innerText.includes('Bee – La Bàn Hướng Nghiệp')&&document.querySelector('.about-visual').innerText.includes('Một chiếc la bàn nhỏ')")
            await b.click('[data-open-auth]');await b.wait("document.querySelector('#auth-dialog').open&&!document.querySelector('#auth-submit').disabled")
            assert await b.evaluate("document.querySelector('.auth-main .eyebrow').textContent==='BEE · KHKT 2027'")
            await b.click('#mode-register')
            assert await b.evaluate("document.querySelector('#auth-subtitle').innerText.includes('cùng Bee')&&document.querySelector('#auth-name').placeholder.includes('Bee AI')")
            assert await b.evaluate("document.querySelector('#auth-dialog').scrollWidth<=document.querySelector('#auth-dialog').clientWidth+1")
            # Registration and sign-out/email/Google exercise the unchanged client flows.
            await b.evaluate("document.querySelector('#auth-name').value='Bee QA';document.querySelector('#auth-email').value='test@example.com';document.querySelector('#auth-password').value='test-password';document.querySelector('#auth-confirm-password').value='test-password';document.querySelector('#auth-form').requestSubmit()")
            await b.wait("!document.querySelector('#auth-dialog').open&&document.querySelector('#account-label').textContent==='Tài khoản'")
            await b.click('[data-open-auth]');await b.wait("!document.querySelector('#auth-member').hidden")
            await b.click('#signout-button');await b.wait("!document.querySelector('#auth-submit').disabled&&!document.querySelector('#auth-form').hidden")
            await b.evaluate("document.querySelector('#auth-email').value='test@example.com';document.querySelector('#auth-password').value='test-password';document.querySelector('#auth-form').requestSubmit()")
            await b.wait("!document.querySelector('#auth-dialog').open&&document.querySelector('#account-label').textContent==='Tài khoản'")
            await b.click('[data-open-auth]');await b.wait("!document.querySelector('#auth-member').hidden");await b.click('#signout-button')
            await b.wait("!document.querySelector('#google-signin').disabled");await b.click('#google-signin')
            await b.wait("!document.querySelector('#auth-dialog').open&&document.querySelector('#account-label').textContent==='Tài khoản'")
            checks['registration_email_google_account_flows_fixture']='PASS'
            await brand(b);checks['home_footer_generic_compass_metadata']='PASS'
            await b.click('[data-mobile-group]');await b.wait("document.querySelectorAll('[data-mobile-career]').length===20")
            await b.click('.career-explore');await b.wait("document.querySelector('#content-dialog').open&&document.querySelectorAll('.career-profile-section').length===5")
            assert await b.evaluate("document.querySelector('#dialog-title').textContent==='Lập trình viên'&&document.querySelector('#content-dialog').scrollWidth<=document.querySelector('#content-dialog').clientWidth+1")
            if width in (390,1440):await b.shot(f'bee-popup-{width}.png')
            await b.click('#content-dialog .dialog-close');await b.wait("!document.querySelector('#content-dialog').open")
            if width in (390,1440):
                await b.evaluate("document.querySelector('#library-categories').scrollIntoView({behavior:'instant'});window.scrollBy(0,-130)");await b.shot(f'bee-careers-{width}.png')
            checks['navbar_career_groups_full_popup']='PASS'
            await b.call('Page.navigate',{'url':O+'/mot-ngay-lam-viec'});await b.wait("document.querySelectorAll('[data-mobile-group]').length===12")
            await brand(b);await b.click('[data-mobile-group]');await b.wait("document.querySelectorAll('.mobile-video-cover').length===20")
            await b.click('.mobile-comic-link');await b.wait("document.querySelector('#tab-comic')?.getAttribute('aria-selected')==='true'&&document.querySelector('#story-detail').hidden===false")
            await brand(b)
            assert await b.evaluate("document.querySelector('#story-note').textContent.includes('do Bee biên soạn')&&!document.querySelector('#story-note').textContent.includes('do La Bàn biên soạn')")
            await b.click('#next-scene');await b.click('#tab-video')
            assert await b.evaluate("document.querySelector('#tab-video').getAttribute('aria-selected')==='true'&&document.querySelector('#video-thumbnail').getAttribute('src').startsWith('https://')&&!document.querySelector('#youtube-host iframe')")
            await b.evaluate('history.back()');await b.wait("document.querySelectorAll('.mobile-video-cover').length===20&&!document.querySelector('#story-library').hidden")
            checks['stories_video_tabs_attribution_history_metadata']='PASS'
            await b.call('Page.navigate',{'url':O+'/ai-career-advisor'});await b.wait("document.querySelector('#chat-app')?.hidden===false")
            assert await b.evaluate("document.querySelector('#welcome .eyebrow').textContent==='CHÀO BẠN, MÌNH LÀ BEE AI'")
            checks['empty_chat_welcome_bee_ai']='PASS'
            await b.call('Page.navigate',{'url':O+'/ai-career-advisor?conversation='+fixture.SID});await b.wait("document.querySelector('#chat-app')?.hidden===false&&document.querySelector('.answer-more')")
            await brand(b)
            assert await b.evaluate("document.querySelector('.assistant-identity h1').innerText==='Bee AI'")
            assert await b.evaluate('document.querySelector("#messages").textContent.includes('+json.dumps(LEGACY)+')')
            assert await b.evaluate("document.querySelector('#history-list').textContent.includes('Hội thoại La Bàn đã lưu')")
            await b.evaluate("document.querySelector('#message-input').value='Nháp Bee kiểm thử';document.querySelector('#message-input').dispatchEvent(new Event('input'))")
            await b.call('Page.reload');await b.wait("document.querySelector('#message-input')?.value==='Nháp Bee kiểm thử'")
            assert await b.evaluate("[...Object.keys(sessionStorage)].some(k=>k.startsWith('laban.draft.'))&&![...Object.keys(sessionStorage)].some(k=>k.startsWith('bee.draft.'))")
            await b.click('.answer-more summary');await b.click('.answer-more summary')
            await b.evaluate("document.querySelector('#message-input').value='Tin mới kiểm thử';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
            await b.wait("document.querySelector('#messages').textContent.includes('Phản hồi ngắn dành riêng cho kiểm thử.')&&document.querySelector('#thinking').hidden")
            assert await b.evaluate('document.querySelector("#messages").textContent.includes('+json.dumps(LEGACY)+')')
            await brand(b);checks['bee_ai_history_content_draft_reload_send_fixture']='PASS'
            if width in (390,1440):await b.shot(f'bee-chat-{width}.png')
            # Guest number remains the API fixture's real contract values, not hardcoded branding copy.
            fixture.GUEST_ROLE=True
            await b.call('Page.reload');await b.wait("document.querySelector('#guest-quota-text')?.textContent.includes('5/8')")
            assert await b.evaluate("document.querySelector('.assistant-identity h1').innerText==='Bee AI'&&document.querySelector('#account-caption').textContent==='Khám phá cùng Bee'")
            fixture.GUEST_ROLE=False;checks['guest_api_8_limit_not_reset_fixture']='PASS'
            await brand(b)
        assert not b.errors;report.update(status='PASS',js_errors=0)
def main():
    p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9303','--remote-allow-origins=http://localhost:9303','--user-data-dir='+str(Path('C:/Users/Administrator/AppData/Local/Temp')/('bee-brand-qa-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(100):
            try:
                tabs=[t for t in httpx.get('http://localhost:9303/json',timeout=1).json() if t['type']=='page']
                if tabs:break
            except Exception:pass
            time.sleep(.1)
        asyncio.run(run(tabs[0]))
    except Exception as e:report.update(status='FAIL',frames=[{'file':Path(f.filename).name,'line':f.lineno} for f in traceback.extract_tb(e.__traceback__)],reason=str(e)[:450])
    finally:p.terminate();p.wait(timeout=10);(A/'bee-brand-browser-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=True));raise SystemExit(0 if report['status']=='PASS' else 1)
if __name__=='__main__':main()
