"""Use the project's existing disposable local PG fixture, never a cloud DB."""
import os
from urllib.parse import quote
os.environ['LABAN_TEST_PG_BIN']='D:/khkt/artifacts/postgres-tools/pgsql/bin'
os.environ['PYTHON_DOTENV_DISABLED']='1'
from postgres_fixture import LocalPostgres
import browser_optional_survey as smoke
import browser_optional_matrix
import browser_bee_experience as h
with LocalPostgres() as pg:
    connection=pg.schema()
    os.environ['BEE_TEST_POSTGRES_URL']=pg.url+'?options='+quote('-c search_path='+connection.schema_name)
    h.main()
