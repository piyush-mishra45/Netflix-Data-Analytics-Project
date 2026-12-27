import pandas as pd
import pytest
from src.data_cleaning import clean_data,explode_dimension,load_clean,prepare

def test_cleaning_and_audit(raw):
    df,a=clean_data(raw)
    assert len(df)==4 and a["exact_duplicates_removed"]==1
    assert a["invalid_dates"]==1 and a["invalid_release_years"]==1
    assert a["misplaced_durations_corrected"]==1
    assert a["invalid_or_inconsistent_durations"]==1
    assert df.loc[0,"addition_year"]==2020
    assert df.loc[1,"tv_seasons"]==2
    assert df.loc[2,"movie_minutes"]==100
    assert pd.isna(df.loc[2,"rating"])
    assert pd.isna(df.loc[3,"movie_minutes"])

def test_missing_schema(raw):
    with pytest.raises(ValueError,match="Missing columns"):
        clean_data(raw.drop(columns="title"))

def test_conflicting_id(raw):
    raw.loc[4,"title"]="conflicting"
    with pytest.raises(ValueError,match="show_id"):
        clean_data(raw)

def test_dimension_unique(clean):
    out=explode_dimension(clean,"country")
    assert len(out)==4
    assert not out.duplicated().any()
    assert set(out.country)=={"A","B"}

def test_roundtrip(raw,tmp_path):
    source=tmp_path/"raw.csv"; output=tmp_path/"clean.csv"
    raw.to_csv(source,index=False)
    expected,_=prepare(source,output)
    actual=load_clean(output)
    assert len(actual)==len(expected)
    assert actual.movie_minutes.tolist()[:3]==expected.movie_minutes.tolist()[:3]

def test_missing_source(tmp_path):
    with pytest.raises(FileNotFoundError,match="Dataset missing"):
        prepare(tmp_path/"missing.csv",tmp_path/"clean.csv")
