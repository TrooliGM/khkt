"""Read-only local PostgreSQL and release guards; no cloud latency claims."""
import io,json,os,unittest
from contextlib import redirect_stdout
from urllib.parse import quote
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app
from advisor.diagnostics import approved_preview_database
from postgres_fixture import LocalPostgres
from scripts.check_preview_regions import deployment_region_options,verify_preview_regions

class ReleaseRegionTests(unittest.TestCase):
    def test_source_regions_are_explicit_per_deployment_not_project_settings(self):
        config={'regions':['sin1']}
        self.assertEqual(deployment_region_options(config),{'regions':['sin1']})
        self.assertEqual(verify_preview_regions(config,{'target':None,'regions':['sin1']}),['sin1'])
        for deployment in ({'target':None,'regions':['iad1']},{'target':'production','regions':['sin1']},{'target':None}):
            with self.assertRaises(ValueError):verify_preview_regions(config,deployment)
        for regions in (None,[],['sin1','sin1'],[{}],['PRIVATE_SECRET'],['sin1\n']):
            with self.assertRaises(ValueError):deployment_region_options({'regions':regions})
    def test_database_guard_rejects_production_or_unapproved_identity(self):
        with patch.dict(os.environ,{'BEE_AI_DIAGNOSTIC_ENDPOINT':'ep-approved','BEE_AI_DIAGNOSTIC_ROLE':'preview_app'}):
            self.assertTrue(approved_preview_database('postgresql://preview_app:x@ep-approved-pooler.example.neon.tech/neondb'))
            for url in ('postgresql://preview_app:x@ep-production.example.neon.tech/neondb','postgresql://other:x@ep-approved.example.neon.tech/neondb','postgresql://preview_app:x@ep-approved.example.invalid/neondb','postgresql://preview_app:x@ep-approved.example.neon.tech/other',''):
                self.assertFalse(approved_preview_database(url))
    def test_diagnostic_rejected_without_opt_in_before_connecting(self):
        for env in ({'VERCEL_ENV':'production','BEE_AI_TRACE_TIMING':'true','BEE_AI_DB_PROBE':'true'}, {'VERCEL_ENV':'preview','BEE_AI_TRACE_TIMING':'true','BEE_AI_DB_PROBE':'false'}):
            with patch.dict(os.environ,env),patch('psycopg.connect') as database,redirect_stdout(io.StringIO()):
                with TestClient(app) as client:r=client.get('/api/ai/preview-info?db_probe=true')
            self.assertEqual(r.status_code,403);database.assert_not_called()

class ReadOnlyProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.cluster=LocalPostgres().__enter__()
    @classmethod
    def tearDownClass(cls):cls.cluster.__exit__(None,None,None)
    def test_real_readonly_transaction_three_reads_zero_guest_or_provider_calls(self):
        env={'VERCEL_ENV':'preview','BEE_AI_TRACE_TIMING':'true','BEE_AI_DB_PROBE':'true','VERCEL_REGION':'sin1','DATABASE_URL':self.cluster.url}
        output=io.StringIO()
        with patch.dict(os.environ,env),patch('advisor.diagnostics.approved_preview_database',return_value=True),patch('deepseek_client.post_completion') as provider,redirect_stdout(output):
            with TestClient(app) as client:r=client.get('/api/ai/preview-info?db_probe=true')
        self.assertEqual(r.status_code,200,r.text);self.assertNotIn('set-cookie',r.headers)
        data=r.json()['database_probe'];self.assertEqual(data['transaction'],'read_only');self.assertEqual(data['queries'],3)
        self.assertEqual(len(data['rtt_ms']),3);self.assertEqual(data['function_region'],'sin1')
        self.assertEqual(r.headers['x-bee-function-region'],'sin1');provider.assert_not_called()
        records=[json.loads(line) for line in output.getvalue().splitlines()]
        summary=next(row for row in records if row['event']=='bee_ai_timing')
        self.assertEqual(summary['operation'],'db_probe');self.assertEqual(summary['llm_attempts'],0)
        self.assertEqual(summary['db_connections'],1);self.assertEqual(summary['db_queries'],4)
        self.assertEqual(sum(row.get('stage')=='db_probe_query' for row in records),3)
        self.assertEqual(summary['request_id'],r.headers['x-bee-request-id'])
        self.assertNotIn(self.cluster.url,output.getvalue())
