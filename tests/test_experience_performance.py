"""Request-local config connection reuse, no real database or provider calls."""
import os
os.environ['PYTHON_DOTENV_DISABLED']='1'
from contextlib import contextmanager
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app
from advisor.routes import require_user
from advisor.postgres_store import postgres_connection
import asyncio,json
import httpx
from advisor.performance import RequestPerformance,current

class Connection:
    def __init__(self):self.closed=False;self.depth=0;self.transactions=0
    @contextmanager
    def transaction(self):
        self.depth+=1;self.transactions+=1
        try:yield
        finally:self.depth-=1
    def execute(self,*args):pass
    def close(self):self.closed=True

def test_config_reuses_one_connection_for_auth_and_quota_but_never_another_request():
    opened=[]
    def connect(*a,**kw):
        c=Connection();opened.append(c);return c
    def actor():
        with postgres_connection() as c:assert c.depth==1
        return {'uid':'synthetic-guest','provider':'anonymous'}
    def quota(user):
        with postgres_connection() as c:assert c.depth==1
        return {'limit':8,'remaining':8,'used_questions':0}
    previous=app.dependency_overrides.get(require_user)
    app.dependency_overrides[require_user]=actor
    try:
        with patch.dict(os.environ,{'DATABASE_URL':'postgresql://unused.invalid/test'}),patch('advisor.postgres_store.psycopg.connect',side_effect=connect),patch('advisor.routes.guest_usage',side_effect=quota),TestClient(app) as client:
            for _ in range(2):
                r=client.get('/api/ai/config');assert r.status_code==200
                assert 'db_connections;desc="1"' in r.headers['server-timing']
                assert r.headers['cache-control']=='no-store'
                assert r.json()['guest_quota']['remaining']==8
        assert len(opened)==2 and all(c.closed and c.transactions==2 and c.depth==0 for c in opened)
    finally:
        if previous:app.dependency_overrides[require_user]=previous
        else:app.dependency_overrides.pop(require_user,None)

def test_completion_timing_preserves_payload_and_never_exposes_credentials():
    import deepseek_client
    client_type=httpx.AsyncClient
    payload={'model':'qa-model','stream':False,'messages':[{'role':'user','content':'synthetic'}]}
    async def respond(request):
        assert json.loads(request.content)==payload
        await asyncio.sleep(.01)
        return httpx.Response(200,json={'usage':{'prompt_tokens':5,'completion_tokens':9}})
    transport=httpx.MockTransport(respond)
    def client(**kwargs):return client_type(transport=transport,**kwargs)
    state=RequestPerformance();token=current.set(state)
    try:
        with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'synthetic-only','DEEPSEEK_BASE_URL':'https://qa.invalid'}),patch('deepseek_client.httpx.AsyncClient',side_effect=client):
            response=asyncio.run(deepseek_client.post_completion(payload))
        assert response.status_code==200 and state.values['llm_completion']>=10
        assert state.provider_calls==1 and state.prompt_tokens==5 and state.completion_tokens==9
        assert 'synthetic-only' not in state.header() and 'qa.invalid' not in state.header()
    finally:current.reset(token)
