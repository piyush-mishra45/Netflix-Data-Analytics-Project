import sqlite3
from pathlib import Path
from src.database import build_database,run_queries
from src.pipeline import run
from src.data_cleaning import ROOT

def test_sql(clean,tmp_path):
    db=build_database(clean,tmp_path/"test.db")
    with sqlite3.connect(db) as con:
        assert con.execute("select count(*) from titles").fetchone()[0]==4
        assert not con.execute("pragma foreign_key_check").fetchall()
    results=run_queries(db,tmp_path/"queries")
    assert len(results)==24
    assert results["Q01"][1].iloc[0,0]==4
    assert len(results["Q04"][1])==2
    assert len(list((tmp_path/"queries").glob("*.csv")))==24

def test_pipeline(raw,tmp_path):
    source=tmp_path/"fixture.csv"; raw.to_csv(source,index=False)
    df=run(source,tmp_path/"output")
    assert len(df)==4
    assert len(list((tmp_path/"output/reports/figures").glob("*.png")))==15
    assert (tmp_path/"output/reports/business_insights.md").is_file()
    assert (tmp_path/"output/database/netflix.db").is_file()
