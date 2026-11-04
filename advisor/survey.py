"""Khảo sát theo phiên, dùng metadata JSON hiện có; không cần đổi schema."""
import copy
from uuid import uuid4

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from typing import Literal, Annotated
from datetime import datetime, timezone
from .survey_questions import QUESTIONS, OPTIONS

ANALYSIS_MESSAGE = 'Hãy phân tích khảo sát của em, gợi ý khoảng 3 nhóm nghề cùng lý do, môn học, kỹ năng và trải nghiệm để thử.'


class SurveyInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    version: Literal[1,2] = 1
    answers: list[str] | None = Field(default=None,min_length=5,max_length=5)
    address: Literal['anh', 'chị'] = 'chị'
    choices: list[Annotated[int,Field(strict=True,ge=0,le=5)]] | None = Field(default=None,min_length=5,max_length=5)
    opinions: list[Annotated[str,Field(max_length=400)]] | None = Field(default=None,min_length=5,max_length=5)
    rating: Annotated[int,Field(strict=True,ge=1,le=5)] | None = None
    feedback: str = Field(default='',max_length=2000)
    consent: bool = Field(default=False,strict=True)

    @field_validator('answers')
    @classmethod
    def validate_answers(cls, answers, info):
        if answers is None:return None
        answers = [value.strip() for value in answers]
        if any(not value or len(value) > (600 if info.data.get('version')==2 else 400) for value in answers):
            raise ValueError('Mỗi câu trả lời cần từ 1 đến 400 ký tự.')
        return answers

    @model_validator(mode='after')
    def validate_version(self):
        if self.version==1:
            if self.answers is None:raise ValueError('Khảo sát cần đủ năm câu trả lời.')
            if self.choices is not None or self.opinions is not None or self.rating is not None or self.feedback or self.consent:
                raise ValueError('Các trường đánh giá cần khảo sát phiên bản 2.')
            return self
        if not self.consent or self.choices is None or self.opinions is None:
            raise ValueError('Cần đồng ý tự nguyện và đủ năm lựa chọn.')
        self.opinions=[s.strip() for s in self.opinions];self.feedback=self.feedback.strip()
        canonical=[OPTIONS[i][choice]+(('\nÝ kiến thêm: '+self.opinions[i]) if self.opinions[i] else '') for i,choice in enumerate(self.choices)]
        if any(len(answer)>600 for answer in canonical):raise ValueError('Câu trả lời quá dài.')
        if self.answers is not None and self.answers!=canonical:raise ValueError('Lựa chọn và câu trả lời không khớp.')
        self.answers=canonical
        return self


def survey_data(session):
    return session['messages'][0].get('survey') if session['messages'] else None


def needs_survey(session):
    return bool(session['messages'] and session['messages'][0].get('survey_required') and not survey_data(session))


def apply_survey(session, payload):
    existing = survey_data(session)
    if existing:
        if existing['answers'] != payload.answers or existing['address'] != payload.address:
            raise HTTPException(409, 'Khảo sát của cuộc trò chuyện đã hoàn tất.')
        if payload.version==2 and any(existing.get(k)!=getattr(payload,k) for k in ('choices','opinions','rating','feedback')):
            raise HTTPException(409,'Đánh giá của khảo sát đã hoàn tất.')
        return session
    if payload.version==1 and any(m['role'] == 'user' for m in session['messages']):
        raise HTTPException(409, 'Cuộc trò chuyện này đã bắt đầu tư vấn.')
    row = copy.deepcopy(session)
    data={'answers':payload.answers,'address':payload.address,'version':payload.version,'analysis_request_id':str(uuid4())}
    if payload.version==2:
        stamp=datetime.now(timezone.utc).isoformat()
        data.update(response_id=str(uuid4()),completed_at=stamp,choices=payload.choices,opinions=payload.opinions,rating=payload.rating,feedback=payload.feedback,
                    consent={'accepted':True,'version':'conversation-survey-v2','accepted_at':stamp,'scope':'conversation_only'})
    row['messages'][0]['survey']=data
    row['messages'][0]['survey_required']=False
    return row


def save_survey(store, uid, session_id, payload):
    # PostgreSQL khóa hàng và chỉ sửa messages; không ghi đè title/profile đồng thời.
    from .postgres_adapter import PostgresConversationStore
    if isinstance(store, PostgresConversationStore):
        import json
        from .postgres_store import postgres_connection
        with postgres_connection() as db:
            for table in ('advisor_sessions', 'advisor_temporary_sessions'):
                expiry = ' AND expires_at > NOW()' if table == 'advisor_temporary_sessions' else ''
                row = db.execute(f'SELECT messages FROM {table} WHERE id=%s AND owner=%s{expiry} FOR UPDATE',
                                 (session_id, uid)).fetchone()
                if row:
                    session = {'messages': json.loads(row['messages'])}
                    updated = apply_survey(session, payload)
                    db.execute(f'UPDATE {table} SET messages=%s WHERE id=%s AND owner=%s',
                               (json.dumps(updated['messages'], ensure_ascii=False), session_id, uid))
                    break
            else:
                raise HTTPException(404, 'Không tìm thấy cuộc trò chuyện của em.')
        return store.get(uid, session_id)
    with store.lock:
        row = store.get(uid, session_id)
        return store.write(uid, apply_survey(row, payload))


def inherited_metadata(source):
    """Only owner-verified existing responses; no new research/profile record."""
    survey=survey_data(source)
    if not survey:return None
    out={'survey':copy.deepcopy(survey)}
    out['survey']['analysis_request_id']=str(uuid4())
    job=source['messages'][0].get('analysis_job')
    if job and job.get('status')=='completed':
        from .analysis_jobs import fingerprint
        if job.get('survey_hash')==fingerprint(survey):out['analysis_job']=copy.deepcopy(job)
    return out
