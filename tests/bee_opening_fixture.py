"""Loopback-only startup fixture. Delays and identities never ship to the website."""
import asyncio
from fastapi import Request
from fastapi.responses import Response
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from bee_optional_survey_fixture import app,identity_asset

def opening_identity(request:Request):
    result=identity_asset(request)
    body=result.body.decode('utf8')
    body=body.replace('export async function getFirebase(){',"export async function getFirebase(){await new Promise(r=>setTimeout(r,900));")
    body=body.replace('export async function restoredUser(){',"export async function restoredUser(){await new Promise(r=>setTimeout(r,300));")
    body+='\nwindow.__openingFixtureSignOut=()=>sdk.signOut(auth);\n'
    return Response(body,media_type='application/javascript',headers={'cache-control':'no-store'})

app.router.routes.insert(0,APIRoute('/assets/firebase-client.js',opening_identity,methods=['GET']))
FAIL_CONFIG=False
@app.post('/__qa/opening/fail-config-once')
def fail_config_once():
    global FAIL_CONFIG
    FAIL_CONFIG=True
    return {'armed':True}
@app.post('/__qa/opening/seed-member')
def seed_member():
    from advisor.store import get_store
    rows=[get_store().create('browser-user',True) for _ in range(3)]
    return {'first_id':rows[0]['id'],'count':len(rows)}
@app.middleware('http')
async def startup_delay(request,call_next):
    global FAIL_CONFIG
    p=request.url.path;m=request.method
    wait=0.5 if p=='/api/ai/config' else 0.4 if p=='/api/ai/guest/session' else 1.5 if p=='/api/ai/sessions' and m=='POST' else 3.0 if p=='/api/ai/sessions' else 1.1 if p.startswith('/api/ai/sessions/') and m=='GET' and p.count('/')==4 else 0
    if wait:await asyncio.sleep(wait)
    if p=='/api/ai/config' and FAIL_CONFIG:
        FAIL_CONFIG=False
        return JSONResponse({'detail':'Controlled QA configuration failure'},status_code=503)
    return await call_next(request)
