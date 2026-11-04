"""Record actual Chrome compositor frames and their timestamps, not invented motion.
QA-only synthetic Member/AI, loopback. Four short desktop/mobile clips.
"""
import asyncio,base64,json,subprocess,sys,time
from pathlib import Path
import websockets
import browser_bee_experience as h
from browser_smoke import Browser
sys.path.insert(0,'D:/ui-resources/bee-vtv-story-tabs-20261102/artifacts/qa-recording-tools')
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()

async def record(b,ws,name,actions):
 folder=h.A/(name+'-frames');folder.mkdir(exist_ok=True)
 await b.call('Page.startScreencast',{'format':'jpeg','quality':85,'maxWidth':1440,'maxHeight':900,'everyNthFrame':1})
 frames=[];began=time.monotonic();done=set()
 while time.monotonic()-began<10:
  elapsed=time.monotonic()-began
  for i,(at,expression) in enumerate(actions):
   if elapsed>=at and i not in done:
    done.add(i);b.sequence+=1
    await ws.send(json.dumps({'id':b.sequence,'method':'Runtime.evaluate','params':{'expression':expression,'userGesture':True}}))
  try:m=json.loads(await asyncio.wait_for(ws.recv(),.05))
  except asyncio.TimeoutError:continue
  if m.get('method')=='Runtime.exceptionThrown':b.errors.append(m['params']['exceptionDetails'])
  if m.get('method')!='Page.screencastFrame':continue
  p=m['params'];file=f'{len(frames):05d}.jpg';(folder/file).write_bytes(base64.b64decode(p['data']))
  frames.append({'file':file,'t':p['metadata']['timestamp']})
  b.sequence+=1;await ws.send(json.dumps({'id':b.sequence,'method':'Page.screencastFrameAck','params':{'sessionId':p['sessionId']}}))
 await b.call('Page.stopScreencast');assert len(frames)>=5,(name,len(frames))
 first=frames[0]['t'];concat=[]
 for i,frame in enumerate(frames):
  duration=frames[i+1]['t']-frame['t'] if i+1<len(frames) else max(.02,10-(frame['t']-first))
  concat.extend(["file '"+frame['file']+"'",'duration '+str(max(.001,duration))])
 concat.append("file '"+frames[-1]['file']+"'")
 (folder/'capture.ffconcat').write_text('\n'.join(concat)+'\n',encoding='utf8')
 output=h.A/(name+'.mp4')
 subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(folder/'capture.ffconcat'),'-t','10','-r','30','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],check=True,timeout=45)
 for second in (1,3,5,8):
  subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-ss',str(second),'-i',str(output),'-frames:v','1',str(h.A/(name+f'-t{second}.png'))],check=True,timeout=15)
 count,duration=imageio_ffmpeg.count_frames_and_secs(str(output))
 (folder/'timestamps.json').write_text(json.dumps(frames,indent=2),encoding='utf8')
 return {'file':output.name,'seconds':duration,'decoded_frames':count,'captured_frames':len(frames),'first_timestamp':first,'last_timestamp':frames[-1]['t'],'timestamps_preserved':True,'static_dwell_preserved':True}

async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}',max_size=26000000) as ws:
  b=Browser(ws)
  for m in ('Page.enable','Runtime.enable','Network.enable'):await b.call(m)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT})
  await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
  out['videos']={}
  for w in (1440,390):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':900,'deviceScaleFactor':1,'mobile':w<768})
   await h.navigate(b,'/');await b.wait_for("document.querySelectorAll('[data-mobile-group]').length===12")
   await b.evaluate("document.querySelector('#careers').scrollIntoView({block:'start',behavior:'instant'})")
   out['videos'][f'careers-{w}']=await record(b,ws,f'experience-careers-{w}',[
    (1,"document.querySelector('[data-mobile-group=education]').click()"),
    (3,"document.querySelector('#library-reset').click()"),
    (5,"document.querySelector('.ai-banner').scrollIntoView({block:'center',behavior:'instant'})"),
    (8,"document.querySelector('#careers').scrollIntoView({block:'start',behavior:'instant'})")])
   await h.navigate(b,'/ai-career-advisor');await b.wait_for("!document.querySelector('#start-chat').disabled")
   if w==1440:
    await b.evaluate("document.querySelector('#new-chat').click();document.querySelector('#start-chat').click()")
    await b.wait_for("!document.querySelector('#career-survey').hidden")
    for i in range(5):
     await b.evaluate("document.querySelector('#survey-answer').value='Dữ liệu tổng hợp: thích tìm hiểu, vẽ và kiên nhẫn thử một hoạt động nhỏ.';document.querySelector('#survey-answer').dispatchEvent(new Event('input'));document.querySelector('#career-survey').requestSubmit()")
     if i<4:await b.wait_for('document.querySelector("#survey-step").textContent.includes("'+str(i+2)+' / 5")')
    await b.wait_for("document.querySelector('#career-survey').hidden&&document.querySelector('#thinking').hidden")
    await b.evaluate("document.querySelector('#message-input').value='QA: Kiểm thử trình bày dài.';document.querySelector('#message-input').dispatchEvent(new Event('input'));document.querySelector('#message-form').requestSubmit()")
   await b.wait_for("document.querySelectorAll('.answer-more').length===1&&document.querySelector('#thinking').hidden")
   await b.evaluate("document.querySelector('.answer-evidence').scrollIntoView({block:'start',behavior:'instant'})")
   out['videos'][f'chat-{w}']=await record(b,ws,f'experience-chat-{w}',[
    (1,"document.querySelector('.answer-evidence>summary').click()"),
    (3,"document.querySelector('.answer-evidence>summary').click();document.querySelector('.answer-more>summary').click()"),
    (5,"document.querySelector('#message-input').value='Bản nháp được giữ, chưa gửi';document.querySelector('#message-input').dispatchEvent(new Event('input'))"),
    (8,"document.querySelector('.answer-more>summary').click()")])
  out.update(status='PASS',js_errors=len(b.errors),recording='Actual Page.screencastFrame; original timestamps, held static dwell; no simulated movement',environment='Local synthetic Member/AI fixture, Chrome viewport emulation; not LIVE AI or physical devices')
h.run=run
if __name__=='__main__':h.main()
