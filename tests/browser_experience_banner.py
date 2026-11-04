"""Reproduce the orange CTA narrowing at intermediate mobile/tablet breakpoints."""
import json,websockets
import browser_bee_experience as h
from browser_smoke import Browser
async def run(tab,out):
 async with websockets.connect(tab['webSocketDebuggerUrl'],origin=f'http://localhost:{h.PORT}',max_size=20000000) as ws:
  b=Browser(ws)
  for m in ('Runtime.enable','Page.enable'):await b.call(m)
  await b.call('Page.addScriptToEvaluateOnNewDocument',{'source':h.INIT})
  out['widths']={}
  for w in (320,360,390,412,576,600,640,760,768,1280,1440):
   await b.call('Emulation.setDeviceMetricsOverride',{'width':w,'height':900,'deviceScaleFactor':1,'mobile':w<1000})
   await h.navigate(b,'/');await b.wait_for("document.fonts.status==='loaded'&&document.querySelectorAll('[data-mobile-group]').length===12")
   state=await b.evaluate('(()=>{const root=document.querySelector(".ai-banner"),copy=root.children[1],r=n=>{const b=n.getBoundingClientRect();return{w:b.width,h:b.height,x:b.x,y:b.y}};return{banner:r(root),copy:r(copy),title:r(copy.querySelector("h2")),cta:r(root.querySelector(".btn")),overflow:document.documentElement.scrollWidth>innerWidth}})()')
   out['widths'][str(w)]=state
   await h.shot(b,f'{h.LABEL}-banner-{w}.png','.ai-banner')
   if not h.LABEL.startswith('before'):assert state['copy']['w']>=200 and not state['overflow'],(w,state)
  out.update(status='PASS',js_errors=len(b.errors))
h.run=run
if __name__=='__main__':h.main()
