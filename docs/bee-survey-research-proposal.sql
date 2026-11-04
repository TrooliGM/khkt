-- REVIEW ONLY. NOT APPROVED / NOT EXECUTED. Target: verified existing Neon Preview.
-- No writes to existing chat, auth, quota or career tables. No Production DDL.
BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '30s';
CREATE TABLE bee_survey_responses (
    response_id UUID PRIMARY KEY,
    completed_at TIMESTAMPTZ NOT NULL,
    survey_version SMALLINT NOT NULL CHECK (survey_version >= 2),
    selections JSONB NOT NULL CHECK (jsonb_typeof(selections) = 'array' AND jsonb_array_length(selections) = 5),
    open_answers JSONB NOT NULL CHECK (jsonb_typeof(open_answers) = 'array' AND jsonb_array_length(open_answers) = 5),
    rating SMALLINT CHECK (rating BETWEEN 1 AND 5),
    feedback TEXT NOT NULL DEFAULT '' CHECK (char_length(feedback) <= 2000),
    consent JSONB NOT NULL CHECK (jsonb_typeof(consent)='object' AND consent @> '{"scope":"research","accepted":true}'::jsonb),
    owner_key TEXT NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL CHECK (expires_at > completed_at)
);
CREATE INDEX bee_survey_responses_completed ON bee_survey_responses(completed_at);
CREATE INDEX bee_survey_responses_owner ON bee_survey_responses(owner_key);
CREATE INDEX bee_survey_responses_expiry ON bee_survey_responses(expires_at);
REVOKE ALL ON bee_survey_responses FROM PUBLIC;
COMMIT;
-- Rollback after any real collection: disable application writer/readers, retain
-- this table for authorized review/deletion policy. No automatic DROP or reset.
