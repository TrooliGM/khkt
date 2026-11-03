"""VTV/home + segmented tabs: real local APIs and YouTube, no auth/AI fixtures.
UI uses Chrome emulation, not physical phones. Only these three videos are played.
"""
import asyncio,base64,json,os,subprocess,sys,time,traceback
from pathlib import Path
import httpx,websockets
from browser_smoke import Browser as BaseBrowser
R=Path(__file__).resolve().parents[1];A=R/'artifacts';A.mkdir(exist_ok=True)
O=os.environ.get('BEE_UI_TEST_ORIGIN','http://127.0.0.1:8078').rstrip('/')
report={'status':'RUNNING','origin':O,'environment':'Chrome desktop/mobile viewport emulation; not physical phones','fixtures':False,'widths':{},'playback':{},'ai_auth_database':'Not exercised; no website data writes','revision':'Large Hero posters; source/player unchanged from ea8d53c'}
class Browser(BaseBrowser):
    async def wait_for(self,expression,timeout=25):return await super().wait_for('Boolean('+expression+')',timeout)
    async def click(self,selector):await self.call('Runtime.evaluate',{'expression':'document.querySelector('+json.dumps(selector)+').click()','userGesture':True})
    async def key(self,key,code=None):
        for kind in ('keyDown','keyUp'):await self.call('Input.dispatchKeyEvent',{'type':kind,'key':key,'code':code or key})
async def run(tab):
    async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9307',max_size=20000000) as ws:
        b=Browser(ws)
        for name in ('Runtime.enable','Page.enable','Network.enable'):await b.call(name)
        await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
        for width in (() if '--playback-only' in sys.argv else map(int,os.environ.get('BEE_UI_TEST_WIDTHS','320,360,390,412,1280,1440').split(','))):
            checks={};report['widths'][str(width)]=checks
            await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':900,'deviceScaleFactor':1,'mobile':width<=760})
            await b.call('Emulation.setTouchEmulationEnabled',{'enabled':width<=760})
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
            await b.call('Page.navigate',{'url':O+'/'});await b.wait_for("document.querySelectorAll('.home-vtv-card').length===3")
            await b.wait_for("document.fonts.status==='loaded'&&[...document.querySelectorAll('.hero-vtv-thumb img')].every(n=>n.naturalWidth>0)")
            assert await b.evaluate("document.querySelectorAll('.hero-art .hero-vtv-card').length===3&&document.querySelectorAll('.hero-art [data-career]').length===0")
            assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-card')].map(n=>n.dataset.homeVtvId).join(',')==='STMVMqsehH8,S2jMYvxqau4,N43JWY1-4BU'")
            assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-card')].map(n=>getComputedStyle(n).rotate).join(',')==='-5deg,4deg,-3deg'")
            await b.wait_for("[...document.querySelectorAll('.hero-vtv-slot')].every(n=>getComputedStyle(n).opacity==='1')")
            geometry=await b.evaluate("[...document.querySelectorAll('.hero-vtv-card')].map(n=>{const slot=n.closest('.hero-vtv-slot')||n;return{x:slot.offsetLeft,y:slot.offsetTop,w:n.offsetWidth,h:n.offsetHeight}})")
            before=([{'x':10,'y':49,'w':203,'h':63},{'x':width-40-10-204,'y':263,'w':204,'h':63},{'x':12,'y':348,'w':176,'h':63}] if width<=760 else [{'x':12,'y':74,'w':247,'h':73},{'x':298 if width==1280 else 336,'y':185,'w':248,'h':73},{'x':24,'y':362,'w':217,'h':73}])
            assert all(new['w']*new['h']>old['w']*old['h']*2 for new,old in zip(geometry,before))
            checks.update(before_card_boxes=before,after_card_boxes=geometry,hero_height=await b.evaluate("document.querySelector('.hero-art').offsetHeight"))
            assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-thumb')].every(n=>n.clientWidth>=158&&n.clientHeight>=88)")
            assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-thumb > svg')].every(n=>n.clientWidth>=44&&n.clientHeight>=44)")
            assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-title')].every(n=>parseFloat(getComputedStyle(n).fontSize)>=14&&n.scrollHeight<=n.clientHeight+1&&n.clientHeight<=2*parseFloat(getComputedStyle(n).lineHeight)+1&&getComputedStyle(n).wordBreak==='normal')")
            checks['thumbnails']=await b.evaluate("[...document.querySelectorAll('.hero-vtv-thumb')].map(n=>({width:n.clientWidth,height:n.clientHeight,url:n.querySelector('img').src}))")
            checks['visible_titles']=await b.evaluate("[...document.querySelectorAll('.hero-vtv-title')].map(n=>n.textContent)")
            assert await b.evaluate("[...document.querySelectorAll('.hero-vtv-thumb')].every(n=>Math.abs(n.clientWidth/n.clientHeight-16/9)<.04)")
            assert await b.evaluate("document.querySelector('.hero-vtv-card.card-code').tagName==='A'&&document.querySelector('.hero-vtv-card.card-code').href==='https://www.youtube.com/watch?v=STMVMqsehH8'&&document.querySelector('.home-vtv-watch').tagName==='A'")
            await b.evaluate("document.querySelector('.hero-art').scrollIntoView({behavior:'instant',block:'center'})")
            clear="(()=>{const cards=[...document.querySelectorAll('.hero-vtv-card')].map(n=>n.getBoundingClientRect()),h=document.querySelector('.hero-art').getBoundingClientRect(),decor=[...document.querySelectorAll('.journey-map g[transform]>rect,.journey-map g[transform=\"translate(106 377)\"] circle,.hero-art .orbit-label,.hero-art .art-caption')].map(n=>n.getBoundingClientRect());const separate=(a,b)=>a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top;return cards.every(r=>r.left>=h.left&&r.right<=h.right&&r.top>=h.top&&r.bottom<=h.bottom)&&cards.every((a,i)=>cards.slice(i+1).every(b=>separate(a,b)))&&cards.every(a=>decor.every(d=>separate(a,d)))})()"
            checks['visual_bounds']=await b.evaluate("(()=>{const box=n=>{const r=n.getBoundingClientRect(),h=document.querySelector('.hero-art').getBoundingClientRect();return{x:Math.round(r.x-h.x),y:Math.round(r.y-h.y),w:Math.round(r.width),h:Math.round(r.height)}};return{cards:[...document.querySelectorAll('.hero-vtv-card')].map(box),compass:box(document.querySelector('.journey-map g[transform]>rect')),badge:box(document.querySelector('.journey-map g[transform=\"translate(106 377)\"] circle')),orbit:box(document.querySelector('.orbit-label'))}})()")
            if not await b.evaluate(clear):await b.screenshot(f'vtv-hero-layout-failure-{width}.png')
            assert await b.evaluate(clear),'Card/compass/decoration overlap or Hero overflow'
            if width in (390,1440):
                clip=await b.evaluate("(()=>{const phone=innerWidth<768,r=document.querySelector(phone?'.hero-art':'.hero').getBoundingClientRect();return{x:0,y:phone?Math.max(0,scrollY+r.top-16):0,width:innerWidth,height:phone?r.height+32:scrollY+r.bottom+16,scale:1}})()")
                shot=await b.call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':clip})
                (A/f'vtv-hero-large-{width}.png').write_bytes(base64.b64decode(shot['data']))
            checks['hero_replaced_real_thumbnails_angles_positions_compass_clear_source_link']='PASS'
            for index,angle in enumerate(('-5deg','4deg','-3deg')):
                selector=f'.hero-vtv-card[data-home-vtv-id="{("STMVMqsehH8","S2jMYvxqau4","N43JWY1-4BU")[index]}"]'
                await b.evaluate('document.querySelector('+json.dumps(selector)+').scrollIntoView({behavior:"instant",block:"center"})')
                point=await b.evaluate('(()=>{const r=document.querySelector('+json.dumps(selector)+').getBoundingClientRect();return{x:r.x+r.width/2,y:r.y+r.height/2}})()')
                if width<=760:
                    for _ in range(3):
                        await b.call('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point]});await asyncio.sleep(.2)
                        assert await b.evaluate('(()=>{const n=document.querySelector('+json.dumps(selector)+');return n.hasAttribute("data-laban-pressed")&&getComputedStyle(n).rotate==='+json.dumps(angle)+'})()')
                        assert await b.evaluate(clear)
                        await b.call('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]})
                else:
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved',**point});await asyncio.sleep(.22)
                    assert await b.evaluate('(()=>{const s=getComputedStyle(document.querySelector('+json.dumps(selector)+'));return s.rotate==="0deg"&&s.translate==="0px -4px"})()')
                    assert await b.evaluate(clear)
                    await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
                await b.key('Tab');await b.evaluate('document.querySelector('+json.dumps(selector)+').focus()');await asyncio.sleep(.22)
                assert await b.evaluate('(()=>{const n=document.querySelector('+json.dumps(selector)+'),s=getComputedStyle(n);return n.matches(":focus-visible")&&parseFloat(s.outlineWidth)>=3&&s.rotate==="0deg"})()')
                assert await b.evaluate(clear)
                await b.evaluate('document.activeElement.blur()');await asyncio.sleep(.22)
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
            await b.evaluate("document.querySelector('.card-design').focus()")
            assert await b.evaluate("getComputedStyle(document.querySelector('.card-design')).rotate==='4deg'&&getComputedStyle(document.querySelector('.card-design')).translate==='none'")
            await b.evaluate('document.activeElement.blur()');await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
            checks['converted_hero_hover_touch_keyboard_rapid_reduced_motion']='PASS'
            assert await b.evaluate("document.querySelector('#home-vtv-heading').textContent==='Khám phá nghề nghiệp qua video VTV'")
            assert await b.evaluate("!document.querySelector('iframe')&&!document.querySelector('script[src*=iframe_api]')")
            boxes=await b.evaluate("[...document.querySelectorAll('.home-vtv-card')].map(n=>{const r=n.getBoundingClientRect();return{x:r.x,y:r.y,width:r.width,height:r.height}})")
            assert (len({round(x['y']) for x in boxes})==1) if width>760 else len({round(x['x']) for x in boxes})==1
            assert max(x['height'] for x in boxes)-min(x['height'] for x in boxes)<2 if width>760 else True
            await b.evaluate("document.querySelector('#vtv-videos').scrollIntoView({behavior:'instant'})")
            for i in range(3):
                await b.evaluate(f"document.querySelectorAll('.home-vtv-cover')[{i}].scrollIntoView({{behavior:'instant',block:'center'}})")
                await b.wait_for(f"document.querySelectorAll('.home-vtv-cover img')[{i}].naturalWidth>0")
            assert await b.evaluate("[...document.querySelectorAll('.home-vtv-cover')].every(n=>Math.abs(n.clientWidth/n.clientHeight-16/9)<.04)&&[...document.querySelectorAll('.home-vtv-watch')].every(n=>n.getBoundingClientRect().height>=44)")
            assert await b.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            if width in (390,1440) and '--hero-only' not in sys.argv:
                await b.evaluate("document.querySelector('#vtv-videos').scrollIntoView({behavior:'instant'})");await b.screenshot(f'vtv-home-{width}.png')
            checks['three_cards_responsive_real_thumbnails_no_eager_iframes']='PASS'
            if '--hero-only' in sys.argv:continue
            await b.call('Page.navigate',{'url':O+'/mot-ngay-lam-viec?nghe=lap-trinh&tab=comic'})
            await b.wait_for("!document.querySelector('#story-detail').hidden&&document.querySelector('#scene-art svg')")
            assert await b.evaluate("(()=>{const a=document.querySelector('#tab-video').getBoundingClientRect(),b=document.querySelector('#tab-comic').getBoundingClientRect();return Math.abs(a.top-b.top)<1&&Math.abs(a.height-b.height)<1&&a.height>=44&&b.width>=44})()")
            assert await b.evaluate("getComputedStyle(document.querySelector('#tab-comic')).backgroundColor==='rgb(32, 60, 54)'&&getComputedStyle(document.querySelector('#tab-comic')).color==='rgb(246, 245, 238)'")
            assert await b.evaluate("getComputedStyle(document.querySelector('#tab-video')).borderTopWidth==='0px'&&parseFloat(getComputedStyle(document.querySelector('#tab-video')).borderRadius)>=10")
            await b.click('#next-scene');await b.wait_for("document.querySelectorAll('#decision-choices button').length===2")
            await b.click('#decision-choices button');feedback=await b.evaluate("document.querySelector('#decision-feedback').textContent")
            await b.evaluate("document.querySelector('#tab-comic').focus()");await b.key('ArrowLeft')
            assert await b.evaluate("document.activeElement.id==='tab-video'&&document.querySelector('#tab-video').getAttribute('aria-selected')==='true'&&!document.querySelector('#video-panel').hidden&&document.querySelector('#comic-panel').hidden")
            await b.key('End')
            assert await b.evaluate('document.querySelector("#decision-feedback").textContent==='+json.dumps(feedback))
            assert await b.evaluate("document.querySelector('#reading-progress').value===2&&!!document.querySelector('#decision-choices [aria-pressed=true]')")
            # Rapid changes remain synchronous; there is no delayed animation callback changing the final state.
            await b.evaluate("for(let i=0;i<8;i++){document.querySelector('#tab-video').click();document.querySelector('#tab-comic').click()}")
            assert await b.evaluate("document.querySelector('#tab-comic').getAttribute('aria-selected')==='true'&&!document.querySelector('#comic-panel').hidden&&!document.querySelector('#youtube-host iframe')")
            assert await b.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            if width in (390,1440):
                await b.evaluate("document.querySelector('.story-tabs').scrollIntoView({behavior:'instant',block:'center'})");await b.screenshot(f'story-tabs-{width}.png')
            await b.call('Page.reload');await b.wait_for("document.querySelector('#reading-progress')?.value===2&&document.querySelector('#decision-choices [aria-pressed=true]')")
            assert await b.evaluate('document.querySelector("#decision-feedback").textContent==='+json.dumps(feedback))
            await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'reduce'}]})
            assert await b.evaluate("getComputedStyle(document.querySelector('#tab-comic')).transitionDuration.split(',').every(x=>parseFloat(x)===0)")
            await b.call('Emulation.setEmulatedMedia',{'features':[]})
            await b.click('.story-breadcrumb [data-library]');await b.wait_for("document.querySelectorAll('#story-grid [data-mobile-group]').length===12")
            await b.evaluate('history.back()');await b.wait_for("!document.querySelector('#story-detail').hidden")
            await b.evaluate('history.forward()');await b.wait_for("!document.querySelector('#story-library').hidden")
            checks['segmented_tabs_keyboard_rapid_state_reload_history_reduced_motion']='PASS'
        await b.call('Emulation.setDeviceMetricsOverride',{'width':1280,'height':1000,'deviceScaleFactor':1,'mobile':False})
        await b.call('Emulation.setTouchEmulationEnabled',{'enabled':False})
        await b.call('Page.navigate',{'url':O+'/'});await b.wait_for("document.querySelectorAll('.home-vtv-watch').length===3")
        videos=await b.evaluate("(async()=>{const m=await import('/assets/home-vtv-videos.js');return m.homeVtvVideos})()")
        for i,video in enumerate(videos):
            if '--layout-only' in sys.argv:break
            if '--existing-only' in sys.argv and i==0:continue
            vid=video['youtube_video_id'];item={'url':video['youtube_url'],'expected_id':vid,'source_label':video['source_label'],'channel_name':video['channel_name']};report['playback'][vid]=item
            if not video['embeddable']:
                assert await b.evaluate("document.querySelector('.hero-vtv-card.card-code').href==="+json.dumps(video['youtube_url']))
                item.update(status='SOURCE_LINK_PASS',embed='BLOCKED_BY_PUBLISHER_NOT_RETRIED',iframe_created=False)
                continue
            selector=f'.hero-vtv-card[data-home-vtv-id="{vid}"]'
            await b.evaluate('document.querySelector('+json.dumps(selector)+').scrollIntoView({block:"center",behavior:"instant"})')
            await b.call('Runtime.evaluate',{'expression':'document.querySelector('+json.dumps(selector)+').focus();document.querySelector('+json.dumps(selector)+').click()','userGesture':True})
            await b.wait_for("document.querySelector('#home-vtv-dialog').open&&document.querySelector('#home-vtv-host iframe')",35)
            await b.wait_for("(()=>{const f=document.querySelector('#home-vtv-host iframe'),p=window.YT?.get?.(f?.id);return p&&typeof p.getPlayerState==='function'})()",35)
            expr="window.YT.get(document.querySelector('#home-vtv-host iframe').id)"
            await b.call('Runtime.evaluate',{'expression':expr+'.playVideo()','userGesture':True})
            try:
                await b.wait_for('('+expr+'.getPlayerState()===1&&'+expr+'.getCurrentTime()>1)||!document.querySelector("#home-vtv-failure").hidden',35)
                assert await b.evaluate('document.querySelector("#home-vtv-failure").hidden'),'EMBED_PLAYER_ERROR'
                state=await b.evaluate('(()=>{const p='+expr+';return{id:p.getVideoData().video_id,state:p.getPlayerState(),time:p.getCurrentTime(),duration:p.getDuration()}})()')
                assert state['id']==vid and state['state']==1
                await asyncio.sleep(1.5);clock=await b.evaluate(expr+'.getCurrentTime()');assert clock>state['time']+.4
                item.update(status='PASS',live_state=state['state'],actual_id=state['id'],clock_from=state['time'],clock_to=clock,duration=state['duration'])
                await b.screenshot(f'vtv-playback-{vid}.png')
                await b.evaluate(expr+'.seekTo(20,true)');await b.wait_for(expr+'.getCurrentTime()>20&&'+expr+'.getPlayerState()===1')
                await b.screenshot(f'vtv-content-{vid}.png')
            except Exception:
                item.update(status='BLOCKED',fallback=await b.evaluate("document.querySelector('#home-vtv-failure').textContent"));await b.screenshot(f'vtv-blocked-{vid}.png')
            await b.click('#home-vtv-dialog .dialog-close');await b.wait_for("!document.querySelector('#home-vtv-dialog').open&&!document.querySelector('#home-vtv-host iframe')")
            assert await b.evaluate("document.activeElement.classList.contains('hero-vtv-card')")
        assert not b.errors
        blocked=any(x.get('status') not in ('PASS','SOURCE_LINK_PASS') for x in report['playback'].values())
        report.update(status='PASS_WITH_BLOCKED_VIDEO' if blocked else 'PASS',js_errors=0,playback_live=not blocked and bool(report['playback']),all_video_frames_destroyed_on_close=True)
def main():
    p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9307','--remote-allow-origins=http://localhost:9307','--user-data-dir='+str(Path('C:/Users/Administrator/AppData/Local/Temp')/('vtv-tabs-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(100):
            try:
                tabs=[t for t in httpx.get('http://localhost:9307/json',timeout=1).json() if t['type']=='page']
                if tabs:break
            except Exception:pass
            time.sleep(.1)
        asyncio.run(run(tabs[0]))
    except Exception as e:report.update(status='FAIL',reason=str(e)[:400],frames=[{'file':Path(x.filename).name,'line':x.lineno} for x in traceback.extract_tb(e.__traceback__)])
    finally:
        p.terminate();p.wait(timeout=10)
        filename='vtv-hero-large-layout-qa.json' if '--layout-only' in sys.argv else 'vtv-hero-large-playback.json' if '--playback-only' in sys.argv else 'vtv-hero-large-qa.json'
        (A/filename).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=True));raise SystemExit(0 if report['status']=='PASS' else 1)
if __name__=='__main__':main()
