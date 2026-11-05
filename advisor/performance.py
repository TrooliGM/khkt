"""Request-local connection reuse/timings, never shared identities or transaction state."""
from contextlib import contextmanager
from contextvars import ContextVar
from threading import RLock
from time import perf_counter
from functools import wraps
from inspect import iscoroutinefunction
import psycopg
import json
from uuid import uuid4

current = ContextVar('request_performance',default=None)
class RequestPerformance:
    def __init__(self,reuse=False,trace=False):
        self.reuse=reuse;self.db=None;self.lock=RLock();self.closed=False;self.values={};self.connections=0;self.sql_calls=0;self.provider_calls=0;self.prompt_tokens=0;self.completion_tokens=0;self.pipeline=None
        self.trace=trace;self.origin=perf_counter();self.request_id=str(uuid4());self.events=[]
    def emit_trace(self,status):
        if not self.trace:return
        # Opt-in QA trace: fixed stage names, random request ID, numeric timings.
        # Never arguments, SQL text, URL, identity, cookies or response contents.
        try:
            print(json.dumps({'event':'bee_ai_timing','request_id':self.request_id,'status':status,'elapsed_ms':round((perf_counter()-self.origin)*1000,3),'db_connections':self.connections,'db_queries':self.sql_calls,'llm_calls':self.provider_calls,'truncated':len(self.events)>=160}),flush=True)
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
        return ', '.join([f'{k};dur={v:.1f}' for k,v in self.values.items()]+[f'db_connections;desc="{self.connections}"',f'db_queries;desc="{self.sql_calls}"',f'llm_calls;desc="{self.provider_calls}"',f'llm_input_tokens;desc="{self.prompt_tokens}"',f'llm_output_tokens;desc="{self.completion_tokens}"']+(['ai_pipeline;desc="task41"'] if self.pipeline=='task41' else []))
@contextmanager
def measure(name):
    start=perf_counter();ok=False
    try:yield;ok=True
    finally:
        state=current.get()
        if state is not None:
            end=perf_counter();state.values[name]=state.values.get(name,0)+(end-start)*1000
            if state.trace and len(state.events)<160:
                state.events.append((name,round((start-state.origin)*1000,3),round((end-state.origin)*1000,3),ok))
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
