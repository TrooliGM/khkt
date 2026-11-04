"""Prepared formatting only, no DB query or public route. Research storage awaits approval."""
import csv
import io
from fastapi import HTTPException

def require_manager(user,allowed_uids):
    # Caller supplies an explicitly configured SERVER allowlist, never request JSON.
    if user.get('provider') not in ('password','google.com') or user.get('uid') not in allowed_uids:
        raise HTTPException(403,'Bạn chưa được cấp quyền quản lý khảo sát.')

def authorized_rows(user,allowed_uids,rows):
    require_manager(user,allowed_uids)
    seen=set()
    for row in rows:
        if row.get('consent',{}).get('scope')!='research' or row.get('consent',{}).get('accepted') is not True:continue
        rid=row['response_id']
        if rid in seen:continue
        seen.add(rid);yield row

def statistics(user,allowed_uids,rows):
    rows=list(authorized_rows(user,allowed_uids,rows));ratings={str(i):0 for i in range(1,6)}
    for row in rows:
        if type(row.get('rating')) is int and 1<=row['rating']<=5:ratings[str(row['rating'])]+=1
    return {'responses':len(rows),'ratings':ratings,'state':'ready' if rows else 'empty'}

def safe_cell(value):
    text='' if value is None else str(value)
    return "'"+text if text.lstrip(' \ufeff').startswith(('=','+','-','@','\t','\r','\n')) else text

def export_csv(user,allowed_uids,rows):
    result=io.StringIO(newline='');result.write('\ufeff');writer=csv.writer(result)
    writer.writerow(['response_id','completed_at','survey_version',*[f'choice_{i}' for i in range(1,6)],*[f'opinion_{i}' for i in range(1,6)],'rating','feedback'])
    for row in authorized_rows(user,allowed_uids,rows):
        writer.writerow([safe_cell(x) for x in [row['response_id'],row['completed_at'],row['survey_version'],*row['selections'],*row['open_answers'],row.get('rating'),row.get('feedback','')]])
    return result.getvalue()
