"""Prepared report helper tests with synthetic rows; no database/API export enabled."""
import csv,io
import pytest
from fastapi import HTTPException
from advisor.survey_reporting import statistics,export_csv
MANAGER={'uid':'synthetic-manager','provider':'password'}
ALLOW={'synthetic-manager'}
def row(rid='synthetic-response'):
 return {'response_id':rid,'completed_at':'2026-11-04T00:00:00+00:00','survey_version':2,'selections':[0]*5,'open_answers':['=1+1','@FORMULA','+1','-1','\t=1'],'rating':4,'feedback':'=FORMULA','owner_key':'must-not-export','email':'must-not-export','consent':{'scope':'research','accepted':True}}
def test_unauthorized_guest_member_and_missing_allowlist_denied():
 for user,allow in [({'uid':'synthetic-manager','provider':'anonymous'},ALLOW),({'uid':'other','provider':'password'},ALLOW),(MANAGER,set())]:
  for operation in (statistics,export_csv):
   with pytest.raises(HTTPException) as error:operation(user,allow,[row()])
   assert error.value.status_code==403
def test_only_explicit_research_consent_and_unique_responses_count():
 private={**row('private'),'consent':{'scope':'conversation_only','accepted':True}}
 result=statistics(MANAGER,ALLOW,[row(),row(),private]);assert result['responses']==1 and result['ratings']['4']==1
 assert statistics(MANAGER,ALLOW,[])['state']=='empty'
def test_csv_utf8_bom_no_identity_and_formula_escape():
 data=export_csv(MANAGER,ALLOW,[row()]);assert data.startswith('\ufeff') and 'must-not-export' not in data
 rows=list(csv.reader(io.StringIO(data.lstrip('\ufeff'))));assert len(rows)==2
 assert all(value.startswith("'") for value in rows[1][8:13]);assert rows[1][-1].startswith("'=")
