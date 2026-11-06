"""Offline HTTP transport + real validators. No LIVE latency, database or quota claims."""
import asyncio,copy,io,json,os,unittest
from contextlib import redirect_stdout
from unittest.mock import patch
import httpx
from advisor import graph,navigation as nav,performance as perf
from advisor.store import empty_profile
from career_library import catalog

def completion(raw,finish='tool_calls'):
    return {'choices':[{'finish_reason':finish,'message':{'content':None,'tool_calls':[{'function':{'name':nav.TOOL_NAME,'arguments':json.dumps(raw)}}]}}]}

def state_for(text='Chào Bee.'):
    return {'message':text,'profile':empty_profile(),'session':{'messages':[],'summary':''},'history':[],'careers':'[]','retrieval':{'status':'not_needed','sources':[]}}

class NavigationRetryContractTests(unittest.TestCase):
    def run_case(self,state,answers,decisions=None,compress=False):
        timing=perf.RequestPerformance(trace=True);token=perf.current.set(timing);sent=[];real_client=httpx.AsyncClient
        def handle(request):
            payload=json.loads(request.content);kind=perf.provider_kind.get();sent.append((kind,copy.deepcopy(payload)))
            if kind=='answer':data=completion(answers.pop(0))
            elif kind=='navigation_review':
                context=json.loads(payload['messages'][-1]['content'])
                allowed=decisions.pop(0) if decisions is not None else True
                rows=[{'index':c['index'],'decision':'allow' if allowed else 'deny','relation':'requested' if allowed else 'none','request_quote':state['message'],'answer_quote':context['answer']} for c in context['candidates']]
                data={'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'decisions':rows})}}]}
            elif kind=='memory':data={'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'summary':'Synthetic summary','profile':empty_profile()})}}]}
            else:raise AssertionError('unexpected provider purpose')
            return httpx.Response(200,json=data)
        def client(**kwargs):return real_client(transport=httpx.MockTransport(handle),**kwargs)
        async def exercise():
            result=await graph.generate_response_with_retry(state)
            if compress:await graph.compress_context({**state,**result})
            return result
        try:
            with patch.dict(os.environ,{'AI_DEMO_MODE':'false','DEEPSEEK_API_KEY':'fixture-not-a-real-key','DEEPSEEK_BASE_URL':'https://provider.invalid','DEEPSEEK_MODEL':'deepseek-flash'}),patch('deepseek_client.httpx.AsyncClient',side_effect=client):
                result=asyncio.run(exercise())
            return result,timing,sent
        finally:perf.current.reset(token)

    def test_greeting_one_answer_no_review_and_original_answer_kept(self):
        raw={'answer':'Synthetic greeting, not product content.','intent':'reply','basis':'','actions':[],'profile_updates':[]}
        result,timing,sent=self.run_case(state_for(),[raw])
        self.assertEqual(result['reply']['answer'],raw['answer']);self.assertEqual(result['reply']['navigation_actions'],[])
        self.assertEqual(timing.provider_attempts,1);self.assertEqual(timing.provider_by_kind,{'answer':1});self.assertEqual(timing.answer_retries,0)
        self.assertEqual(len(sent),1);self.assertNotIn('beta',str(sent))

    def test_real_rejection_gates_remain_and_retry_prompt_uses_same_tool_contract(self):
        c=catalog().careers[22];text='Mở truyện '+c.name
        good={'answer':'Bạn có thể đọc truyện '+c.name+'.','intent':'navigate','basis':text,'actions':[{'kind':'career_story','career_id':c.career_id}],'profile_updates':[]}
        cases=[('unknown_career_id',{**good,'actions':[{'kind':'career_story','career_id':'invented-id'}]}),
               ('basis_not_current_request',{**good,'basis':'Một câu yêu cầu khác'}),
               ('intent_not_navigation',{**good,'intent':'reply'}),
               ('exploration_requires_career',{**good,'actions':[{'kind':'career_exploration','career_id':None}]}),
               ('proposal_shape_or_destination',{**good,'actions':[{'kind':'career_story','career_id':c.career_id,'href':'https://untrusted.invalid'}]})]
        for reason,bad in cases:
            with self.subTest(reason=reason):
                result,timing,sent=self.run_case(state_for(text),[bad,good])
                self.assertEqual(timing.provider_by_kind,{'answer':2,'navigation_review':1});self.assertEqual(timing.provider_attempts,3)
                self.assertEqual(timing.answer_retries,1);self.assertEqual(timing.navigation_rejections.get(reason),1)
                self.assertEqual(result['reply']['answer'],good['answer']);self.assertEqual(result['reply']['navigation_actions'][0]['career_id'],c.career_id)
                first,second=[p for kind,p in sent if kind=='answer']
                self.assertEqual(first['tools'],second['tools']);self.assertEqual(first['tool_choice'],second['tool_choice'])
                instructions='\n'.join(m['content'] for m in second['messages'] if m['role']=='system')
                self.assertIn('arguments JSON',instructions);self.assertNotIn('không xuất JSON',instructions)
                self.assertTrue(any(e[0]=='llm_answer' for e in timing.events))

    def test_semantic_rejection_still_requires_two_reviews(self):
        c=catalog().careers[22];text='Mở truyện '+c.name
        raw={'answer':'Bạn có thể đọc truyện '+c.name+'.','intent':'navigate','basis':text,'actions':[{'kind':'career_story','career_id':c.career_id}],'profile_updates':[]}
        result,timing,sent=self.run_case(state_for(text),[raw,raw],decisions=[False,True])
        self.assertEqual(timing.provider_by_kind,{'answer':2,'navigation_review':2});self.assertEqual(timing.provider_attempts,4)
        self.assertEqual(timing.answer_retries,1);self.assertTrue(result['reply']['navigation_actions'])

    def test_periodic_memory_is_a_separate_counted_call(self):
        state=state_for();state['session']['messages']=[{'role':'user','content':'Synthetic prior turn'} for _ in range(5)]
        raw={'answer':'Synthetic answer.','intent':'reply','basis':'','actions':[],'profile_updates':[]}
        _,timing,_=self.run_case(state,[raw],compress=True)
        self.assertEqual(timing.provider_by_kind,{'answer':1,'memory':1});self.assertEqual(timing.provider_attempts,2)

    def test_schema_bounds_ids_to_all_200_real_careers_without_enabling_beta(self):
        tool=nav.tool();schema=tool['function']['parameters']
        ids=schema['properties']['actions']['items']['properties']['career_id']['enum']
        self.assertEqual(set(ids),{c.career_id for c in catalog().careers}|{None});self.assertEqual(len(ids),201)
        self.assertNotIn('strict',tool['function']);self.assertFalse(schema['additionalProperties'])
        self.assertEqual(schema['properties']['actions']['maxItems'],4)

    def test_failed_http_attempt_counted_without_logging_secret_material(self):
        from deepseek_client import post_completion
        timing=perf.RequestPerformance(trace=True);token=perf.current.set(timing);real_client=httpx.AsyncClient
        def client(**kwargs):return real_client(transport=httpx.MockTransport(lambda req:httpx.Response(429,json={'error':'fixture'})),**kwargs)
        try:
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'PRIVATE_FIXTURE_KEY','DEEPSEEK_BASE_URL':'https://provider.invalid'}),patch('deepseek_client.httpx.AsyncClient',side_effect=client):
                with self.assertRaises(httpx.HTTPStatusError):
                    with perf.provider_stage('answer'):asyncio.run(post_completion({'messages':[{'role':'user','content':'PRIVATE_FIXTURE_CHAT'}]}))
            self.assertEqual(timing.provider_attempts,1);self.assertEqual(timing.provider_calls,0)
            output=io.StringIO()
            with redirect_stdout(output):timing.emit_trace(503)
            self.assertNotIn('PRIVATE_FIXTURE',output.getvalue());self.assertNotIn('provider.invalid',output.getvalue())
            self.assertIn('llm_attempts;desc="1"',timing.header())
        finally:perf.current.reset(token)

    def test_wire_trace_records_headers_and_tls_but_never_trace_info(self):
        timing=perf.RequestPerformance(trace=True);token=perf.current.set(timing)
        async def exercise():
            with perf.provider_stage('answer'):
                callback=perf.provider_request_extensions()['trace']
                for stage in ('connection.start_tls','http11.receive_response_headers'):
                    await callback(stage+'.started',{'headers':'PRIVATE_WIRE_SECRET'})
                    await callback(stage+'.complete',{'request':'PRIVATE_WIRE_SECRET'})
        try:
            asyncio.run(exercise())
            self.assertEqual(timing.provider_by_kind,{'answer':1})
            self.assertTrue({'provider_tls','provider_headers'}<={row[0] for row in timing.events})
            output=io.StringIO()
            with redirect_stdout(output):timing.emit_trace(200)
            self.assertNotIn('PRIVATE_WIRE_SECRET',output.getvalue())
        finally:perf.current.reset(token)
