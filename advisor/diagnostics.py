"""Bounded opt-in SQL timing on the approved Preview only. No application data."""
import os
from threading import BoundedSemaphore
from time import perf_counter
from urllib.parse import urlsplit
from fastapi import HTTPException

_slot=BoundedSemaphore(1)

def approved_preview_database(url):
    endpoint=os.getenv('BEE_AI_DIAGNOSTIC_ENDPOINT','')
    role=os.getenv('BEE_AI_DIAGNOSTIC_ROLE','')
    if not endpoint.startswith('ep-') or not role:return False
    try:
        u=urlsplit(url)
        return (u.scheme in ('postgres','postgresql') and u.hostname is not None
                and u.hostname.endswith('.neon.tech')
                and u.hostname.split('.')[0].removesuffix('-pooler')==endpoint
                and u.username==role and u.path=='/neondb')
    except ValueError:return False

def preview_database_probe():
    if not (os.getenv('VERCEL_ENV')=='preview' and os.getenv('BEE_AI_TRACE_TIMING')=='true'
            and os.getenv('BEE_AI_DB_PROBE')=='true'
            and approved_preview_database(os.getenv('DATABASE_URL',''))):
        raise HTTPException(403,'Chẩn đoán chỉ đọc chưa được bật cho bản Preview này.')
    if not _slot.acquire(blocking=False):raise HTTPException(503,'Đang có một lượt chẩn đoán. Bạn thử lại sau.')
    try:
        import psycopg
        from psycopg.rows import dict_row
        from .performance import current,measure,TimingCursor,TimingTransaction
        timing=current.get()
        if timing is not None:timing.operation='db_probe'
        samples=[]
        with measure('db_connect'):
            db=psycopg.connect(os.environ['DATABASE_URL'],connect_timeout=5,autocommit=True,row_factory=dict_row,cursor_factory=TimingCursor)
        if timing is not None:timing.connections+=1
        try:
            # Dedicated connection: BEGIN READ ONLY before the first SQL, never
            # change an application connection or leave session settings behind.
            db.read_only=True
            with TimingTransaction(db):
                db.execute('SET LOCAL statement_timeout=2000; SET LOCAL lock_timeout=1000')
                for _ in range(3):
                    start=perf_counter()
                    with measure('db_probe_query'):
                        row=db.execute("SELECT 1 AS value, current_setting('transaction_read_only') AS mode").fetchone()
                    if row!={'value':1,'mode':'on'}:raise HTTPException(503,'Chẩn đoán chỉ đọc chưa đạt.')
                    samples.append(round((perf_counter()-start)*1000,3))
        finally:db.close()
        return {'status':'ok','transaction':'read_only','queries':3,'rtt_ms':samples,
                'function_region':timing.function_region if timing else None}
    finally:_slot.release()
