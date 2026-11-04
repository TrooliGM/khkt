"""Existing loopback PG harness only, excluded from deployment. No external models."""
import asyncio
import os
from bee_experience_fixture import app
from browser_fixture import firebase_stub,fixture_user
import app as application
from advisor.routes import require_user
from fastapi import Request,Header
from fastapi.routing import APIRoute
from advisor.survey_analysis import validate_analysis
import advisor.survey_analysis as analysis
COUNTS={'analysis':0}
# Only this excluded loopback fixture imports the replacement provider below.
# A non-secret sentinel lets the real job lease/finish path execute in tests.
os.environ['DEEPSEEK_API_KEY']='synthetic-local-qa-only'
async def fake_analysis(survey,sid):
    COUNTS['analysis']+=1;await asyncio.sleep(.25)
    return validate_analysis({'summary':'DỮ LIỆU TỔNG HỢP KIỂM THỬ: khảo sát đã được lưu, chưa phải phân tích DeepSeek LIVE.','proposed_profile_items':[],'career_directions':[],'clarification_questions':[]},survey,sid)
analysis.generate_analysis=fake_analysis
@app.get('/__qa/optional-survey')
def evidence():return COUNTS

def identity_asset(request:Request):
    response=firebase_stub()
    # A module's Referer is its importing module, not the page URL. Select the
    # synthetic identity in the browser so the fresh-member case really differs.
    response.body=response.body.replace(b"'browser-user'",b"(new URLSearchParams(location.search).get('qa_member')==='fresh'?'browser-user-fresh':'browser-user')").replace(b"'browser-fixture-only'",b"(new URLSearchParams(location.search).get('qa_member')==='fresh'?'browser-fixture-fresh':'browser-fixture-only')")
    response.headers['content-length']=str(len(response.body))
    response.headers['cache-control']='no-store'
    return response
app.router.routes.insert(0,APIRoute('/assets/firebase-client.js',identity_asset,methods=['GET']))
def actor(request:Request,authorization:str|None=Header(default=None)):
    if authorization=='Bearer browser-fixture-fresh':return {'uid':'browser-user-fresh','provider':'password','display_name':'Bạn kiểm thử mới','email_verified':True}
    return fixture_user(authorization,request)
app.dependency_overrides[require_user]=actor
application.verify_user=lambda token:actor(None,'Bearer '+token)
