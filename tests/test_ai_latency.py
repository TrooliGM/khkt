"""Request-scoped reuse must retain owner, rollback, quota and retry semantics."""
import os,asyncio,unittest
import copy,importlib.util,subprocess,sys
from pathlib import Path
from urllib.parse import quote
from unittest.mock import patch
from uuid import uuid4
import httpx
from fastapi.testclient import TestClient
from postgres_fixture import LocalPostgres
from app import app
from advisor.performance import current
from advisor.postgres_adapter import PostgresConversationStore

class ChatLatencySafetyTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.pg=LocalPostgres().__enter__()
 @classmethod
 def tearDownClass(cls):cls.pg.__exit__(None,None,None)
 def setUp(self):
  schema=self.pg.schema();self.env=patch.dict(os.environ,{'DATABASE_URL':self.pg.url+'?options='+quote('-c search_path='+schema.schema_name),'AI_DEMO_MODE':'false','DEEPSEEK_API_KEY':'synthetic-key-not-a-provider','VERCEL':'','VERCEL_ENV':''});self.env.start()
  self.client=TestClient(app,client=('127.0.0.1',1));assert self.client.post('/api/ai/guest/session').status_code==200
  self.sid=self.client.post('/api/ai/sessions',json={}).json()['session']['id'];self.connections=[]
 def tearDown(self):self.client.close();self.env.stop()
 async def completion(self,payload,*a,**kw):
  state=current.get();self.assertIsNotNone(state);self.assertFalse(state.db.closed)
  self.assertEqual(int(state.db.info.transaction_status),0,'No transaction or locks held over model I/O')
  self.connections.append(state.db)
  return httpx.Response(200,json={'choices':[{'finish_reason':'stop','message':{'content':'Nội dung tổng hợp kiểm thử, giữ **Markdown**.'}}]})
 def request(self,rid=None):return {'session_id':self.sid,'request_id':rid or str(uuid4()),'message':'Chào Bee!'}
 def test_one_connection_closed_and_no_sync_database_on_event_loop(self):
  original=PostgresConversationStore.get;loop_reads=[]
  def read(*a,**kw):
   try:asyncio.get_running_loop();loop_reads.append(True)
   except RuntimeError:pass
   return original(*a,**kw)
  with patch('advisor.graph.post_completion',side_effect=self.completion),patch.object(PostgresConversationStore,'get',read):
   for _ in range(2):
    r=self.client.post('/api/ai/chat',json=self.request());self.assertEqual(r.status_code,200,r.text)
    self.assertIn('db_connections;desc="1"',r.headers['server-timing']);self.assertIn('context_prompt;',r.headers['server-timing']);self.assertIn('persist_answer;',r.headers['server-timing'])
  self.assertFalse(loop_reads);self.assertEqual(len(self.connections),2);self.assertIsNot(*self.connections);self.assertTrue(all(c.closed for c in self.connections))
  self.assertEqual(self.client.get('/api/ai/config').json()['guest_quota']['remaining'],6)
 def test_provider_timeout_retry_and_duplicate_charge_once(self):
  request=self.request()
  async def disconnected_timeout(*a,**kw):
   current.get().db.close()
   raise httpx.ReadTimeout('synthetic')
  with patch('advisor.graph.post_completion',side_effect=disconnected_timeout):
   r=self.client.post('/api/ai/chat',json=request);self.assertEqual(r.status_code,504)
  self.assertEqual(self.client.get('/api/ai/config').json()['guest_quota']['remaining'],8)
  with patch('advisor.graph.post_completion',side_effect=self.completion) as model:
   first=self.client.post('/api/ai/chat',json=request);again=self.client.post('/api/ai/chat',json=request)
   self.assertEqual(first.status_code,200);self.assertTrue(again.json()['duplicate']);self.assertEqual(model.call_count,1)
  self.assertEqual(again.json()['guest_quota']['remaining'],7);self.assertTrue(all(c.closed for c in self.connections))
 def test_idle_disconnect_during_model_reconnects_before_atomic_save(self):
  async def disconnect(*a,**kw):
   response=await self.completion(*a,**kw);current.get().db.close();return response
  with patch('advisor.graph.post_completion',side_effect=disconnect):
   r=self.client.post('/api/ai/chat',json=self.request());self.assertEqual(r.status_code,200,r.text)
  self.assertIn('db_connections;desc="2"',r.headers['server-timing']);self.assertEqual(r.json()['guest_quota']['remaining'],7)
 def test_truncated_output_is_not_saved_or_charged(self):
  with patch('advisor.graph.post_completion',return_value=httpx.Response(200,json={'choices':[{'finish_reason':'length','message':{'content':'truncated'}}]})) as model:
   r=self.client.post('/api/ai/chat',json=self.request());self.assertEqual(r.status_code,502);self.assertEqual(model.call_count,2)
  self.assertEqual(self.client.get('/api/ai/config').json()['guest_quota']['remaining'],8)
  row=self.client.get('/api/ai/sessions/'+self.sid).json()['session'];self.assertEqual(len(row['messages']),1)
 def test_only_navigation_output_contract_changes_from_verified_baseline(self):
  from advisor import graph
  from advisor.store import empty_profile
  root=Path(__file__).resolve().parents[1];file=root/'artifacts/qa-baseline-graph.py'
  file.write_bytes(subprocess.check_output(['git','show','c8f2dde69447e5ca6ba1085e48d8af0ebe153d37:advisor/graph.py'],cwd=root))
  spec=importlib.util.spec_from_file_location('advisor._qa_baseline_graph',file);old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
  original_prompt=subprocess.check_output(['git','show','c8f2dde69447e5ca6ba1085e48d8af0ebe153d37:advisor/prompt.txt'],cwd=root).decode('utf8').replace('\r\n','\n')
  updated_prompt=(root/'advisor/prompt.txt').read_text(encoding='utf8')
  # Preserve every counselling/safety instruction outside the output protocol.
  self.assertEqual(original_prompt.split('TRẢ LỜI\n')[0],updated_prompt.split('TRẢ LỜI\n')[0])
  self.assertEqual(original_prompt.split('profile_updates là')[1],updated_prompt.split('profile_updates là')[1])
  folder=root/'artifacts/nav-contract-baseline';folder.mkdir(exist_ok=True)
  (folder/'prompt.txt').write_text(original_prompt,encoding='utf8');old.__file__=str(folder/'graph.py')
  payloads=[]
  async def capture(payload,*a,**kw):
   payloads.append(copy.deepcopy(payload));return httpx.Response(200,json={'choices':[{'finish_reason':'stop','message':{'content':'Trả lời tổng hợp kiểm thử.'}}]})
  state={'uid':'synthetic-owner','session_id':'synthetic-session','message':'Chào Bee!','profile':empty_profile(),'session':{'messages':[],'summary':''},'history':[],'careers':'[]','retrieval':{'status':'not_needed','sources':[]}}
  with patch.object(old,'post_completion',side_effect=capture),patch.object(graph,'post_completion',side_effect=capture):
   asyncio.run(old.generate_response_with_retry(state));asyncio.run(graph.generate_response_with_retry(state))
  self.assertEqual(len(payloads),2)
  before,after=payloads
  self.assertEqual(before['messages'][0]['content'],original_prompt)
  self.assertEqual(after['messages'][0]['content'],updated_prompt)
  def unaffected(payload):
   payload=copy.deepcopy(payload)
   payload['messages']=[m for i,m in enumerate(payload['messages']) if i and not m['content'].startswith('ĐIỀU HƯỚNG NỘI BỘ LA BÀN:')]
   return payload
  # Same provider/model/token budget, source/survey/personalization policy,
  # history and current question. Separate tests exercise stricter navigation schema.
  self.assertEqual(unaffected(before),unaffected(after))
