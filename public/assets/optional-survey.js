// UI state only. Real server owns consent, responses, analysis and conversations.
import {loadDraft,currentJourney} from './chat-journey.js';
const $=s=>document.querySelector(s),uuid=s=>typeof s==='string'&&/^[a-f0-9-]{36}$/i.test(s);
export function optionalSurvey({getUser,getSession,getConfig,ensureSession,api,acceptSession,isBusy,setBusy,changed,persist,onComplete,reportError,allowLocalDraft=()=>false,onDraft=()=>{}}){
  const drafts=new Map();let stage='choice',bank=null,bankTask=null,localSkip=false;
  const key=()=>`bee.survey-choice.v2.${getUser()?.uid||''}`;
  function hint(){try{const h=JSON.parse(sessionStorage.getItem(key())||localStorage.getItem(key()));return h&&Date.now()>=h.at&&Date.now()-h.at<7200000?h:null;}catch{return null;}}
  function remember(value){if(!getUser()?.uid)return;const text=JSON.stringify({...value,at:Date.now()});try{sessionStorage.setItem(key(),text);}catch{}if(value.source)try{localStorage.setItem(key(),text);}catch{}}
  function sourceID(){const h=hint();return uuid(h?.source)?h.source:null;}
  function rememberedEntry(){
    // Public empty-composer hint only. No messages, answers or API permission.
    const owner=currentJourney()?.uid;if(!owner)return false;
    try{const h=JSON.parse(sessionStorage.getItem('bee.survey-choice.v2.'+owner)||localStorage.getItem('bee.survey-choice.v2.'+owner));return Boolean(h&&Date.now()>=h.at&&Date.now()-h.at<7200000&&(h.skipped===true||uuid(h.source)));}catch{return false;}
  }
  function noteDraftIntent(){if(stage==='chat'){localSkip=true;remember({...(sourceID()?{source:sourceID()}:{skipped:true})});onDraft();}}
  function clearSource(){remember({skipped:true});try{localStorage.removeItem(key());}catch{}}
  function fresh(){return {version:2,step:0,answers:['','','','',''],choices:[null,null,null,null,null],opinions:['','','','',''],rating:null,feedback:'',consent:false,address:'chị',paused:false};}
  function draft(){const id=getSession()?.id;if(!id)return null;if(!drafts.has(id))drafts.set(id,fresh());return drafts.get(id);}
  async function questions(){
    if(!bankTask)bankTask=fetch('/api/ai/survey/questions',{cache:'no-store',signal:AbortSignal.timeout(15000)}).then(async r=>{if(!r.ok)throw Error('survey_unavailable');const b=await r.json();if(b.items?.length!==5)throw Error('survey_unavailable');bank=b;return b;}).catch(e=>{bankTask=null;throw e;});
    return bankTask;
  }
  function restore(session,{careerEntry=false}={}){
    const saved=session?loadDraft(getUser()?.uid,session.id)?.survey:null;
    if(session?.messages?.[0]?.survey){drafts.delete(session.id);remember({source:session.id});stage='chat';return;}
    if(saved?.version===2)drafts.set(session.id,saved);
    if(careerEntry){if(saved?.version===2)saved.paused=true;stage='chat';return;}
    if(localSkip){if(saved?.version===2)saved.paused=true;remember({...(sourceID()?{source:sourceID()}:{skipped:true})});stage='chat';return;}
    if(saved?.version===2){stage=saved.paused?'chat':saved.step===5?'rating':'questions';questions().then(()=>changed()).catch(reportError);return;}
    if(saved){const d={...fresh(),step:saved.step,address:saved.address,opinions:[...saved.answers],consent:false};drafts.set(session.id,d);stage='choice';return;}
    stage=session?.messages?.some(m=>m.role==='user')||hint()?'chat':'choice';
  }
  function render(){
    document.body.dataset.surveyStage=stage;
    $('#survey-choice').hidden=stage!=='choice';$('#career-survey').hidden=stage!=='questions';$('#survey-rating').hidden=stage!=='rating';
    $('#message-form').hidden=stage!=='chat';$('#open-survey').hidden=stage!=='chat'||Boolean(getSession()?.messages?.[0]?.survey);
    $('#survey-choice').setAttribute('aria-busy',String(isBusy()));
    for(const id of ['choose-survey','skip-survey','skip-during-survey','rating-finish','rating-back','open-survey'])$('#'+id).disabled=isBusy()||!getUser()||!getConfig();
    // Choosing to draft a question is local UI state, not permission to send it.
    if(stage==='choice')$('#skip-survey').disabled=isBusy()&&!allowLocalDraft();
    if(stage==='questions'){
      const d=draft(),q=bank?.items[d?.step];if(!q)return;
      $('#survey-question').textContent=q.question;$('#survey-step').textContent=`Câu ${d.step+1} / 5`;$('#survey-progress').value=d.step+1;
      $('#survey-answer').value=d.opinions[d.step];$('#survey-address').value=d.address;
      $('#survey-next').textContent=d.step===4?'Đánh giá trải nghiệm →':'Câu tiếp theo →';
      $('#survey-back').disabled=isBusy();$('#survey-validation').hidden=true;
      const list=$('#survey-suggestions');list.replaceChildren();
      q.options.forEach((text,i)=>{const label=document.createElement('label');label.className='bee-survey-option';const input=document.createElement('input');input.type='radio';input.name='survey-choice';input.value=String(i);input.checked=d.choices[d.step]===i;input.disabled=isBusy();input.required=true;
        input.addEventListener('change',()=>{d.choices[d.step]=i;d.answers[d.step]=text;$('#survey-validation').hidden=true;persist();});
        const span=document.createElement('span');span.textContent=text;label.append(input,span);list.append(label);});
      $('#analysis-budget-note').textContent=`Câu trả lời lưu cùng hội thoại. Ý kiến thêm không bắt buộc, tối đa 400 ký tự. Phân tích không trừ lượt chat${getConfig()?.automatic_analysis?`; tối đa ${getConfig().analysis_policy?.daily_limit??6} lần/ngày, gồm thử lại`:''}.`;
    }
    if(stage==='rating'){
      const d=draft(),stars=$('#survey-stars');stars.replaceChildren();
      for(let n=1;n<=5;n++){const b=document.createElement('button');b.type='button';b.textContent='★';b.setAttribute('aria-label',`Đánh giá ${n} sao`);b.setAttribute('aria-pressed',String(d.rating===n));b.className=n<=(d.rating||0)?'selected':'';b.disabled=isBusy();b.addEventListener('click',()=>{d.rating=d.rating===n?null:n;persist();render();});stars.append(b);}
      $('#survey-rating-label').textContent=d.rating?`Bạn đã chọn ${d.rating}/5 sao (nhấn lại để bỏ chọn)`:'Bạn chưa chọn đánh giá';
      $('#survey-feedback').value=d.feedback;
    }
  }
  async function legacySkip(){const s=getSession(),owner=getUser()?.uid;if(s?.messages?.[0]?.survey_required&&!s.messages[0].survey){const data=await api(`/api/ai/sessions/${s.id}/survey/skip`,{method:'POST'});if(getUser()?.uid===owner&&getSession()?.id===s.id)acceptSession(data.session);}}
  async function enterChat(prompt=''){
    if(isBusy()&&!allowLocalDraft())return;
    const deferSession=isBusy()||!getUser()||!getConfig();
    localSkip=true;
    onDraft();
    if(getSession()&&drafts.has(getSession().id))drafts.get(getSession().id).paused=true;
    stage='chat';remember({...(sourceID()?{source:sourceID()}:{skipped:true})});persist();changed();
    if(deferSession)return;
    setBusy(true,'creating');
    try{await ensureSession();await legacySkip();if(prompt){$('#message-input').value=prompt;persist();}changed();}
    catch(e){reportError(e);}finally{setBusy(false,'idle');changed();}
  }
  async function begin(){
    if(isBusy()||!getUser()||!getConfig())return;
    if(!$('#survey-consent').checked){$('#survey-choice-error').hidden=false;return;}
    $('#survey-choice-error').hidden=true;setBusy(true,'loading-survey');
    try{await ensureSession();await questions();const d=draft();d.consent=true;d.paused=false;stage=d.step===5?'rating':'questions';persist();changed();}
    catch(e){reportError(e);}finally{setBusy(false,'idle');changed();}
  }
  $('#choose-survey').addEventListener('click',begin);
  $('#open-survey').addEventListener('click',()=>{stage='choice';changed();});
  $('#skip-survey').addEventListener('click',()=>enterChat());$('#skip-during-survey').addEventListener('click',()=>enterChat());
  $('#survey-consent').addEventListener('change',()=>{$('#survey-choice-error').hidden=true;});
  $('#survey-answer').addEventListener('input',()=>{const d=draft();if(d){d.opinions[d.step]=$('#survey-answer').value;persist();}});
  $('#survey-address').addEventListener('change',()=>{const d=draft();if(d){d.address=$('#survey-address').value;persist();}});
  $('#survey-feedback').addEventListener('input',()=>{const d=draft();if(d){d.feedback=$('#survey-feedback').value;persist();}});
  $('#survey-back').addEventListener('click',()=>{if(isBusy())return;const d=draft();if(d.step)d.step--;else stage='choice';persist();changed();});
  $('#career-survey').addEventListener('submit',e=>{e.preventDefault();if(isBusy())return;const d=draft();if(!Number.isInteger(d.choices[d.step])){$('#survey-validation').hidden=false;return;}if(d.step<4)d.step++;else{d.step=5;stage='rating';}persist();changed();$('#chat-scroll').scrollTop=0;});
  $('#rating-back').addEventListener('click',()=>{if(isBusy())return;draft().step=4;stage='questions';persist();changed();});
  $('#rating-finish').addEventListener('click',async()=>{
    if(isBusy())return;const s=getSession(),d=draft(),uid=getUser()?.uid;if(!s||!d)return;
    const missing=d.choices.findIndex(c=>!Number.isInteger(c));if(missing>=0){d.step=missing;stage='questions';changed();$('#survey-validation').hidden=false;return;}
    setBusy(true,'saving-survey');persist();
    try{
      const data=await api(`/api/ai/sessions/${s.id}/survey`,{method:'PUT',body:JSON.stringify({version:2,address:d.address,choices:d.choices,opinions:d.opinions,rating:d.rating,feedback:d.feedback,consent:d.consent})});
      if(getUser()?.uid!==uid||getSession()?.id!==s.id)return;
      acceptSession(data.session);remember({source:s.id});drafts.delete(s.id);stage='chat';persist();changed();
    }catch(e){reportError(e);return;}finally{setBusy(false,'idle');changed();}
    await onComplete(s.id);
  });
  return {render,restore,enterChat,legacySkip,sourceID,clearSource,drafts,rememberedEntry,noteDraftIntent,get stage(){return stage;},get blocking(){return stage!=='chat';},storedDraft:()=>drafts.get(getSession()?.id)||null,clear:()=>{drafts.clear();localSkip=false;stage='choice';}};
}
