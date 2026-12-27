from src.analysis import *

def test_kpis(clean):
    k=kpis(clean)
    assert k["Total titles"]==4 and k["Movies"]==3 and k["TV shows"]==1
    assert k["Avg movie minutes"]==95
    assert k["Listed countries"]==2 and k["Unique genres"]==2

def test_filters(clean):
    out=filter_titles(clean,types=["Movie"],countries=["A"],genres=["Drama"])
    assert out.show_id.tolist()==["fixture1"]
    assert filter_titles(clean,query="test gamma").show_id.tolist()==["fixture3"]
    assert filter_titles(clean,countries=["unknown"]).empty

def test_timeline(clean):
    assert timeline(clean).to_dict()=={2020:1,2021:1}
    assert annual_by_type(clean).loc[2020,"Movie"]==1

def test_dimensions(clean):
    assert dimension_counts(clean,"country").to_dict()=={"A":2,"B":2}
    assert country_genre(clean).loc["B","Drama"]==2

def test_statistics(clean):
    stat=descriptive(clean).set_index("variable")
    assert stat.loc["movie_minutes","median"]==95
    assert stat.loc["movie_minutes","n"]==2

def test_empty(clean):
    empty=clean.iloc[:0]
    assert insights(empty)==[] and recommendations(empty)==[]
    assert kpis(empty)["Avg movie minutes"] is None

def test_insights(clean):
    result=insights(clean)
    assert any("2020, 2021" in row for row in result)
    assert len(result)>=10 and len(recommendations(clean))==5
