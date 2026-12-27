"""Small artificial records for software verification only, never catalogue findings."""
import pandas as pd
import pytest
from src.data_cleaning import REQUIRED

@pytest.fixture
def raw():
    common={"director":"Director A","cast":"Actor A, Actor B","description":"Synthetic test fixture"}
    records=[
        dict(common,show_id="fixture1",type="Movie",title="Test Alpha",country="A, B, A",date_added=" January 1, 2020 ",release_year="2018",rating="PG",duration="90 min",listed_in="Drama, Comedy"),
        dict(common,show_id="fixture2",type="TV Show",title="Test Beta",country="B",date_added="February 3, 2021",release_year="2020",rating="TV-14",duration="2 Seasons",listed_in="Drama"),
        dict(common,show_id="fixture3",type="Movie",title="Test Gamma",country=None,date_added="not a date",release_year="bad",rating="100 min",duration=None,listed_in="Comedy"),
        dict(common,show_id="fixture4",type="Movie",title="Test Delta",country="A",date_added=None,release_year="2019",rating=None,duration="3 Seasons",listed_in=None),
    ]
    return pd.DataFrame(records+records[:1],columns=REQUIRED)

@pytest.fixture
def clean(raw):
    from src.data_cleaning import clean_data
    return clean_data(raw)[0]
