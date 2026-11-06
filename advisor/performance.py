"""Request-local connection reuse/timings, never shared identities or transaction state."""
from contextlib import contextmanager
from contextvars import ContextVar
from threading import RLock
from time import perf_counter
from functools import wraps
from inspect import iscoroutinefunction
import psycopg
import json
import os,re
from uuid import uuid4

current = ContextVar('request_performance',default=None)
provider_kind = ContextVar('provider_kind',default='other')
class RequestPerformance:
    def __init__(self,reuse=False,trace=False):
        self.reuse=reuse;self.db=None;self.lock=RLock();self.closed=False;self.values={};self.connections=0;self.sql_calls=0;self.provider_calls=0;self.prompt_tokens=0;self.completion_tokens=0;self.pipeline=None
        self.trace=trace;self.origin=perf_counter();self.request_id=str(uuid4());self.events=[]
        self.provider_attempts=0;self.provider_by_kind={};self.answer_retries=0;self.navigation_rejections={};self.operation='chat'
        region=os.getenv('VERCEL_REGION','')
        self.function_region=region if re.fullmatch(r'[a-z]{3}\d',region) else None
        self.opening_id=None;self.opening_step=None
    def span(self,name,start,end,ok=True):
        if self.trace and len(self.events)<160:
            self.events.append((name,round((start-self.origin)*1000,3),round((end-self.origin)*1000,3),ok))
    def emit_trace(self,status):
        if not self.trace:return
        # Opt-in QA trace: fixed stage names, random request ID, numeric timings.
        # Never arguments, SQL text, URL, identity, cookies or response contents.
        try:
            print(json.dumps({'event':'bee_ai_timing','operation':self.operation,'request_id':self.request_id,'function_region':self.function_region,'status':status,'elapsed_ms':round((perf_counter()-self.origin)*1000,3),'db_connections':self.connections,'db_queries':self.sql_calls,'llm_calls':self.provider_calls,'llm_attempts':self.provider_attempts,'llm_by_kind':self.provider_by_kind,'answer_retries':self.answer_retries,'navigation_rejections':self.navigation_rejections,'truncated':len(self.events)>=160,**({'opening_id':self.opening_id,'opening_step':self.opening_step} if self.opening_id else {})}),flush=True)
            for stage,start,end,ok in self.events:
                print(json.dumps({'event':'bee_ai_span','request_id':self.request_id,'stage':stage,'start_ms':start,'end_ms':end,'ok':ok}),flush=True)
        except (OSError,ValueError):
            # Observability must not turn a successfully saved answer into an API error.
            pass
    def close(self):
        with self.lock:
            self.closed=True
            if self.db is not None:self.db.close()
    def header(self):
        return ', '.join([f'{k};dur={v:.1f}' for k,v in self.values.items()]+[f'db_connections;desc="{self.connections}"',f'db_queries;desc="{self.sql_calls}"',f'llm_calls;desc="{self.provider_calls}"',f'llm_attempts;desc="{self.provider_attempts}"',f'answer_retries;desc="{self.answer_retries}"',f'llm_input_tokens;desc="{self.prompt_tokens}"',f'llm_output_tokens;desc="{self.completion_tokens}"']+[f'llm_{kind}_calls;desc="{count}"' for kind,count in self.provider_by_kind.items()]+(['ai_pipeline;desc="task41"'] if self.pipeline=='task41' else []))
@contextmanager
def measure(name):
    start=perf_counter();ok=False
    try:yield;ok=True
    finally:
        state=current.get()
        if state is not None:
            end=perf_counter();state.values[name]=state.values.get(name,0)+(end-start)*1000
            state.span(name,start,end,ok)

@contextmanager
def provider_stage(kind):
    # Callers use fixed kinds, never user or model data.
    if kind not in ('answer','navigation_review','memory','survey'):raise ValueError('unknown_provider_stage')
    token=provider_kind.set(kind)
    try:
        with measure('llm_'+kind):yield
    finally:provider_kind.reset(token)

def provider_request_extensions():
    """Count all HTTP attempts, including failure; opt-in wire trace has no info payload."""
    state=current.get()
    if state is None:return {}
    kind=provider_kind.get();state.provider_attempts+=1
    state.provider_by_kind[kind]=state.provider_by_kind.get(kind,0)+1
    if not state.trace:return {}
    clocks={};wire_names={'connect_tcp':'provider_tcp','start_tls':'provider_tls','receive_response_headers':'provider_headers','receive_response_body':'provider_body'}
    async def trace(event,info):
        # Deliberately ignore info: it may include request/response headers.
        stage,_,phase=event.rpartition('.');name=wire_names.get(stage.rsplit('.',1)[-1])
        if not name:return
        if phase=='started':clocks[stage]=perf_counter()
        elif phase in ('complete','failed') and stage in clocks:
            state.span(name,clocks.pop(stage),perf_counter(),phase=='complete')
    return {'trace':trace}
class TimingTransaction(psycopg.Transaction):
    def __enter__(self):
        with measure('db_begin'):return super().__enter__()
    def __exit__(self,kind,value,tb):
        with measure('db_rollback' if kind else 'db_commit'):
            return super().__exit__(kind,value,tb)
class TimingCursor(psycopg.Cursor):
    def execute(self,*args,**kwargs):
        state=current.get()
        if state is not None:state.sql_calls+=1
        with measure('db_sql'):return super().execute(*args,**kwargs)

def timed(name):
    """Only fixed stage names/durations, never arguments or return values."""
    def decorate(function):
        if iscoroutinefunction(function):
            @wraps(function)
            async def run(*args,**kwargs):
                with measure(name):return await function(*args,**kwargs)
        else:
            @wraps(function)
            def run(*args,**kwargs):
                with measure(name):return function(*args,**kwargs)
        return run
    return decorate
