from pathlib import Path
import shutil
from streamlit.testing.v1 import AppTest
from src.data_cleaning import ROOT

def test_dashboard_empty():
    app=AppTest.from_file(str(ROOT/"dashboard/app.py")).run()
    assert not app.exception
    if not (ROOT/"data/raw/netflix_titles.csv").exists() and not (ROOT/"data/processed/netflix_cleaned.csv").exists():
        assert len(app.info)==1

def test_dashboard_loaded_pages(raw,tmp_path,monkeypatch):
    import src.data_cleaning as dc
    source=tmp_path/"fixture.csv"
    raw.to_csv(source,index=False)
    monkeypatch.setattr(dc,"RAW",source)
    monkeypatch.setattr(dc,"CLEAN",tmp_path/"missing.csv")
    app=AppTest.from_file(str(ROOT/"dashboard/app.py"),default_timeout=30).run()
    assert not app.exception
    assert app.metric[0].value=="4"
    for page in ["Content Analysis","Country Analysis","Genre Analysis","Ratings Analysis","Historical Trends","Business Insights","Dataset Explorer"]:
        app.radio[0].set_value(page).run()
        assert not app.exception, page
    app.multiselect[0].set_value(["TV Show"]).run()
    assert app.metric[0].value=="1"
    app.text_input[0].set_value("not a title").run()
    assert not app.exception and app.warning
    app.button[0].click().run()
    assert not app.exception and app.metric[0].value=="4"
