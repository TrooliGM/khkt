"""Preview-only startup tracing must never become authentication or log private data."""
import io,json,os,unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from uuid import uuid4
from fastapi.testclient import TestClient
from app import app

class OpeningTraceTests(unittest.TestCase):
    def test_public_config_trace_correlates_without_identity_database_or_provider(self):
        trace=str(uuid4());out=io.StringIO()
        with patch.dict(os.environ,{'VERCEL_ENV':'preview','BEE_CHAT_STARTUP_TRACE':'true'}),patch('psycopg.connect') as db,patch('deepseek_client.post_completion') as provider,redirect_stdout(out):
            with TestClient(app) as client:r=client.get('/api/auth/config',headers={'X-Bee-Opening-ID':trace})
        self.assertEqual(r.status_code,200);self.assertIn('server-timing',r.headers);self.assertIn('x-bee-request-id',r.headers)
        summary=next(json.loads(line) for line in out.getvalue().splitlines() if json.loads(line)['event']=='bee_ai_timing')
        self.assertEqual(summary['operation'],'startup');self.assertEqual(summary['opening_step'],'auth_config');self.assertEqual(summary['opening_id'],trace)
        self.assertEqual(summary['request_id'],r.headers['x-bee-request-id']);self.assertEqual(summary['llm_attempts'],0)
        db.assert_not_called();provider.assert_not_called()
    def test_bad_ids_and_production_never_enable_startup_trace(self):
        for env,header in [('preview','PRIVATE_NON_UUID'),('production',str(uuid4()))]:
            out=io.StringIO()
            with patch.dict(os.environ,{'VERCEL_ENV':env,'BEE_CHAT_STARTUP_TRACE':'true'}),redirect_stdout(out):
                with TestClient(app) as client:r=client.get('/api/auth/config',headers={'X-Bee-Opening-ID':header})
            self.assertEqual(r.status_code,200);self.assertNotIn('x-bee-request-id',r.headers);self.assertEqual(out.getvalue(),'')
    def test_correlation_header_does_not_grant_conversation_access(self):
        out=io.StringIO()
        with patch.dict(os.environ,{'VERCEL_ENV':'preview','BEE_CHAT_STARTUP_TRACE':'true'}),redirect_stdout(out):
            with TestClient(app) as client:r=client.get('/api/ai/sessions/'+str(uuid4()),headers={'X-Bee-Opening-ID':str(uuid4())})
        self.assertEqual(r.status_code,401)
