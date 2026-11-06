// Local performance marks only: no analytics beacon, identity, message or token data.
const key='bee.chat-entry-timing.v1',chatPaths=['/ai-career-advisor','/chat'];
const absolute=()=>performance.timeOrigin+performance.now();
// Diagnostic correlation only, never an authentication token.
const uuid=()=>globalThis.crypto?.randomUUID?.()||'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,c=>{const n=Math.floor(Math.random()*16);return(c==='x'?n:(n&3)|8).toString(16);});
document.addEventListener('click',event=>{
  if(event.defaultPrevented||event.button>0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
  const a=event.target.closest?.('a[href]');if(!a||a.target==='_blank')return;
  const target=new URL(a.href,location.href);
  if(target.origin!==location.origin||!chatPaths.includes(target.pathname))return;
  try{sessionStorage.setItem(key,JSON.stringify({at:absolute(),id:uuid()}));}catch{}
},true);
const isChat=chatPaths.includes(location.pathname),marks={},requests=[];
let entry;try{entry=JSON.parse(sessionStorage.getItem(key)||'null');sessionStorage.removeItem(key);}catch{}
const hasClick=isChat&&/^[a-f0-9-]{36}$/i.test(entry?.id||'')&&Number.isFinite(entry?.at)&&absolute()>=entry.at&&absolute()-entry.at<120000;
const origin=hasClick?entry.at:performance.timeOrigin,id=hasClick?entry.id:uuid();
const names=new Set(['ui_visible','composer_present','input_usable','draft_requested','auth_ready','config_ready','session_ready','history_ready','history_failed','opening_done']);
export function markOpening(name){if(isChat&&names.has(name)&&marks[name]===undefined){marks[name]=absolute()-origin;performance.mark('bee.chat.'+name);}}
function kind(path,method){
  if(path==='/api/auth/config')return 'auth_config';
  if(path==='/api/ai/guest/session')return 'guest';
  if(path==='/api/ai/config')return 'config';
  if(path==='/api/ai/sessions')return method==='POST'?'create':method==='GET'?'history':null;
  if(/^\/api\/ai\/sessions\/[a-f0-9-]{36}$/i.test(path)&&method==='GET')return 'session';
  return null;
}
if(isChat){
  const original=window.fetch.bind(window);
  window.fetch=async(input,init)=>{
    const url=new URL(typeof input==='string'||input instanceof URL?input:input.url,location.href);
    const method=(init?.method||(input instanceof Request?input.method:'GET')).toUpperCase();
    const type=url.origin===location.origin?kind(url.pathname,method):null;
    if(!type||absolute()-origin>120000)return original(input,init);
    const headers=new Headers(init?.headers||(input instanceof Request?input.headers:undefined));headers.set('X-Bee-Opening-ID',id);
    const start=absolute()-origin;
    try{
      const response=await original(input,{...init,headers});
      if(requests.length<40){
        const timing=[];
        for(const part of (response.headers.get('Server-Timing')||'').split(',')){
          const match=part.trim().match(/^([a-z_]+);dur=(\d+(?:\.\d+)?)/);
          if(match)timing.push({stage:match[1],ms:Number(match[2])});
        }
        const requestID=response.headers.get('X-Bee-Request-ID');
        requests.push({kind:type,method,start_ms:start,headers_ms:absolute()-origin,status:response.status,server_timing:timing,
          ...(/^[a-f0-9-]{36}$/i.test(requestID||'')?{request_id:requestID}:{})});
      }return response;
    }catch(error){if(requests.length<40)requests.push({kind:type,method,start_ms:start,failed_ms:absolute()-origin});throw error;}
  };
  window.beeChatOpening=Object.freeze({id,report:()=>{
    const nav=performance.getEntriesByType('navigation')[0],offset=performance.timeOrigin-origin;
    const resources=[];
    for(const item of performance.getEntriesByType('resource')){
      const url=new URL(item.name),base=url.pathname.split('/').pop();
      const allowed=url.origin===location.origin&&url.pathname.startsWith('/assets/')||['www.gstatic.com','cdn.jsdelivr.net'].includes(url.hostname);
      if(allowed&&/^[a-z0-9._-]+\.(js|css)$/i.test(base||'')&&resources.length<40)resources.push({asset:base,start_ms:offset+item.startTime,duration_ms:item.duration,bytes:item.transferSize});
      else if(url.hostname==='fonts.googleapis.com'&&resources.length<40)resources.push({asset:'fonts-stylesheet',start_ms:offset+item.startTime,duration_ms:item.duration,bytes:item.transferSize});
    }
    return structuredClone({version:1,opening_id:id,from_click:hasClick,navigation_type:nav?.type||'unknown',
      navigation:nav?{headers_ms:offset+nav.responseStart,body_ms:offset+nav.responseEnd,dom_ms:offset+nav.domContentLoadedEventEnd,bytes:nav.transferSize}:null,marks,requests,resources});
  }});
  let pending=false;
  const sample=()=>{
    pending=false;const field=document.querySelector('#message-input'),form=document.querySelector('#message-form');
    const visible=node=>node&&!node.hidden&&!node.closest('[hidden]')&&node.getBoundingClientRect().width>0;
    if(visible(field))markOpening('composer_present');
    if(document.querySelector('#auth-loading')?.hidden&&document.body.dataset.chatState!=='connecting')markOpening('ui_visible');
    if(visible(form)&&visible(field)&&!field.disabled)markOpening('input_usable');
  };
  const observer=new MutationObserver(()=>{if(!pending){pending=true;requestAnimationFrame(sample);}});
  observer.observe(document,{subtree:true,attributes:true,childList:true});requestAnimationFrame(sample);
  setTimeout(()=>observer.disconnect(),120000);
}
