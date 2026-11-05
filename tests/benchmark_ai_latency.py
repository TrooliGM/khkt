"""Repeatable local PG experiment: 80ms connection latency, synthetic model.
Not a Neon/DeepSeek/Firebase LIVE benchmark. No user conversations or cloud DDL.
"""
import os,sys,json,time,asyncio,statistics
from pathlib import Path
from urllib.parse import quote
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ['PYTHON_DOTENV_DISABLED']='1'
os.environ['LABAN_TEST_PG_BIN']='D:/khkt/artifacts/postgres-tools/pgsql/bin'
from postgres_fixture import LocalPostgres
from fastapi.testclient import TestClient
from app import app
import advisor.postgres_store as pgstore
import httpx
from uuid import uuid4

def run(label):
 rows=[]
 with LocalPostgres() as pg:
  c=pg.schema()
  with patch.dict(os.environ,{'DATABASE_URL':pg.url+'?options='+quote('-c search_path='+c.schema_name),'AI_DEMO_MODE':'true','VERCEL':'','VERCEL_ENV':''}):
   connect=pgstore.psycopg.connect
   def delayed(*a,**kw):time.sleep(.08);return connect(*a,**kw)
   with patch.object(pgstore.psycopg,'connect',side_effect=delayed),TestClient(app,client=('127.0.0.1',1)) as client:
    assert client.post('/api/ai/guest/session').status_code==200
    sid=client.post('/api/ai/sessions',json={}).json()['session']['id']
    for i in range(3):
     start=time.perf_counter();r=client.post('/api/ai/chat',json={'session_id':sid,'request_id':str(uuid4()),'message':'Chào Bee!'})
     assert r.status_code==200,r.status_code
     rows.append({'case':'first_observed' if i==0 else 'warm','ms':round((time.perf_counter()-start)*1000,1),'server_timing':r.headers['server-timing'],'quota':r.json()['guest_quota']})
    # Independent event-loop probe: slow synchronous owned read in a chat request
    # must not freeze another task on the same ASGI loop.
    async def concurrency():
     from advisor.postgres_adapter import PostgresConversationStore
     original=PostgresConversationStore.get;gaps=[];done=False
     def read(*a,**kw):time.sleep(.1);return original(*a,**kw)
     async def heartbeat():
      previous=time.perf_counter()
      while not done:
       await asyncio.sleep(.005);now=time.perf_counter();gaps.append((now-previous)*1000);previous=now
     async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app,client=('127.0.0.1',1)),base_url='http://testserver',cookies=dict(client.cookies)) as ac:
      task=asyncio.create_task(heartbeat())
      with patch.object(PostgresConversationStore,'get',read):
       r=await ac.post('/api/ai/chat',json={'session_id':sid,'request_id':str(uuid4()),'message':'Chào Bee!'})
      done=True;await task;assert r.status_code==200
     return round(max(gaps),1)
    max_gap=asyncio.run(concurrency())
 result={'label':label,'environment':'Real disposable loopback PostgreSQL + synthetic demo model, connect delay80ms; NOT LIVE providers','runs':rows,'median_ms':statistics.median(x['ms'] for x in rows),'event_loop_max_gap_ms_with_slow_owned_read':max_gap}
 target=Path(__file__).resolve().parents[1]/'artifacts'/('ai-latency-'+label+'.json');target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
 print(json.dumps(result))
if __name__=='__main__':run(sys.argv[1])
