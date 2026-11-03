"""Record real Chrome compositor frames, preserving their timestamps. No synthetic motion."""
import asyncio,base64,hashlib,json,os,subprocess,sys,time
from pathlib import Path
import httpx,websockets
from browser_smoke import Browser
R=Path(__file__).resolve().parents[1];A=R/'artifacts';sys.path.insert(0,os.environ.get('BEE_QA_TOOLS_PATH','D:/ui-resources/bee-vtv-story-tabs-20261102/artifacts/qa-recording-tools'))
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
label=sys.argv[1] if len(sys.argv)>1 else 'product'
REF=Path(os.environ.get('BEE_REFERENCE_FILE','C:/Users/Administrator/Pictures/bee-3d-reference.html'))
SCENE='.scene' if label=='reference' else '.bee-reference-scene'
COMPASS='.compass' if label=='reference' else '.bee-ref-compass'
ORIGIN=REF.as_uri() if label=='reference' else os.environ.get('BEE_UI_TEST_ORIGIN','http://127.0.0.1:8078/')
results={'label':label,'environment':'Local Chrome viewport/touch emulation, not physical devices','frames_source':'Chrome Page.screencastFrame JPEG, captured from rendered page','encoded_speed':'Real compositor timestamps, no speed change','source_css_sha256':hashlib.sha256((R/'public/assets/hero-3d.css').read_bytes().replace(b'\r\n',b'\n')).hexdigest(),'videos':{}}
class CaptureBrowser(Browser):
 async def wait_for(self,e,timeout=25):return await super().wait_for('Boolean('+e+')',timeout)
async def record(b,ws,width,entrance=False):
 name=f'hero-reference-{label}-{width}'+('-entrance' if entrance else '')
 folder=A/(name+'-frames');folder.mkdir(exist_ok=True)
 await b.call('Page.startScreencast',{'format':'jpeg','quality':88,'maxWidth':width,'maxHeight':1000,'everyNthFrame':2})
 if entrance:await b.call('Page.reload',{'ignoreCache':False})
 frames=[];end=time.monotonic()+8;began=time.monotonic();actions=set()
 compass=await b.evaluate("(()=>{const r=document.querySelector('"+COMPASS+"').getBoundingClientRect();return{x:r.x+r.width/2,y:r.y+r.height/2}})()")
 stageRect=await b.evaluate("(()=>{const r=document.querySelector('"+SCENE+"').getBoundingClientRect();return{x:r.x,y:r.y,w:r.width,h:r.height}})()")
 async def send(method,params):
  b.sequence+=1;await ws.send(json.dumps({'id':b.sequence,'method':method,'params':params}))
 while time.monotonic()<end:
  try:m=json.loads(await asyncio.wait_for(ws.recv(),max(.01,end-time.monotonic())))
  except asyncio.TimeoutError:break
  if m.get('method')=='Runtime.exceptionThrown':b.errors.append(m['params']['exceptionDetails'])
  if m.get('method')!='Page.screencastFrame':continue
  elapsed_now=time.monotonic()-began
  if not entrance:
   if width>=1200:
    for stage,at,x,y in [(0,1,stageRect['x']+stageRect['w']*.2,stageRect['y']+stageRect['h']*.2),(1,2.6,stageRect['x']+stageRect['w']*.8,stageRect['y']+stageRect['h']*.6),(3,6,1,1)]:
     if elapsed_now>at and stage not in actions:
      actions.add(stage);await send('Input.dispatchMouseEvent',{'type':'mouseMoved','x':x,'y':y})
   if elapsed_now>4 and 2 not in actions:
    actions.add(2)
    if width<768:await send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[compass]})
    else:await send('Runtime.evaluate',{'expression':"document.querySelector('"+COMPASS+"').click()",'userGesture':True})
   if width<768 and elapsed_now>4.2 and 4 not in actions:
    actions.add(4);await send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
  p=m['params'];path=folder/f'{len(frames):05d}.jpg';path.write_bytes(base64.b64decode(p['data']))
  frames.append({'file':path.name,'t':p['metadata']['timestamp']})
  b.sequence+=1;await ws.send(json.dumps({'id':b.sequence,'method':'Page.screencastFrameAck','params':{'sessionId':p['sessionId']}}))
 await b.call('Page.stopScreencast');assert len(frames)>100,(name,len(frames))
 start=frames[0]['t'];elapsed=frames[-1]['t']-start;assert 7<elapsed<9
 concat=[]
 for i,frame in enumerate(frames):
  duration=frames[i+1]['t']-frame['t'] if i+1<len(frames) else max(.02,8-elapsed)
  concat.extend(["file '"+frame['file']+"'",'duration '+str(max(.001,duration))])
 concat.append("file '"+frames[-1]['file']+"'");(folder/'capture.ffconcat').write_text('\n'.join(concat)+'\n',encoding='utf-8')
 output=A/(name+'.mp4')
 subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(folder/'capture.ffconcat'),'-t','8','-r','30','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],check=True,timeout=60)
 for second in (0,2,4,4.5,6):
  subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-ss',str(second),'-i',str(output),'-frames:v','1',str(A/(name+f'-t{second}.png'))],check=True,timeout=20)
 decoded_frames,decoded_seconds=imageio_ffmpeg.count_frames_and_secs(str(output))
 results['videos'][name]={'file':str(output.relative_to(R)).replace('\\','/'),'target_duration_seconds':8,'duration_seconds':decoded_seconds,'decoded_frames':decoded_frames,'captured_frames':len(frames),'captured_elapsed_seconds':elapsed,'average_capture_fps':len(frames)/elapsed,'encoded_fps':30,'first_capture_timestamp':start,'last_capture_timestamp':frames[-1]['t'],'entrance':entrance}
 (folder/'timestamps.json').write_text(json.dumps(frames,indent=2)+'\n',encoding='utf-8')
async def run(tab):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin='http://localhost:9323',max_size=20000000) as ws:
  b=CaptureBrowser(ws)
  for method in ('Runtime.enable','Page.enable','Network.enable'):await b.call(method)
  await b.call('Page.bringToFront');await b.call('Emulation.setFocusEmulationEnabled',{'enabled':True})
  results['native_default_reduced_motion']=await b.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
  # The recorder controls only the viewport and scroll position, never page animation/styles.
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':"history.scrollRestoration='manual';addEventListener('DOMContentLoaded',()=>{if(innerWidth<768)document.querySelector('.hero-art,.scene')?.scrollIntoView({block:'start',behavior:'instant'})})"})
  for width in (1440,390):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':width,'height':1000,'deviceScaleFactor':1,'mobile':width==390})
   await b.call('Emulation.setTouchEmulationEnabled',{'enabled':width==390})
   await b.call('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-reduced-motion','value':'no-preference'}]})
   await b.call('Input.dispatchMouseEvent',{'type':'mouseMoved','x':1,'y':1})
   await b.call('Page.navigate',{'url':ORIGIN})
   if label=='reference':
    await b.wait_for("document.querySelector('#beeVisionV2')?.dataset.ready==='1'");await b.evaluate("document.querySelector('[data-device=\""+('mobile' if width<768 else 'pc')+"\"]').click()")
   else:await b.wait_for("document.readyState==='complete'&&document.fonts.status==='loaded'&&document.querySelectorAll('.hero-vtv-slot').length===3&&[...document.querySelectorAll('.hero-vtv-thumb img')].every(n=>n.naturalWidth>0)")
   await asyncio.sleep(1)
   await b.evaluate("document.activeElement.blur();scrollTo({top:innerWidth<768?scrollY+document.querySelector('"+SCENE+"').getBoundingClientRect().top-16:0,behavior:'instant'})")
   await asyncio.sleep(.4)
   await record(b,ws,width)
   # Idle + pointer/touch + compass spin in one real eight-second capture per width.
  assert not b.errors,b.errors
p=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--no-first-run','--no-proxy-server','--remote-debugging-port=9323','--remote-allow-origins=http://localhost:9323','--user-data-dir='+str(Path(os.environ['TEMP'])/('bee-depth-record-'+str(time.time_ns()))),'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
try:
 for _ in range(100):
  try:
   tabs=[t for t in httpx.get('http://localhost:9323/json',timeout=1).json() if t['type']=='page']
   if tabs:break
  except Exception:pass
  time.sleep(.1)
 asyncio.run(run(tabs[0]));results['status']='PASS'
finally:
 p.terminate();p.wait(timeout=10)
 (A/f'hero-reference-{label}-recordings.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
print(json.dumps(results))
