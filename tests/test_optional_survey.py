"""Real disposable loopback PostgreSQL; no Neon, production SQL or live providers."""
import os,json,unittest
os.environ['PYTHON_DOTENV_DISABLED']='1'
from pathlib import Path
from urllib.parse import quote
from unittest.mock import patch
from uuid import UUID
from fastapi import Request,Header,HTTPException
from fastapi.testclient import TestClient
from app import app
from advisor.routes import require_user
from advisor.store import get_store
from advisor.survey import SurveyInput,OPTIONS,QUESTIONS
from advisor.protection import server_guest
from postgres_fixture import LocalPostgres

class OptionalSurveyTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.pg=LocalPostgres().__enter__()
 @classmethod
 def tearDownClass(cls):cls.pg.__exit__(None,None,None)
 def setUp(self):
  connection=self.pg.schema();self.env=patch.dict(os.environ,{'DATABASE_URL':self.pg.url+'?options='+quote('-c search_path='+connection.schema_name),'AI_DEMO_MODE':'true','VERCEL':'','VERCEL_ENV':'','ADVISOR_CONTROLLED_ROLLOUT':'false'});self.env.start()
  self.old=app.dependency_overrides.get(require_user)
  def actor(request:Request,authorization:str|None=Header(default=None)):
   if authorization in ('Bearer test-one','Bearer test-two'):return {'uid':authorization.split('-')[-1],'provider':'password'}
   if authorization:raise HTTPException(401,'Synthetic test authentication')
   return server_guest(request)
  app.dependency_overrides[require_user]=actor
  self.client=TestClient(app,client=('127.0.0.1',1));self.auth={'Authorization':'Bearer test-one'}
 def tearDown(self):
  self.client.close();self.env.stop()
  if self.old:app.dependency_overrides[require_user]=self.old
  else:app.dependency_overrides.pop(require_user,None)
 def create(self,**kwargs):
  r=self.client.post('/api/ai/sessions',headers=self.auth,json=kwargs);self.assertEqual(r.status_code,201,r.text);return r.json()['session']
 def payload(self):return {'version':2,'choices':[0,1,2,3,4],'opinions':['Một ý kiến tổng hợp']*5,'rating':4,'feedback':'Góp ý kiểm thử riêng','consent':True}
 def test_canonical_five_questions_and_v2_validation(self):
  r=self.client.get('/api/ai/survey/questions');self.assertEqual(r.status_code,200);self.assertEqual(tuple(x['question'] for x in r.json()['items']),QUESTIONS)
  self.assertTrue(all(len(x['options'])==6 for x in r.json()['items']))
  p=SurveyInput(**self.payload());self.assertTrue(all(OPTIONS[i][n] in p.answers[i] for i,n in enumerate(p.choices)))
  for change in ({'consent':False},{'rating':True},{'rating':6},{'choices':[0]*4},{'opinions':['x'*401]*5},{'feedback':'x'*2001}):
   with self.subTest(change=list(change)),self.assertRaises(ValueError):SurveyInput(**{**self.payload(),**change})
 def test_consent_feedback_idempotency_and_new_session_inheritance(self):
  s=self.create();self.assertFalse(s['messages'][0]['survey_required']);url='/api/ai/sessions/'+s['id']+'/survey'
  first=self.client.put(url,headers=self.auth,json=self.payload());self.assertEqual(first.status_code,200,first.text)
  survey=first.json()['session']['messages'][0]['survey'];UUID(survey['response_id']);self.assertIn('+00:00',survey['completed_at']);self.assertEqual(survey['consent']['scope'],'conversation_only')
  again=self.client.put(url,headers=self.auth,json=self.payload());self.assertEqual(again.json()['session']['messages'][0]['survey'],survey)
  changed=self.client.put(url,headers=self.auth,json={**self.payload(),'rating':2});self.assertEqual(changed.status_code,409)
  inherited=self.create(survey_source_id=s['id']);copied=inherited['messages'][0]['survey'];self.assertEqual(copied['response_id'],survey['response_id']);self.assertNotEqual(copied['analysis_request_id'],survey['analysis_request_id']);self.assertFalse(inherited['messages'][0]['survey_required'])
 def test_foreign_source_and_cross_origin_cannot_read_or_write(self):
  s=self.create();self.client.put('/api/ai/sessions/'+s['id']+'/survey',headers=self.auth,json=self.payload())
  other={'Authorization':'Bearer test-two'}
  self.assertEqual(self.client.get('/api/ai/sessions/'+s['id'],headers=other).status_code,404)
  self.assertEqual(self.client.put('/api/ai/sessions/'+s['id']+'/survey',headers=other,json=self.payload()).status_code,404)
  self.assertEqual(self.client.post('/api/ai/sessions',headers=other,json={'survey_source_id':s['id']}).status_code,409)
  self.assertEqual(self.client.get('/api/ai/sessions',headers=other).json()['items'],[])
  self.assertEqual(self.client.post('/api/ai/sessions/'+s['id']+'/survey/skip',headers={**self.auth,'Origin':'https://elsewhere.invalid'}).status_code,403)
  self.assertEqual(self.client.put('/api/ai/sessions/'+s['id']+'/survey',headers={**self.auth,'Origin':'https://elsewhere.invalid'},json=self.payload()).status_code,403)
 def test_survey_later_preserves_messages_and_old_pending_can_skip(self):
  s=self.create();store=get_store();row=store.get('one',s['id']);row['messages'].extend([{'role':'user','content':'Nội dung đã có'},{'role':'assistant','content':'Trả lời đã có'}]);store.write('one',row)
  r=self.client.put('/api/ai/sessions/'+s['id']+'/survey',headers=self.auth,json=self.payload());self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['session']['messages'][1:],row['messages'][1:])
  old=self.create();row=store.get('one',old['id']);row['messages'][0]['survey_required']=True;store.write('one',row)
  r=self.client.post('/api/ai/sessions/'+old['id']+'/survey/skip',headers=self.auth);self.assertEqual(r.status_code,200);self.assertFalse(r.json()['session']['messages'][0]['survey_required']);self.assertEqual(r.json()['chat_quota_charge'],0)
 def test_guest_survey_does_not_charge_quota_and_remains_owner_scoped(self):
  r=self.client.post('/api/ai/guest/session');self.assertEqual(r.status_code,200)
  s=self.client.post('/api/ai/sessions',json={}).json()['session'];self.assertFalse(s['messages'][0]['survey_required'])
  self.assertEqual(self.client.get('/api/ai/config').json()['guest_quota']['remaining'],8)
  r=self.client.put('/api/ai/sessions/'+s['id']+'/survey',json=self.payload());self.assertEqual(r.status_code,200,r.text)
  self.assertEqual(self.client.get('/api/ai/config').json()['guest_quota']['remaining'],8)
  self.assertEqual(self.client.get('/api/ai/sessions/'+s['id'],headers=self.auth).status_code,404)
  self.assertEqual(self.client.get('/api/ai/career-profile').status_code,410)
