"""Request-local config connection reuse, no real database or provider calls."""
import os
os.environ['PYTHON_DOTENV_DISABLED']='1'
from contextlib import contextmanager
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app
from advisor.routes import require_user
from advisor.postgres_store import postgres_connection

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
