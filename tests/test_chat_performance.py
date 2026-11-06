"""Real local PostgreSQL; no provider requests or Production connection strings."""
import os,re,unittest
import psycopg
import io,json
from contextlib import redirect_stdout
from uuid import uuid4
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from unittest.mock import patch
from fastapi import HTTPException
from fastapi.testclient import TestClient
from app import app
from advisor import postgres_store as pg
from advisor.postgres_adapter import PostgresConversationStore
from advisor.performance import current,RequestPerformance
from postgres_fixture import LocalPostgres

class NavigationStorageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.cluster=LocalPostgres().__enter__()
    @classmethod
    def tearDownClass(cls):cls.cluster.__exit__(None,None,None)
    def setUp(self):
        connection=self.cluster.schema()
        self.env=patch.dict(os.environ,{'DATABASE_URL':self.cluster.url+'?options='+quote('-c search_path='+connection.schema_name),'AI_DEMO_MODE':'true','VERCEL':''})
        self.env.start();self.client=TestClient(app,client=('127.0.0.1',1))
    def tearDown(self):self.client.close();self.env.stop()
    def test_one_connection_per_navigation_request_and_no_provider(self):
        with patch('advisor.graph.post_completion') as provider:
            self.assertEqual(self.client.post('/api/ai/guest/session').status_code,200)
            ids=[]
            for _ in range(5):
                r=self.client.post('/api/ai/sessions',json={'remember':False})
                self.assertEqual(r.status_code,201,r.text);ids.append(r.json()['session']['id'])
                self.assertIn('db_connections;desc="1"',r.headers['server-timing'])
            for sid in ids:
                r=self.client.get('/api/ai/sessions/'+sid)
                self.assertEqual(r.status_code,200);self.assertIn('db_connections;desc="1"',r.headers['server-timing'])
            r=self.client.get('/api/ai/sessions');self.assertEqual(len(r.json()['items']),5)
            self.assertIn('db_connections;desc="1"',r.headers['server-timing'])
            self.assertNotIn('postgresql',r.headers['server-timing']);provider.assert_not_called()
    def test_union_owner_expiry_and_saved_priority(self):
        store=PostgresConversationStore();saved=store.create('owner',True);temp=store.create('owner',False)
        for s in [saved,temp]:
            self.assertEqual(store.get('owner',s['id'])['remember'],s['remember'])
            with self.assertRaises(HTTPException):store.get('other',s['id'])
        with pg.postgres_connection() as db:db.execute("UPDATE advisor_temporary_sessions SET expires_at=NOW()-INTERVAL '1 second' WHERE id=%s",(temp['id'],))
        self.assertEqual(len(store.list('owner')),1)
        with self.assertRaises(HTTPException):store.get('owner',temp['id'])
    def test_reuse_transactions_rollback_and_cleanup(self):
        state=RequestPerformance(reuse=True);token=current.set(state)
        try:
            store=PostgresConversationStore();s=store.create('owner',True)
            conn=state.db
            with self.assertRaises(ValueError):
                with pg.postgres_connection() as db:
                    db.execute('UPDATE advisor_sessions SET title=%s WHERE id=%s',('not committed',s['id']))
                    raise ValueError('rollback test')
            self.assertEqual(store.get('owner',s['id'])['title'],s['title'])
            self.assertIs(conn,state.db);self.assertEqual(state.connections,1)
            self.assertEqual(int(conn.info.transaction_status),0)
            state.close();self.assertTrue(conn.closed)
        finally:state.close();current.reset(token)
    def test_capacity_guard_serializes_concurrent_creates(self):
        store=PostgresConversationStore()
        with pg.postgres_connection() as db:
            db.execute("""INSERT INTO advisor_sessions SELECT 'capacity-'||i,'capacity','Old','0','0','[]','{}','' FROM generate_series(1,99) AS i""")
        def create(_):
            try:store.create('capacity',False);return 201
            except HTTPException as e:return e.status_code
        with ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(create,range(2))),[201,409])
        self.assertEqual(len(store.list('capacity')),100)
    def test_pipeline_startup_flushes_settings_and_keeps_nested_rollback(self):
        state=RequestPerformance(reuse=True);token=current.set(state)
        try:
            with pg.postgres_connection() as db:
                self.assertEqual(int(db.pgconn.pipeline_status),0)
                for key,value in [('statement_timeout','10s'),('lock_timeout','3s'),('idle_in_transaction_session_timeout','15s')]:
                    self.assertEqual(db.execute('SELECT current_setting(%s) AS value',(key,)).fetchone()['value'],value)
                db.execute("INSERT INTO advisor_sessions VALUES ('nested','owner','outer','0','0','[]','{}','')")
                with self.assertRaises(ValueError):
                    with pg.postgres_connection() as nested:
                        self.assertIs(nested,db)
                        nested.execute("UPDATE advisor_sessions SET title='inner' WHERE id='nested'")
                        raise ValueError('rollback inner')
                self.assertEqual(db.execute("SELECT title FROM advisor_sessions WHERE id='nested'").fetchone()['title'],'outer')
            self.assertEqual(int(state.db.info.transaction_status),0)
            self.assertIn('db_transaction_start',state.values)
        finally:state.close();current.reset(token)
    def test_startup_failure_never_yields_and_connection_can_recover(self):
        state=RequestPerformance(reuse=True);token=current.set(state)
        try:
            with pg.postgres_connection():pass
            original=state.db.execute;yielded=False
            def invalid_settings(query,*args,**kwargs):
                if 'set_config' in query:return original("SELECT set_config('statement_timeout','invalid',true)")
                return original(query,*args,**kwargs)
            with patch.object(state.db,'execute',invalid_settings):
                with self.assertRaises(psycopg.errors.InvalidParameterValue):
                    with pg.postgres_connection():yielded=True
            self.assertFalse(yielded)
            with pg.postgres_connection() as db:self.assertEqual(db.execute('SELECT 1 AS ok').fetchone()['ok'],1)
        finally:state.close();current.reset(token)
    def test_opt_in_trace_correlates_sql_and_never_logs_chat_or_identity(self):
        self.client.post('/api/ai/guest/session')
        sid=self.client.post('/api/ai/sessions',json={}).json()['session']['id'];rid=str(uuid4())
        output=io.StringIO()
        with patch.dict(os.environ,{'BEE_AI_TRACE_TIMING':'true'}),redirect_stdout(output):
            reply=self.client.post('/api/ai/chat',json={'session_id':sid,'request_id':rid,'message':'PRIVATE_QA_MESSAGE'})
        self.assertEqual(reply.status_code,200)
        self.assertEqual(reply.headers['x-bee-request-id'],rid)
        text=output.getvalue();rows=[json.loads(line) for line in text.splitlines()]
        self.assertTrue(rows);self.assertTrue(all(r['request_id']==rid for r in rows))
        self.assertNotIn('PRIVATE_QA_MESSAGE',text);self.assertNotIn(sid,text)
        self.assertNotIn('postgresql',text);self.assertNotIn('cookie',text.lower())
        summary=next(r for r in rows if r['event']=='bee_ai_timing')
        self.assertEqual(summary['db_queries'],sum(r.get('stage')=='db_sql' for r in rows))
        self.assertTrue(any(r.get('stage')=='db_commit' for r in rows))
        self.assertTrue(all(r['end_ms']>=r['start_ms']>=0 for r in rows if r['event']=='bee_ai_span'))
        output=io.StringIO()
        with redirect_stdout(output):self.client.get('/api/ai/config')
        self.assertEqual(output.getvalue(),'')
    def test_request_connection_and_identity_never_shared(self):
        clients=[self.client,TestClient(app,client=('127.0.0.2',1))]
        try:
            a,b=clients
            a.post('/api/ai/guest/session');b.post('/api/ai/guest/session')
            sid=a.post('/api/ai/sessions',json={}).json()['session']['id']
            self.assertEqual(b.get('/api/ai/sessions/'+sid).status_code,404)
            self.assertEqual(len(b.get('/api/ai/sessions').json()['items']),0)
            self.assertEqual(a.get('/api/ai/sessions/'+sid).status_code,200)
        finally:clients[1].close()

class TimingSafetyTests(unittest.TestCase):
    def test_preview_readiness_probe_uses_no_database_provider_or_guest_quota(self):
        from uuid import UUID
        output=io.StringIO()
        with patch.dict(os.environ,{'VERCEL_ENV':'preview','BEE_AI_TRACE_TIMING':'true'}),patch('advisor.postgres_store.psycopg.connect') as database,patch('deepseek_client.httpx.AsyncClient') as provider,redirect_stdout(output):
            with TestClient(app) as client:
                r=client.get('/api/ai/preview-info')
        self.assertEqual(r.status_code,200);self.assertEqual(r.headers['x-bee-trace-state'],'enabled')
        self.assertEqual(str(UUID(r.headers['x-bee-request-id'])),r.headers['x-bee-request-id'])
        self.assertIn('Server-Timing',r.headers);self.assertEqual(r.headers['Cache-Control'],'no-store')
        self.assertNotIn('set-cookie',r.headers)
        rows=[json.loads(line) for line in output.getvalue().splitlines()]
        summary=next(row for row in rows if row['event']=='bee_ai_timing')
        self.assertEqual(summary['operation'],'probe');self.assertEqual(summary['request_id'],r.headers['x-bee-request-id'])
        self.assertEqual(summary['llm_attempts'],0);self.assertEqual(summary['db_connections'],0)
        database.assert_not_called();provider.assert_not_called()
        with patch.dict(os.environ,{'VERCEL_ENV':'production','BEE_AI_TRACE_TIMING':'true'}),redirect_stdout(io.StringIO()):
            with TestClient(app) as client:r=client.get('/api/ai/preview-info')
        self.assertNotIn('x-bee-trace-state',r.headers)
    def test_failed_trace_sink_does_not_change_request_outcome(self):
        state=RequestPerformance(trace=True)
        with patch('builtins.print',side_effect=BrokenPipeError):state.emit_trace(200)
    def test_trace_is_bounded_and_off_by_default(self):
        from advisor.performance import measure
        for enabled in (False,True):
            state=RequestPerformance(trace=enabled);token=current.set(state)
            try:
                for _ in range(200):
                    with measure('db_sql'):pass
                self.assertEqual(len(state.events),160 if enabled else 0)
            finally:current.reset(token)
