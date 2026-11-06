// Only verified-owner drafts; no persisted identity is ever used as authentication.
const prefix='bee.chat-opening-draft.v1.',ttl=2*60*60*1000;
function read(owner){
  if(!owner)return null;
  try{const data=JSON.parse(sessionStorage.getItem(prefix+owner)||'null');return data&&typeof data.text==='string'&&data.text.length<=2000&&Number.isFinite(data.at)&&Date.now()>=data.at&&Date.now()-data.at<ttl?data:null;}catch{return null;}
}
export function saveOpeningDraft(owner,entry,session,text){
  if(!owner||typeof text!=='string'||text.length>2000)return;
  try{sessionStorage.setItem(prefix+owner,JSON.stringify({entry,session:session||null,text,at:Date.now()}));}catch{}
}
export function loadOpeningDraft(owner,entry,session){
  const data=read(owner);
  return data&&(session?data.session===session:!data.session&&data.entry===entry)?data.text:null;
}
export function bindOpeningDraft(owner,entry,session){
  const data=read(owner);if(data&&data.entry===entry&&!data.session)saveOpeningDraft(owner,entry,session,data.text);
}
export function clearOpeningDraft(owner){if(owner)try{sessionStorage.removeItem(prefix+owner);}catch{}}
