import {markOpening} from './chat-opening.js?v=1';
import {saveOpeningDraft,loadOpeningDraft,bindOpeningDraft,clearOpeningDraft} from './opening-draft.js';
import {optionalSurvey} from './optional-survey.js?v=opening-1';
import {surveyResult} from './survey-result.js?v=1';
import {getFirebase, restoredUser} from './firebase-client.js';
import {GoogleMic, BrowserMic} from './mic-recorder.js';
import {guestSession} from './ai-access.js';
import {chatLoginURL, saveDraft, loadDraft, rememberJourney, forgetJourney, currentJourney, installJourneyNavigation,exploredCareer,recordExploration} from './chat-journey.js';
import {explorationQuestion} from './career-question.js';
import {storyQuestion} from './story-journey.js';
import {navigationButtons,keepVerifiedCitations} from './navigation-actions.js?v=task44-2';
import {mobileChat,prepareMobileAnswer} from './mobile-chat.js';

installJourneyNavigation();
const $ = (selector) => document.querySelector(selector);
let auth, sdk, user, config, active = null, sessions = [], pending = null;
let busy = false, phase = 'idle', identityEpoch = 0;
let actionResolve = null;
let guestQuota = null;
let micMode = null, recorder = null, micTurn = 0, transcriptAbort = null;
let openingInProgress=true,openingFailed=false,ownerVerified=false,inputRevision=0,editedDuringOpening=false,stagedSession=null;
const openingEntry=()=>{const u=new URL(location.href);return u.searchParams.has('conversation')?'session:'+u.searchParams.get('conversation'):(u.searchParams.get('mode')||'start')+':'+(u.searchParams.get('career_id')||'');};
function keepOpeningDraft(){if(user&&ownerVerified&&!active&&(inputRevision||$('#message-input').value))saveOpeningDraft(user.uid,openingEntry(),selectedSession||stagedSession,$('#message-input').value);}
const loginURL = () => chatLoginURL(selectedSession || active?.id);
let selectedSession=null, navigation=0, navigationAbort=null, loadingSession=null, creation=null, historyRevision=0;
const sessionCache=new Map(), CACHE_TTL=30000;
function cacheSession(row) {
  sessionCache.delete(row.id);sessionCache.set(row.id,{row:structuredClone(row),at:Date.now()});
  while(sessionCache.size>20)sessionCache.delete(sessionCache.keys().next().value);
}
function upsertSession(row) {
  const header={id:row.id,title:row.title,created_at:row.created_at,updated_at:row.updated_at,remember:row.remember};
  sessions=[header,...sessions.filter(s=>s.id!==row.id)].sort((a,b)=>b.updated_at.localeCompare(a.updated_at));
  historyRevision++;cacheSession(row);renderHistory();
}
function cachedSession(id) {
  const entry=sessionCache.get(id),header=sessions.find(s=>s.id===id);
  return entry && Date.now()-entry.at<CACHE_TTL && (!header || header.title===entry.row.title && header.updated_at===entry.row.updated_at) ? structuredClone(entry.row) : null;
}
let entryContext = null;
const analysisRequests=new Map();
const analysisFailures=new Map();
const analysisKey=id=>`${identityEpoch}:${id}`;
const analysisMessage = 'Hãy phân tích khảo sát của em, gợi ý khoảng 3 nhóm nghề cùng lý do, môn học, kỹ năng và trải nghiệm để thử.';
const preparedQuestions = new Set(),preparedCareers=new Map(),previousDrafts=new Map();
const entryParameters=new URL(location.href).searchParams;
const entryCareer=entryParameters.get('mode')==='career_exploration'&&/^[a-z0-9-]{1,80}$/.test(entryParameters.get('career_id')||'')?entryParameters.get('career_id'):null;
const careerTasks=new Map();
function publicCareer(id){
  if(!careerTasks.has(id))careerTasks.set(id,fetch('/api/career-library/'+encodeURIComponent(id),{signal:AbortSignal.timeout(15000)}).then(async r=>{if(!r.ok)throw new Error('Không tìm thấy nghề đã chọn.');return r.json();}).catch(e=>{careerTasks.delete(id);throw e;}));
  return careerTasks.get(id);
}
if(entryCareer)publicCareer(entryCareer).catch(()=>{});
const surveyFlow=optionalSurvey({
  getUser:()=>user,getSession:()=>active,getConfig:()=>config,ensureSession:createSession,api:jsonAPI,
  acceptSession:row=>{active=row;upsertSession(row);},isBusy:()=>busy,
  allowLocalDraft:()=>openingInProgress,
  onDraft:()=>markOpening('draft_requested'),
  setBusy:(value,next)=>{busy=value;phase=next;updateControls();surveyFlow.render();},
  changed:()=>{renderMessages();updateControls();resizeInput();},persist:persistJourney,
  onComplete:async id=>{if(config?.automatic_analysis)await runAnalysis(id,false,true);},reportError:error=>notice(failure(error))
});
const surveyDrafts=surveyFlow.drafts;
const needsSurvey=()=>surveyFlow.blocking;
function renderSurvey(){surveyFlow.render();}

function notice(text = '', retry = false) {
  $('#chat-notice-text').textContent = text;
  $('#chat-notice').hidden = !text;
  $('#retry-send').hidden = !retry;
}
function scrollBottom() { $('#chat-scroll').scrollTop = $('#chat-scroll').scrollHeight; }
function renderGuestQuota() {
  const label = $('#guest-quota-text');
  if (!config?.is_guest) return;
  const {limit, remaining} = guestQuota || {};
  if(Number.isInteger(limit)&&limit>0&&Number.isInteger(remaining)){
    label.textContent=remaining===0?`Khách · hết ${limit} lượt`:`Khách · còn ${remaining}/${limit} lượt`;return;
  }
  if (!Number.isInteger(limit) || limit <= 0 || !Number.isInteger(remaining)) {
    label.textContent = 'Bạn đang dùng thử · Đang tải số lượt còn lại…';
    return;
  }
  if (remaining === 0) {
    label.textContent = `Bạn đã dùng hết ${limit} câu hỏi miễn phí. Đăng nhập để tiếp tục cuộc trò chuyện.`;
    return;
  }
  const count = document.createElement('strong');
  count.textContent = `${remaining}/${limit}`;
  label.replaceChildren(document.createTextNode('Bạn đang dùng thử · còn '), count, document.createTextNode(' câu hỏi miễn phí.'));
}
function updateControls() {
  const connecting=!user||!config;
  $('#new-chat').disabled=connecting;
  $('#end-session').disabled=connecting;
  $('#mobile-account').disabled=connecting;
  $('#logout').disabled=connecting;
  $('#delete-all-data').disabled=connecting;
  $('#history-search').disabled=connecting;
  $('#keep-conversation').disabled=busy||!active;

  $('#survey-next').disabled = busy;
  $('#survey-back').disabled = busy || !active;
  $('#survey-answer').disabled = busy;
  $('#survey-address').disabled = busy;
  document.querySelectorAll('#survey-suggestions button').forEach(button => { button.disabled = busy; });
  const listening = ['starting-mic', 'listening', 'transcribing'].includes(phase);
  const surveying = needsSurvey();
  const exhausted = config?.is_guest && guestQuota?.remaining === 0;
  $('#send-message').disabled = connecting || openingInProgress || openingFailed || surveying || exhausted || busy || listening || !config?.configured || !$('#message-input').value.trim();
  // Editing an unsubmitted draft grants no API access. Sending remains gated above.
  $('#message-input').disabled = surveying || listening || (busy&&!['creating','loading'].includes(phase));
  if(user&&config&&active&&!openingInProgress&&!openingFailed&&!surveying&&!busy)markOpening('session_ready');
  $('#start-chat').disabled = connecting || busy;
  $('#microphone').disabled = surveying || busy || !micMode || phase === 'starting-mic' || phase === 'transcribing';
  $('#microphone').classList.toggle('recording', phase === 'listening');
  $('#microphone').setAttribute('aria-label', phase === 'listening' ? 'Dừng mic và nhận diện' : 'Nói bằng micro');
  $('#mic-status').hidden = !listening;
  const analyzing=Boolean(active&&analysisRequests.has(analysisKey(active.id)));
  $('#thinking').hidden=!(busy&&phase==='thinking')&&!analyzing;
  $('#thinking span').textContent=analyzing?'Đang phân tích câu trả lời của bạn...':'Đang suy nghĩ...';
  $('#guest-banner').hidden = !config?.is_guest;
  $('#guest-banner').classList.toggle('limit-reached',Boolean(exhausted));
  $('#guest-login').setAttribute('aria-disabled',String(busy || listening));
  renderGuestQuota();
  $('#connection-status').textContent = connecting ? 'Đang kết nối' : phase === 'creating' ? 'Đang mở hội thoại' : phase === 'loading' ? 'Đang tải hội thoại' : phase === 'thinking' ? 'Đang suy nghĩ' : phase === 'starting-mic' ? 'Đang mở mic' : phase === 'listening' ? 'Đang nghe' : phase === 'transcribing' ? 'Đang nhận diện' : config?.mode === 'demo' ? 'Bản demo' : config?.configured ? '' : 'Tạm thời chưa sẵn sàng';
  document.body.dataset.chatPhase=connecting?'connecting':openingInProgress?'initializing':phase;
}
async function api(path, options = {}, retried = false) {
  if (!user || (!user.server_guest && auth?.currentUser?.uid !== user.uid)) throw new Error('Phiên đăng nhập đã thay đổi. Vui lòng đăng nhập lại.');
  const owner = user.uid;
  const requestEpoch=identityEpoch;
  const token = user.server_guest ? null : await user.getIdToken(retried);
  if (!user.server_guest && auth?.currentUser?.uid !== owner) throw new Error('Phiên đăng nhập đã thay đổi.');
  const headers = {...options.headers, ...(token ? {Authorization: `Bearer ${token}`} : {})};
  if (typeof options.body === 'string') headers['Content-Type'] = 'application/json';
  const timeout=path==='/api/ai/chat'||path.endsWith('/analysis')?100000:15000;
  const response = await fetch(path, {...options, headers, cache: 'no-store', signal: options.signal || AbortSignal.timeout(timeout)});
  if (!user.server_guest && auth?.currentUser?.uid !== owner) throw new Error('Phiên đăng nhập đã thay đổi.');
  if(response.ok&&requestEpoch===identityEpoch&&user.uid===owner)ownerVerified=true;
  if (response.status === 401 && !retried && !user.server_guest) return api(path, options, true);
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    const error = new Error(typeof data.detail === 'string' ? data.detail : data.detail?.message || 'Chưa thực hiện được. Bạn kiểm tra kết nối rồi thử lại nhé.');
    error.code = data.detail?.code;
    if(error.code==='GUEST_LIMIT_REACHED') {
      const {limit, used_questions, remaining} = data.detail;
      guestQuota = {limit, used_questions, remaining};
    }
    error.status = response.status;
    if (response.status === 401) {
      persistJourney(); const target=loginURL();
      clearPrivateUI();
      location.replace(target);
    }
    throw error;
  }
  return response;
}
async function jsonAPI(path, options = {}) {
  const epoch = identityEpoch;
  const response=await api(path,options);
  const data=response.status===204?null:await response.json();
  if (epoch !== identityEpoch) throw new Error('Phiên đăng nhập đã thay đổi.');
  return data;
}
function failure(error) {
  if(error.status===429)return error.code==='GUEST_LIMIT_REACHED'?`Bạn đã dùng hết ${guestQuota?.limit||8} lượt miễn phí. Đăng nhập để tiếp tục nhé.`:error.code==='ANALYSIS_DAILY_LIMIT'?'Bạn đã dùng hết lượt phân tích hôm nay. Câu trả lời vẫn được giữ; bạn có thể tiếp tục trò chuyện.':'Bạn đang gửi hơi nhanh. Chờ một chút rồi thử lại nhé.';
  if(error.status===401)return 'Phiên đăng nhập đã thay đổi. Vui lòng đăng nhập lại.';
  return error instanceof TypeError||['TimeoutError','AbortError'].includes(error.name)?'Kết nối đang gián đoạn. Bạn có thể thử lại.':'Chưa thể trả lời lúc này. Vui lòng thử lại.';
}
function storageKey() { return `laban.advisor.${user.uid}`; }
function persistJourney() {
  keepOpeningDraft();
  if(active&&user)rememberJourney(user.uid,active);
  if (active && user) saveDraft(user.uid, active.id, {survey:surveyFlow.storedDraft(), message:$('#message-input').value, pending,explorationPrepared:preparedQuestions.has(active.id),preparedCareer:preparedCareers.get(active.id),previous_message:previousDrafts.get(active.id)});
}
async function prepareExplorationDraft(explicitCareer=null,{ifUntouched=false}={}) {
  const revision=inputRevision;
  if(ifUntouched&&(editedDuringOpening||(!explicitCareer&&$('#message-input').value)))return;
  const id=active?.id,epoch=identityEpoch,owner=user?.uid,context=active?.messages?.[0]?.career_context;
  const target=explicitCareer||(context?.mode==='career_exploration'?context.career_id:null);
  if(!id||!target||needsSurvey()||pending)return;
  if(preparedCareers.get(id)===target&&$('#message-input').value)return;
  const career=await publicCareer(target);
  if(epoch!==identityEpoch||owner!==user?.uid||active?.id!==id)return;
  if(ifUntouched&&(revision!==inputRevision||editedDuringOpening||(!explicitCareer&&$('#message-input').value)))return;
  if(preparedCareers.get(id)===target&&$('#message-input').value)return;
  const offered=storyQuestion(target,id),text=offered?.text||explorationQuestion(career,active.messages[0].survey);
  const old=$('#message-input').value;
  if(old&&old!==text)previousDrafts.set(id,old);
  $('#message-input').value=text;preparedQuestions.add(id);preparedCareers.set(id,target);
  $('#draft-recovery').hidden=!previousDrafts.has(id);
  persistJourney();resizeInput();updateControls();
}
function rememberActive() {
  try { if (active) { sessionStorage.setItem(storageKey(), active.id); persistJourney(); } else sessionStorage.removeItem(storageKey()); } catch { /* Tab riêng tư có thể chặn storage. */ }
  const url=new URL(location.href);
  if(active)url.searchParams.set('conversation',active.id);else url.searchParams.delete('conversation');
  history.replaceState(null,'',url);
}
function setSidebar(open) {
  const mobile = window.innerWidth <= 760;
  const wasOpen=$('#chat-sidebar').classList.contains('open');
  $('#chat-sidebar').classList.toggle('open', mobile && open);
  $('#drawer-backdrop').hidden = !mobile || !open;
  $('#open-sidebar').setAttribute('aria-expanded', String(!mobile||open));
  $('#chat-main').inert = mobile && open;
  $('#chat-sidebar').inert = mobile && !open;
  if (mobile) { if (open) $('#close-sidebar').focus(); else if(wasOpen) $('#open-sidebar').focus(); }
}
function renderHistory() {
  const list = $('#history-list'); list.replaceChildren();
  const query = $('#history-search').value.trim().toLocaleLowerCase('vi');
  const rows = sessions.filter((item) => item.title.toLocaleLowerCase('vi').includes(query));
  if (!rows.length) {
    const empty = document.createElement('p'); empty.className = 'history-empty';
    empty.textContent = query ? 'Chưa tìm thấy cuộc trò chuyện.' : 'Hành trình của bạn bắt đầu từ một câu hỏi nhỏ. Những cuộc trò chuyện sẽ xuất hiện ở đây.';
    list.append(empty);
  }
  for (const item of rows) {
    const row = document.createElement('div'); row.className = 'history-item'; row.classList.toggle('active', item.id === (selectedSession || active?.id));
    const open = document.createElement('button'); open.className = 'history-open';
    open.title = item.title;
    open.setAttribute('aria-current', item.id === (selectedSession || active?.id) ? 'true' : 'false');
    open.dataset.sessionId=item.id;
    const title = document.createElement('strong'); title.textContent = item.title;
    const caption = document.createElement('small'); caption.textContent = item.remember ? new Date(item.updated_at).toLocaleDateString('vi-VN', {day:'numeric', month:'short'}) : config?.is_guest?'Khách · lưu tạm':'Gắn tài khoản · lưu tạm';
    open.append(title, caption); open.addEventListener('click', () => loadSession(item.id));
    const rename = document.createElement('button'); rename.className = 'icon-button'; rename.textContent = '✎'; rename.setAttribute('aria-label', `Đổi tên: ${item.title}`);
    rename.addEventListener('click', () => renameSession(item));
    const remove = document.createElement('button'); remove.className = 'icon-button'; remove.textContent = '×'; remove.setAttribute('aria-label', `Xóa: ${item.title}`);
    remove.addEventListener('click', () => deleteSession(item));
    row.append(open, rename, remove); list.append(row);
  }
}
async function refreshHistory() {
  const epoch = identityEpoch,revision=historyRevision;
  const data = await jsonAPI('/api/ai/sessions');
  if (epoch !== identityEpoch) return;
  sessions = revision===historyRevision ? data.items : [...new Map([...data.items,...sessions].map(s=>[s.id,s])).values()].sort((a,b)=>b.updated_at.localeCompare(a.updated_at)); renderHistory();markOpening('history_ready');
}
function markdown(element, content, sources=[]) {
  if (window.marked && window.DOMPurify) {
    element.innerHTML = window.DOMPurify.sanitize(window.marked.parse(content, {breaks:true}), {
      ALLOWED_TAGS: ['p','br','strong','em','ul','ol','li','blockquote','h2','h3','h4','pre','code','hr','del','a'],
      ALLOWED_ATTR: ['href','title'], ALLOW_DATA_ATTR: false
    });
    keepVerifiedCitations(element,sources);
  } else { element.textContent = content; element.style.whiteSpace = 'pre-wrap'; }
}
function plainMessage(message) {
  return message.content + (message.recommendations || []).map((career, i) =>
    `\n\n${i+1}. ${career.name}\n${career.reason}\nKỹ năng: ${career.skills}\nThách thức: ${career.challenge}\nBước thử nhỏ: ${career.next_step}`).join('');
}
function messageRow(message,index=0) {
  const row = document.createElement('article'); row.className = `message-row ${message.role}`;
  const body = document.createElement('div'); body.className = 'message-body';
  const label = document.createElement('span'); label.className = 'message-label'; label.textContent = 'Bạn';
  const bubble = document.createElement('div'); bubble.className = 'message-bubble';
  if (message.role === 'assistant') markdown(bubble, message.content,message.sources);
  else bubble.textContent = message.request_id && message.request_id === active?.messages?.[0]?.survey?.analysis_request_id
    ? 'Em đã hoàn thành khảo sát và muốn khám phá những hướng nghề đáng tìm hiểu.' : message.content;
  if (message.recommendations?.length) {
    const cards = document.createElement('div'); cards.className = 'recommendations';
    for (const [index, career] of message.recommendations.entries()) {
      const card = document.createElement('section'); card.className = 'career-recommendation';
      const name = document.createElement('h3'); name.textContent = `${String(index+1).padStart(2,'0')} · ${career.name}`; card.append(name);
      for (const [key, title] of [['reason','Vì sao đáng khám phá'], ['skills','Kỹ năng'], ['challenge','Thách thức'], ['next_step','Bước thử nhỏ']]) {
        if (!career[key]) continue;
        const paragraph = document.createElement('p'); if (key === 'challenge') paragraph.className = 'challenge';
        const strong = document.createElement('strong'); strong.textContent = title + ': '; paragraph.append(strong, document.createTextNode(career[key])); card.append(paragraph);
      }
      cards.append(card);
    }
    bubble.append(cards);
  }
  if(message.role==='user')body.append(label);
  body.append(bubble);

  if(message.sources?.length){
    const details=document.createElement('details'),summary=document.createElement('summary');summary.textContent='Nguồn tra cứu · đoạn trích, chưa đọc toàn trang';details.className='source-list';details.append(summary);
    for(const source of message.sources){
      try{const url=new URL(source.url);if(url.protocol!=='https:'||url.username||url.password)continue;
        const a=document.createElement('a');a.href=url.href;a.textContent=source.title+' · '+source.domain;a.target='_blank';a.rel='noopener noreferrer';
        const p=document.createElement('p');p.textContent=source.supporting_excerpt;
        const meta=document.createElement('small');meta.textContent=`Truy xuất: ${source.retrieved_at}${source.published_at?' · Xuất bản: '+source.published_at:''}${source.target_year?' · Năm cần đối chiếu: '+source.target_year:''}`;
        if(source.temporal_relation==='not_established')meta.textContent+=' · Chưa xác lập dữ liệu theo năm yêu cầu';
        details.append(a,meta,p);
      }catch{}
    }body.append(details);
  }
  if(message.mode==='demo'){const note=document.createElement('p');note.className='quiet-note';note.textContent='Trả lời mẫu · chưa gọi DeepSeek';body.append(note);}
  if (message.role === 'assistant') {
    const navigation=navigationButtons(message.navigation_actions,persistJourney);
    if(navigation)body.append(navigation);
    const actions = document.createElement('div'); actions.className = 'message-actions';
    const copy = document.createElement('button'); copy.textContent = '▣ Sao chép';
    copy.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(plainMessage(message)); copy.textContent = '✓ Đã sao chép'; setTimeout(() => { copy.textContent = '▣ Sao chép'; }, 1800); }
      catch { notice('Trình duyệt chưa cho phép sao chép. Bạn có thể chọn đoạn văn bản để sao chép.'); }
    });
    actions.append(copy);
    body.append(actions);
  }
  row.append(body);if(message.role==='assistant')prepareMobileAnswer(row,`${active?.id||'current'}:${message.request_id||index}`,message.sources||[]);return row;
}
function renderMessages() {
  const list = $('#messages'); list.replaceChildren();
  const greetingOnly=active&&active.messages.length===1&&!active.messages[0].survey;
  $('#welcome').hidden=needsSurvey()||Boolean(active&&!greetingOnly);list.hidden=!active;
  $('#draft-recovery').hidden=needsSurvey()||!previousDrafts.has(active?.id);
  if (active) {
    active.messages.forEach((message,index)=>{
      list.append(messageRow(message,index));
      if(index===0 && active.messages[0].survey && !needsSurvey()){
        const resultRow=surveyResult({result:completedAnalysis(active),job:active.messages[0].analysis_job,
          busy:analysisRequests.has(analysisKey(active.id)),error:analysisFailures.get(analysisKey(active.id)),onRetry:()=>runAnalysis(active.id,true),beforeOpen:persistJourney});
        prepareMobileAnswer(resultRow,`${active.id}:survey`);list.append(resultRow);
      }
    });
    if (pending && pending.session_id === active.id && !active.messages.some((item) => item.request_id === pending.request_id)) list.append(messageRow({role:'user', content:pending.message}));
  }
  $('#session-note').textContent = active ? active.remember ? 'Lịch sử đã bật · Bạn có thể xóa bất cứ lúc nào.' : (config?.is_guest?'Phiên khách · lưu tạm, chưa gắn tài khoản.':'Đã gắn tài khoản · đang lưu tạm, chưa bật lưu lâu dài.') : 'Một góc trò chuyện riêng, theo nhịp của bạn.';
  $('#keep-conversation').hidden=!active||active.remember||config?.is_guest;
  const context = active?.messages?.[0]?.career_context;
  const journey=active?.messages?.[0]?.exploration_journey;
  if(journey?.current)$('#session-note').textContent+=' · Vừa khám phá: '+(journey.current_name||journey.current)+' (chưa là lựa chọn nghề)';
  if (context?.mode === 'career_exploration') $('#session-note').textContent += ` · Tìm hiểu: ${context.career_name || context.career_id}`;
  const storyReturn=context?.mode==='career_exploration' ? storyQuestion(context.career_id,active.id) : null;
  if (storyReturn) {
    const back=document.createElement('a');back.href=storyReturn.path;back.textContent=' · '+(storyReturn.label || 'Quay lại tình huống trong truyện')+' ↗';
    $('#session-note').append(back);
  }
  if (context?.mode === 'career_exploration' && active.messages[0].survey && active.messages.length === 1 && !$('#message-input').value) {
    prepareExplorationDraft(null,{ifUntouched:true}).catch(error=>notice(failure(error)));
  }
  renderSurvey();
  list.hidden = !active || needsSurvey() || greetingOnly;
  renderHistory();
  if (active && !needsSurvey()) scrollBottom(); else $('#chat-scroll').scrollTop = 0;
}
let preparedCreation=null;
async function requestNewSession() {
  const source=surveyFlow.sourceID(),body={remember:$('#remember-chat').checked,...(entryContext||{}),...(source?{survey_source_id:source}:{})};
  try{return await jsonAPI('/api/ai/sessions',{method:'POST',body:JSON.stringify(body)});}
  catch(error){if(error.code!=='SURVEY_CONTEXT_UNAVAILABLE'||!source)throw error;surveyFlow.clearSource();delete body.survey_source_id;return jsonAPI('/api/ai/sessions',{method:'POST',body:JSON.stringify(body)});}
}
async function createSession() {
  if (active) return active;
  if (creation) return creation;
  const epoch = identityEpoch;
  const task=(async()=>{
    const prepared=preparedCreation;preparedCreation=null;
    const ready=prepared?await prepared:null;
    if(ready?.error)throw ready.error;
    const data=ready?.data||await requestNewSession();
    if (epoch !== identityEpoch) throw new Error('Phiên đăng nhập đã thay đổi.');
    const savedOpening=ownerVerified?loadOpeningDraft(user.uid,openingEntry(),data.session.id):null;
    if(savedOpening!==null&&!inputRevision&&!$('#message-input').value){$('#message-input').value=savedOpening;inputRevision++;editedDuringOpening=true;}
    active = data.session; selectedSession=active.id;stagedSession=null; entryContext = null; pending = null;
    surveyFlow.restore(active,{careerEntry:Boolean(entryCareer)});
    if(!needsSurvey())await surveyFlow.legacySkip();
    upsertSession(active);rememberActive();renderMessages();persistJourney();clearOpeningDraft(user.uid);return active;
  })();
  creation=task;
  try{return await task;}finally{if(creation===task)creation=null;}
}
async function startChat(prompt = '') {
  if (busy || !user || !config) return;
  cancelMic();
  busy = true; phase='creating'; updateControls(); notice('Đang tạo cuộc trò chuyện…');
  if(prompt){$('#message-input').value=prompt;inputRevision++;editedDuringOpening=true;resizeInput();keepOpeningDraft();}
  try {
    await createSession();
    notice();
  } catch (error) { notice(failure(error)); }
  finally { busy = false;phase='idle'; updateControls(); if (active) $('#message-input').focus(); }
}
async function loadSession(id, preloaded = null,{opening=false}={}) {
  if (!user || (!user.server_guest && auth?.currentUser?.uid!==user.uid)) {
    const target=loginURL();persistJourney();clearPrivateUI();location.replace(target);return;
  }
  if (busy && phase!=='loading') return notice('Đợi Bee AI trả lời xong rồi mở cuộc trò chuyện khác nhé.');
  if(loadingSession===id)return;
  cancelMic(); persistJourney();
  navigationAbort?.abort();const ticket=++navigation;
  const controller=new AbortController();navigationAbort=controller;loadingSession=id;selectedSession=id;
  notice('Đang mở cuộc trò chuyện…'); pending = null; busy = true; phase='loading';
  const savedCache=cachedSession(id),revisionAtLoad=inputRevision,openingText=opening?$('#message-input').value:'';
  active=null;stagedSession=null;if(!opening){$('#message-input').value='';editedDuringOpening=false;}renderMessages();updateControls();
  if(window.innerWidth<=760)setSidebar(false);
  const epoch = identityEpoch;
  try {
    const prepared = !savedCache && preloaded ? await preloaded : null;
    if (prepared?.error) throw prepared.error;
    const data = savedCache ? {session:savedCache} : prepared?.data || await jsonAPI(`/api/ai/sessions/${id}`,{signal:controller.signal});
    if (epoch !== identityEpoch || ticket!==navigation) return;
    active = data.session;
    if(!savedCache)cacheSession(active);
    const saved=loadDraft(user.uid,active.id);
    pending=saved?.pending&&!active.messages.some(m=>m.role==='assistant'&&m.request_id===saved.pending.request_id)?saved.pending:null;
    if (saved?.explorationPrepared) preparedQuestions.add(active.id);
    if(saved?.preparedCareer)preparedCareers.set(active.id,saved.preparedCareer);
    if(saved?.previous_message)previousDrafts.set(active.id,saved.previous_message);
    surveyFlow.restore(active,{careerEntry:Boolean(entryCareer)});
    if(!needsSurvey())await surveyFlow.legacySkip();
    if(epoch!==identityEpoch||ticket!==navigation)return;
    const savedOpening=ownerVerified?loadOpeningDraft(user.uid,openingEntry(),id):null;
    if(inputRevision===revisionAtLoad)$('#message-input').value=opening&&editedDuringOpening?openingText:openingText||(savedOpening!==null?savedOpening:saved?.message||'');
    rememberActive();renderMessages();resizeInput();persistJourney();clearOpeningDraft(user.uid);
    notice(pending?'Tin nhắn đang chờ xác nhận. Bạn có thể thử gửi lại với cùng mã yêu cầu.':'',Boolean(pending));
    // Opening a conversation is read-only; analysis starts only on survey submit or explicit retry.
    if (window.innerWidth <= 760) setSidebar(false);
  } catch (error) { if(ticket===navigation && epoch===identityEpoch && error.name!=='AbortError'){sessionCache.delete(id);notice(failure(error));} }
  finally { if(ticket===navigation && epoch===identityEpoch){busy = false;phase='idle';loadingSession=null;navigationAbort=null;updateControls();} }
}
function freshChat() {
  if (!user || !config) return;
  if (busy && phase!=='loading') return notice('Đợi Bee AI trả lời xong rồi bắt đầu cuộc trò chuyện mới nhé.');
  persistJourney();navigation++;navigationAbort?.abort();navigationAbort=null;loadingSession=null;selectedSession=null;busy=false;phase='idle';
  cancelMic();
  active = null; entryContext = null; pending = null;stagedSession=null;openingFailed=false;editedDuringOpening=false;clearOpeningDraft(user.uid); forgetJourney(user?.uid); rememberActive();surveyFlow.restore(null);
  $('#message-input').value = ''; $('#remember-chat').checked = false; notice(); renderMessages(); resizeInput(); updateControls();
  if (window.innerWidth <= 760) setSidebar(false);
}
async function send(retry = false) {
  if (!user || !config || openingInProgress || openingFailed || needsSurvey() || busy || ['listening','transcribing','starting-mic'].includes(phase)) return;
  const text = retry && pending ? pending.message : $('#message-input').value.trim();
  if (!text || !config.configured) return;
  if(config.is_guest && guestQuota?.remaining===0 && !retry){notice(`Bạn đã dùng hết ${guestQuota.limit} câu hỏi. Đăng nhập Google hoặc email để tiếp tục nhé.`);updateControls();return;}
  if (text.length > 2000) return notice('Mỗi tin nhắn tối đa 2.000 ký tự nhé.');
  notice(); busy = true; phase = 'thinking'; updateControls();
  const epoch = identityEpoch;
  try {
    await createSession();
    if (needsSurvey()) return;
    if (!retry || !pending) pending = {session_id:active.id, request_id:text === analysisMessage && active.messages[0]?.survey ? active.messages[0].survey.analysis_request_id : crypto.randomUUID(), message:text};
    const request = {...pending}; renderMessages();
    $('#message-input').value = ''; resizeInput();
    const data = await jsonAPI('/api/ai/chat', {method:'POST', body:JSON.stringify(request)});
    if (epoch !== identityEpoch || active?.id !== request.session_id) return;
    active = data.session; pending = null; upsertSession(active);persistJourney(); renderMessages();
    if(data.guest_quota) guestQuota=data.guest_quota;
    busy = false; phase = 'idle'; updateControls();
  } catch (error) {
    if (epoch !== identityEpoch) return;
    notice(failure(error), Boolean(pending));
    // Giữ mã request khi thử lại để backend không tạo tin nhắn trùng.
  } finally {
    if (epoch === identityEpoch) { busy = false; phase = 'idle'; updateControls(); $('#message-input').focus(); }
  }
}
function resizeInput() {
  const input = $('#message-input');
  const ceiling = Math.min(130, Math.max(64, (window.visualViewport?.height || window.innerHeight) * .24));
  input.style.height = 'auto';
  input.style.height = `${Math.min(input.scrollHeight, ceiling)}px`;
  updateControls();
}

// Điều chỉnh bố cục theo vùng nhìn thấy khi bàn phím điện thoại mở.
// Không can thiệp luồng gửi tin, mic hoặc trạng thái hội thoại.
function syncChatViewport() {
  const viewport = window.visualViewport;
  $('#message-input').placeholder=mobileChat.matches?'Nhắn cho Bee AI…':desktopInputPlaceholder;
  const scroll=$('#chat-scroll'),keepTail=document.activeElement===$('#message-input')&&scroll.scrollHeight-scroll.scrollTop-scroll.clientHeight<80;
  if (window.innerWidth <= 760 && viewport && viewport.scale === 1) {
    document.body.style.setProperty('--chat-viewport-height', `${Math.round(viewport.height)}px`);
    document.body.style.setProperty('--chat-viewport-top', `${Math.round(viewport.offsetTop)}px`);
  } else {
    document.body.style.removeProperty('--chat-viewport-height');
    document.body.style.removeProperty('--chat-viewport-top');
  }
  resizeInput();
  if(keepTail)requestAnimationFrame(scrollBottom);
}
let viewportFrame;
const desktopInputPlaceholder=$('#message-input').placeholder;
function scheduleViewportLayout() {
  cancelAnimationFrame(viewportFrame);
  viewportFrame = requestAnimationFrame(syncChatViewport);
}
window.addEventListener('resize', scheduleViewportLayout);
window.visualViewport?.addEventListener('resize', scheduleViewportLayout);
window.visualViewport?.addEventListener('scroll', scheduleViewportLayout);
syncChatViewport();
mobileChat.addEventListener('change',renderGuestQuota);
$('#mobile-account').addEventListener('click',()=>{
  if(config?.is_guest){if(!busy){persistJourney();$('#guest-login').click();}return;}
  setSidebar(true);$('#user-name').tabIndex=-1;$('#user-name').focus({preventScroll:true});
});

function cancelMic() {
  micTurn++; transcriptAbort?.abort(); transcriptAbort = null;
  recorder?.stop(true); recorder = null;
  if (['starting-mic', 'listening', 'transcribing'].includes(phase)) phase = 'idle';
  updateControls();
}

async function beginMic() {
  if (busy || !micMode || phase === 'starting-mic' || phase === 'transcribing') return;
  if (phase === 'listening') { recorder?.stop(false); return; }
  const turn = ++micTurn, epoch = identityEpoch, before = $('#message-input').value.trim();
  const current = () => recorder === instance && turn === micTurn && epoch === identityEpoch;
  const finish = () => { recorder = null; phase = 'idle'; transcriptAbort = null; updateControls(); $('#message-input').focus(); };
  const putText = text => {
    const joined = [before, text].filter(Boolean).join(' ');
    $('#message-input').value = joined.slice(0, 2000); finish(); resizeInput();
    notice(joined.length > 2000 ? 'Văn bản đã đạt giới hạn 2.000 ký tự. Bạn kiểm tra và sửa trước khi gửi.' : 'Đã nhận diện tiếng Việt. Bạn kiểm tra và sửa lời nói trước khi bấm Gửi.');
  };
  const callbacks = {
    onStart() { if (current()) { phase = 'listening'; updateControls(); } },
    onStatus(text) { if (current()) $('#mic-status-text').textContent = text; },
    async onComplete(result) {
      if (!current()) return;
      if (typeof result === 'string') { putText(result); return; }
      phase = 'transcribing'; $('#mic-status-text').textContent = 'Đang chuyển lời nói thành chữ bằng Google…'; updateControls();
      const controller = new AbortController(); transcriptAbort = controller;
      try {
        const data = await jsonAPI('/api/voice/transcribe', {method:'POST', body:result, headers:{'Content-Type':'audio/wav'},
          signal:AbortSignal.any([controller.signal, AbortSignal.timeout(45000)])});
        if (current()) putText(data.transcript);
      } catch (error) {
        if (current()) {
          finish(); notice(failure(error));
          if ([502, 503].includes(error.status) && window.isSecureContext && (window.SpeechRecognition || window.webkitSpeechRecognition)) micMode = 'browser';
        }
      }
    },
    onEmpty() { if (current()) { finish(); notice('Mic chưa nghe thấy lời nói. Bạn thử lại hoặc gõ câu hỏi nhé.'); } },
    onError(error) { if (current()) { finish(); notice(error.name === 'NotAllowedError' ? 'Bạn chưa cho phép micro. Có thể bật quyền rồi thử lại.' : failure(error)); } }
  };
  const instance = micMode === 'google' ? new GoogleMic(callbacks) : new BrowserMic(callbacks);
  recorder = instance; phase = 'starting-mic'; $('#mic-status-text').textContent = 'Đang xin quyền micro…'; notice(); updateControls();
  try { await instance.start(); }
  catch (error) { if (current()) { finish(); notice(error.name === 'NotAllowedError' ? 'Bạn chưa cho phép micro. Có thể bật quyền rồi thử lại.' : failure(error)); } }
}

function askAction({title, description, value = null, confirm = 'Xác nhận'}) {
  $('#action-title').textContent = title; $('#action-description').textContent = description;
  $('#rename-label').hidden = value === null; $('#rename-input').hidden = value === null;
  $('#rename-input').required = value !== null; $('#rename-input').value = value || '';
  $('#confirm-action').textContent = confirm; $('#action-error').textContent = '';
  $('#action-dialog').showModal();
  if (value !== null) { $('#rename-input').focus(); $('#rename-input').select(); }
  return new Promise((resolve) => { actionResolve = resolve; });
}
async function renameSession(item) {
  if (busy) return;
  const title = await askAction({title:'Đặt tên cho cuộc trò chuyện', description:'Một cái tên giúp bạn dễ tìm lại hành trình của mình.', value:item.title, confirm:'Lưu tên'});
  if (!title) return;
  try {
    const data = await jsonAPI(`/api/ai/sessions/${item.id}`, {method:'PATCH', body:JSON.stringify({title})});
    if (active?.id === item.id) active.title = data.session.title;
    upsertSession(data.session);
  } catch (error) { notice(failure(error)); }
}
async function deleteSession(item) {
  if (busy) return;
  const confirmed = await askAction({title:'Xóa cuộc trò chuyện này?', description:'Tin nhắn, khảo sát và ngữ cảnh của phiên này sẽ bị xóa, không thể khôi phục.', confirm:'Xóa cuộc trò chuyện'});
  if (!confirmed) return;
  try {
    await api(`/api/ai/sessions/${item.id}`, {method:'DELETE'});
    if (active?.id === item.id) freshChat();
    sessionCache.delete(item.id);sessions=sessions.filter(s=>s.id!==item.id);historyRevision++;renderHistory();
  } catch (error) { notice(failure(error)); }
}
function completedAnalysis(row) {
  return row?.messages?.[0]?.analysis_job?.result || [...(row?.messages||[])].reverse().find(m=>m.survey_analysis)?.survey_analysis;
}
async function runAnalysis(id,retry=false,show=false) {
  const epoch=identityEpoch,key=analysisKey(id);
  if(!config?.automatic_analysis||active?.id!==id||needsSurvey())return;
  if(analysisRequests.has(key))return analysisRequests.get(key);
  if(!retry&&(completedAnalysis(active)||active.messages[0].analysis_job?.status==='failed'))return;
  const task=(async()=>{
    await Promise.resolve();updateControls();analysisFailures.delete(key);renderMessages();
    try{
      const requestId=active?.messages?.[0]?.survey?.analysis_request_id;
      let result=await jsonAPI(`/api/ai/sessions/${id}/analysis`,{method:'POST',body:JSON.stringify({retry,...(requestId?{request_id:requestId}:{})})});
      const deadline=Date.now()+95000;
      while(result.status==='processing'&&Date.now()<deadline&&epoch===identityEpoch){
        await new Promise(resolve=>setTimeout(resolve,2500));
        result=await jsonAPI(`/api/ai/sessions/${id}/analysis`);
      }
      if(epoch!==identityEpoch)return;
      if(result.status==='failed'||result.status==='processing')analysisFailures.set(key,'Chưa thể phân tích lúc này. Bạn có thể thử lại.');
      const data=await jsonAPI(`/api/ai/sessions/${id}`);
      if(epoch===identityEpoch&&active?.id===id){
        const job=data.session.messages[0].analysis_job;
        if(job)active={...active,messages:[{...active.messages[0],analysis_job:job},...active.messages.slice(1)]};
        cacheSession(active);renderMessages();
        if(result.status==='completed')notice('Phân tích khảo sát đã có trong cuộc trò chuyện. Bạn có thể hỏi tiếp.');}
    }catch(error){if(epoch===identityEpoch&&active?.id===id){analysisFailures.set(key,failure(error));notice(failure(error));}}
    finally{
      analysisRequests.delete(key);
      if(epoch===identityEpoch&&active?.id===id){updateControls();renderMessages();}
    }
  })();analysisRequests.set(key,task);updateControls();return task;
}

function clearPrivateUI() {
  analysisRequests.clear();analysisFailures.clear();
  navigation++;navigationAbort?.abort();navigationAbort=null;loadingSession=null;selectedSession=null;sessionCache.clear();creation=null;preparedCreation=null;stagedSession=null;ownerVerified=false;inputRevision++;editedDuringOpening=false;
  identityEpoch++; entryContext = null; cancelMic(); surveyFlow.clear(); preparedQuestions.clear();preparedCareers.clear();previousDrafts.clear(); $('#career-survey').hidden = true;
  $('#survey-answer').value = '';
  $('#survey-suggestions').replaceChildren();
  $('#survey-question').textContent = '';
  active = null; pending = null; sessions = []; busy = false;
  $('#messages').replaceChildren(); $('#history-list').replaceChildren();
  $('#message-input').value = ''; $('#user-name').textContent = ''; $('#user-initial').textContent = '';
  document.querySelectorAll('dialog[open]').forEach((dialog) => dialog.close());
  $('#chat-app').hidden = true; $('#auth-loading').hidden = false;
}

$('#new-chat').addEventListener('click', freshChat);
$('#end-session').addEventListener('click', freshChat);
$('#history-search').addEventListener('input', renderHistory);
$('#open-sidebar').addEventListener('click', () => {setSidebar(true);if(window.innerWidth>760)$('#history-search').focus({preventScroll:true});});
$('#close-sidebar').addEventListener('click', () => setSidebar(false));
$('#drawer-backdrop').addEventListener('click', () => setSidebar(false));
document.addEventListener('keydown', (event) => { if (event.key === 'Escape' && $('#chat-sidebar').classList.contains('open')) setSidebar(false); });
$('#chat-sidebar').addEventListener('keydown', (event) => {
  if (event.key !== 'Tab' || window.innerWidth > 760 || !$('#chat-sidebar').classList.contains('open')) return;
  const buttons = [...$('#chat-sidebar').querySelectorAll('button:not(:disabled), a, input')].filter((element) => element.getClientRects().length);
  const first = buttons[0], last = buttons.at(-1);
  if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
  if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
});
matchMedia('(max-width:760px)').addEventListener('change', () => setSidebar(false));
$('#start-chat').addEventListener('click', () => surveyFlow.enterChat());
document.querySelectorAll('[data-prompt]').forEach((button) => button.addEventListener('click', () => surveyFlow.enterChat(button.dataset.prompt)));
$('#message-input').addEventListener('input', () => {inputRevision++;if(openingInProgress||['creating','loading'].includes(phase))editedDuringOpening=true;if(openingInProgress)surveyFlow.noteDraftIntent(); if (active?.messages?.[0]?.career_context?.mode==='career_exploration') preparedQuestions.add(active.id); resizeInput(); persistJourney(); });
$('#guest-login').addEventListener('click', event => {
  if (busy || ['starting-mic','listening','transcribing'].includes(phase)) { event.preventDefault(); return; }
  event.preventDefault();persistJourney();location.assign(loginURL());
});
window.addEventListener('pagehide', persistJourney);
window.addEventListener('laban:before-navigate', persistJourney);
window.addEventListener('pageshow', event=>{if(event.persisted)location.reload();});
$('#message-input').addEventListener('keydown', (event) => { if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) { event.preventDefault(); send(); } });
$('#message-form').addEventListener('submit', (event) => { event.preventDefault(); send(); });
$('#retry-send').addEventListener('click', () => send(true));
$('#microphone').addEventListener('click', beginMic);
$('#cancel-mic').addEventListener('click', cancelMic);
document.querySelectorAll('[data-close-dialog]').forEach((button) => button.addEventListener('click', () => button.closest('dialog').close()));
$('#action-dialog').addEventListener('close', () => { if (actionResolve) { actionResolve(false); actionResolve = null; } });
$('#action-form').addEventListener('submit', (event) => {
  event.preventDefault(); const value = $('#rename-input').hidden ? true : $('#rename-input').value.trim();
  if (!value) { $('#action-error').textContent = 'Bạn nhập tên cuộc trò chuyện nhé.'; return; }
  const resolve = actionResolve; actionResolve = null; $('#action-dialog').close(); resolve?.(value);
});
$('#delete-all-data').addEventListener('click', async () => {
  if (busy) return;
  const confirmed = await askAction({title:'Xóa lịch sử và dữ liệu của tôi?', description:'Dữ liệu tư vấn của danh tính đang đăng nhập, gồm hội thoại và dữ liệu cá nhân đã lưu trước đây, sẽ bị xóa khỏi máy chủ hiện tại. Hành động này không thể hoàn tác.', confirm:'Xóa dữ liệu của tôi'});
  if (!confirmed) return;
  try { await api('/api/ai/data', {method:'DELETE'}); freshChat();sessionCache.clear();sessions=[];surveyDrafts.clear();preparedQuestions.clear();analysisFailures.clear();historyRevision++;await refreshHistory(); notice('Đã xóa lịch sử và dữ liệu ghi nhớ của bạn.'); }
  catch (error) { notice(failure(error)); }
});
$('#logout').addEventListener('click', async () => {
  try { forgetJourney(user?.uid);if (!user?.server_guest) await sdk.signOut(auth); clearPrivateUI(); location.replace('/'); }
  catch (error) { notice(failure(error)); }
});

async function initialize() {
  // This is the existing public view. Private messages and send remain gated.
  surveyFlow.restore(null,{careerEntry:Boolean(entryCareer)||surveyFlow.rememberedEntry()});renderMessages();
  $('#auth-loading').hidden=true;document.body.dataset.chatState='opening';setSidebar(false);updateControls();
  const slow=setTimeout(()=>{
    $('#auth-loading p').textContent='Kết nối đang lâu hơn thường lệ. Bạn có thể chờ thêm hoặc thử lại.';
    $('#retry-connect').hidden=false;
  },12000);
  try {
    // Chỉ hỏi trạng thái Preview khi mở URL xem trước rõ ràng; Production không thêm request.
    if(new URLSearchParams(location.search).get('preview')==='1'){
      const preview=await fetch('/api/ai/preview-info',{cache:'no-store'}).then(r=>r.json());
      if(preview.read_only){
        config={configured:false,profile_enabled:false,is_guest:false,mode:'read_only'};
        $('#auth-loading').hidden=true;$('#chat-app').hidden=false;document.body.dataset.chatState='ready';
        $('#mode-banner').hidden=false;$('#mode-banner').textContent='PREVIEW CÁCH LY · Chỉ xem giao diện. AI, phân tích khảo sát và đăng nhập chưa bật vì thiếu môi trường thử riêng. Đây không phải AI demo hoặc kết quả DeepSeek thật.';
        $('#user-name').textContent='Preview cách ly';$('#user-initial').textContent='P';$('#account-caption').textContent='Không tạo tài khoản/phiên khách';
        renderMessages();updateControls();
        document.querySelectorAll('button:not(#open-sidebar):not(#close-sidebar),input,textarea,select').forEach(el=>el.disabled=true);
        setSidebar(false);return;
      }
    }
    try { ({auth, sdk} = await getFirebase()); user = await restoredUser(auth, sdk); }
    catch { /* Server guest works without Firebase configuration/network. */ }
    if (!user) user = await guestSession();
    markOpening('auth_ready');
    const owner = user.uid;
    if(currentJourney()?.uid!==owner)forgetJourney();
    if(auth && sdk) sdk.onAuthStateChanged(auth, (current) => {
      if (user?.server_guest ? current && !current.isAnonymous : !current || current.uid !== owner) {
        persistJourney();const target=loginURL();clearPrivateUI();location.replace(target);
      }
    });
    const entryURL = new URL(location.href),journey=currentJourney();
    const requested=entryURL.searchParams.get('conversation') ||
      (entryURL.searchParams.has('mode')&&journey?.uid===owner?journey.id:null);
    let previous; try { previous = sessionStorage.getItem(storageKey()); } catch { /* Storage is optional. */ }
    const initialSession = requested || (!entryURL.searchParams.has('mode') ? previous : null);
    keepOpeningDraft();surveyFlow.restore(null,{careerEntry:Boolean(entryCareer)});renderMessages();updateControls();
    // Both requests independently verify the same restored owner. Settled errors
    // are consumed by loadSession; a token/identity change still fails jsonAPI.
    const preloaded = /^[a-f0-9-]{36}$/i.test(initialSession||'')
      ? jsonAPI(`/api/ai/sessions/${initialSession}`).then(data=>({data}),error=>({error})) : null;
    if(!initialSession&&!needsSurvey()&&(entryURL.searchParams.has('mode')||entryURL.searchParams.get('start')==='1'||user.server_guest||user.isAnonymous)){
      if(entryURL.searchParams.has('mode'))entryContext={mode:entryURL.searchParams.get('mode'),...(entryURL.searchParams.get('career_id')?{career_id:entryURL.searchParams.get('career_id')}:{})};
      // Same authenticated POST and createSession single-flight; only network
      // work overlaps config. UI binds the result through the existing flow.
      const preparationEpoch=identityEpoch,preparationEntry=openingEntry();
      preparedCreation=requestNewSession().then(data=>{
        // Config can fail after a successful POST. Retain only the verified
        // owner's pointer so retry/reload reopens it instead of creating again.
        if(identityEpoch===preparationEpoch&&user?.uid===owner){
          stagedSession=data.session.id;keepOpeningDraft();bindOpeningDraft(owner,preparationEntry,data.session.id);
          try{sessionStorage.setItem(storageKey(),data.session.id);}catch{}
          rememberJourney(owner,data.session);
        }
        return {data};
      },error=>({error}));
    }
    refreshHistory().catch(error=>{markOpening('history_failed');if(user?.uid===owner)notice(failure(error));});
    const bootstrap=window.__labanBootstrapConfig;delete window.__labanBootstrapConfig;
    config = bootstrap?.uid===user.uid ? bootstrap.data : await jsonAPI('/api/ai/config');
    markOpening('config_ready');
    const openingDraft=ownerVerified?loadOpeningDraft(owner,openingEntry(),initialSession||stagedSession):null;
    if(openingDraft!==null&&!inputRevision&&!$('#message-input').value){$('#message-input').value=openingDraft;inputRevision++;editedDuringOpening=true;}
    keepOpeningDraft();
    if(config.task4_enabled===false&&!config.premium_ui_public){location.replace('/ai-career-advisor'+location.search+location.hash);return;}
    guestQuota = config.guest_quota;surveyFlow.restore(null,{careerEntry:Boolean(entryCareer)});
    micMode = config.microphone?.google && window.isSecureContext && navigator.mediaDevices?.getUserMedia && window.AudioContext ? 'google'
      : window.isSecureContext && (window.SpeechRecognition || window.webkitSpeechRecognition) ? 'browser' : null;
    $('#microphone').title = micMode === 'google' ? 'Nói tiếng Việt bằng Google Speech-to-Text; tự dừng sau 3 giây im lặng'
      : micMode === 'browser' ? 'Nói tiếng Việt bằng nhận diện của trình duyệt; tự dừng sau 3 giây im lặng' : 'Mic cần Chrome trên localhost hoặc HTTPS.';
    $('#user-name').textContent = config.is_guest ? 'Khách dùng thử' : user.displayName || 'Bạn';
    $('#account-caption').textContent = config.is_guest ? 'Khám phá cùng Bee' : 'Tài khoản của bạn';
    $('#user-initial').textContent = config.is_guest ? 'K' : [...(user.displayName || 'Bạn')][0].toLocaleUpperCase('vi');
    const banner = [];
    if (config.mode === 'demo') banner.push('BẢN DEMO · Câu trả lời mẫu để thử giao diện. Chưa kết nối DeepSeek và chưa phân tích năng lực.');
    else if (!config.configured) banner.push('Tư vấn tạm thời chưa sẵn sàng. Bạn có thể thử lại sau một chút.');
    if(micMode==='browser'&&!mobileChat.matches)banner.push('Mic dùng nhận diện giọng nói của trình duyệt. Cho phép sử dụng micro, kiểm tra chữ rồi gửi.');
    $('#mode-banner').hidden = !banner.length; $('#mode-banner').textContent = banner.join(' ');
    $('#auth-loading').hidden = true; $('#chat-app').hidden = false;document.body.dataset.chatState='ready';
    setSidebar(false);
    // Native links can be followed before the previous page's JS hydrates them.
    // Reuse a tab-local hint only for this verified owner; loadSession still GETs
    // the server's owned conversation. A hint never grants data access.
    if(requested && /^[a-f0-9-]{36}$/i.test(requested)) await loadSession(requested,preloaded,{opening:true});
    else if (entryURL.searchParams.has('mode')) {
      const mode = entryURL.searchParams.get('mode');
      const career_id = entryURL.searchParams.get('career_id');
      entryContext = {mode, ...(career_id ? {career_id} : {})};
      active = null; pending = null;
      if(!needsSurvey())await startChat();else{renderMessages();updateControls();}
      if (active) { const canonical=new URL(location.href);canonical.searchParams.delete('mode');canonical.searchParams.delete('career_id');history.replaceState(null,'',canonical); }
    }
    if (!active && !requested && previous) await loadSession(previous,initialSession===previous?preloaded:null,{opening:true});
    else renderMessages();
    const explored=entryURL.searchParams.get('career_id')||exploredCareer(user.uid,active?.id);
    if(active&&/^[a-z0-9-]{1,80}$/.test(explored||'')&&active.messages[0].exploration_journey?.current!==explored){
      const result=await jsonAPI(`/api/ai/sessions/${active.id}/exploration`,{method:'PUT',body:JSON.stringify({career_id:explored})});
      active=result.session;recordExploration(explored);cacheSession(active);renderMessages();
    }
    // Entry from an actual career profile bypasses the optional survey.
    // The public career fetch overlaps auth/config; its draft is bound only after owner/session verification.
    if(entryCareer&&active){await surveyFlow.legacySkip();await prepareExplorationDraft(entryCareer,{ifUntouched:true});}
    const url = new URL(location.href);
    if (url.searchParams.get('start') === '1' || config.is_guest) {
      // Đăng nhập mở ngay phiên tạm; chỉ lưu lâu dài khi có lựa chọn đồng ý.
      if (!active && !requested&&!needsSurvey()) await startChat();
      if (active) {
        const canonical=new URL(location.href);canonical.searchParams.delete('start');
        history.replaceState(null, '', canonical);
        $('#message-input').focus();
      }
    }
    updateControls();
    markOpening('opening_done');
  } catch (error) {
    openingFailed=true;$('#auth-loading').hidden=false;document.body.dataset.chatState='connecting';
    $('#auth-loading p').textContent = failure(error);
    $('#retry-connect').hidden=false;
    if (!$('#chat-app').hidden) notice(failure(error));
  } finally { openingInProgress=false;clearTimeout(slow);if(config?.mode!=='read_only')updateControls(); }
}
$('#restore-previous-draft').addEventListener('click',()=>{const text=previousDrafts.get(active?.id);if(text===undefined||busy)return;$('#message-input').value=text;previousDrafts.delete(active.id);preparedCareers.delete(active.id);const url=new URL(location.href);url.searchParams.delete('mode');url.searchParams.delete('career_id');history.replaceState(null,'',url);persistJourney();renderMessages();updateControls();resizeInput();});
$('#retry-connect').addEventListener('click',()=>{persistJourney();location.reload();});
updateControls();
initialize();

$('#keep-conversation').addEventListener('click',async()=>{
  if(!active||busy)return;const id=active.id,epoch=identityEpoch;
  const agreed=await askAction({title:'Lưu cuộc trò chuyện vào tài khoản?',description:'Giữ nguyên ID, khảo sát và tin nhắn để mở lại lần sau. Bạn có thể xóa sau này.',confirm:'Đồng ý lưu hội thoại'});
  if(!agreed||epoch!==identityEpoch||active?.id!==id)return;
  busy=true;updateControls();
  try{const data=await jsonAPI(`/api/ai/sessions/${id}/retain`,{method:'POST'});if(epoch===identityEpoch&&active?.id===id){active=data.session;upsertSession(active);renderMessages();}}
  catch(error){if(epoch===identityEpoch)notice(failure(error));}
  finally{if(epoch===identityEpoch){busy=false;updateControls();}}
});
