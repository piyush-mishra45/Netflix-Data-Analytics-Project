"""Interactive historical catalog explorer. Never substitute mock data for real data."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pandas as pd
import plotly.express as px
import streamlit as st
from src.data_cleaning import RAW,CLEAN,load_clean,clean_data
from src.analysis import (counts,dimension_counts,timeline,annual_by_type,country_genre,
                          kpis,filter_titles,insights,recommendations,descriptive)

st.set_page_config(page_title="Netflix Catalogue Analytics",page_icon="▥",layout="wide")
st.title("Netflix Catalogue Analytics")
st.caption("Historical catalogue metadata • independent portfolio project")
RED="#EA3D51"
BLUE="#53B4C7"

@st.cache_data
def read_source(path, modified):
    return clean_data(pd.read_csv(path,dtype="string"))[0]

@st.cache_data
def read_processed(path,modified):
    return load_clean(path)

with st.sidebar:
    st.header("Data source")
    uploaded=st.file_uploader("Upload netflix_titles.csv",type="csv")
    st.markdown("[Download data from Kaggle](https://www.kaggle.com/datasets/shivamb/netflix-shows)")
try:
    if uploaded is not None:
        data,_=clean_data(pd.read_csv(uploaded,dtype="string"))
        st.caption("Source: uploaded CSV")
    elif RAW.exists():
        data=read_source(str(RAW),RAW.stat().st_mtime_ns)
        st.caption("Source: local raw CSV")
    elif CLEAN.exists():
        data=read_processed(str(CLEAN),CLEAN.stat().st_mtime_ns)
        st.caption("Source: local processed CSV")
    else:
        st.info("Upload the historical Netflix Movies and TV Shows CSV using the sidebar, or save it in data/raw/netflix_titles.csv. No data has been loaded.")
        st.stop()
except (ValueError, KeyError, OSError, pd.errors.ParserError) as exc:
    st.error(f"Unable to load dataset: {exc}")
    st.stop()
if data.empty:
    st.warning("No titles are available in the source file.")
    st.stop()

def reset():
    for key in ["types","countries","genres","ratings","years","release","search","use_release"]:
        st.session_state.pop(key,None)
with st.sidebar:
    st.header("Filters")
    st.button("Reset filters",on_click=reset)
    types=st.multiselect("Content type",sorted(data.type.dropna().unique()),key="types")
    countries=st.multiselect("Country",sorted(dimension_counts(data,"country").index),key="countries")
    genres=st.multiselect("Genre",sorted(dimension_counts(data,"listed_in").index),key="genres")
    ratings=st.multiselect("Rating",sorted(data.rating.dropna().unique()),key="ratings")
    years=st.multiselect("Addition year",sorted(int(y) for y in data.addition_year.dropna().unique()),key="years")
    release=None
    if data.release_year.notna().any() and st.checkbox("Limit release year (excludes missing)",key="use_release"):
        lo,hi=int(data.release_year.min()),int(data.release_year.max())
        release=st.slider("Release year",lo,hi,(lo,hi),key="release") if lo<hi else (lo,hi)
    search=st.text_input("Search title",key="search")
    page=st.radio("Explore",["Overview","Content Analysis","Country Analysis","Genre Analysis","Ratings Analysis","Historical Trends","Business Insights","Dataset Explorer"])

df=filter_titles(data,types,countries,genres,ratings,release,years,search)
st.caption(f"{len(df):,} of {len(data):,} titles selected. Categories count unique titles per listed value.")
if df.empty:
    st.warning("No titles match these filters. Reset or broaden your selection.")
    st.stop()
for col,(name,value) in zip(st.columns(6),kpis(df).items()):
    col.metric(name,"—" if value is None else f"{value:,.1f}" if isinstance(value,float) else f"{value:,}")

def show(fig):
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",margin=dict(l=8,r=8,t=55,b=10),font=dict(size=13))
    st.plotly_chart(fig,width="stretch")

def bar(s,title,horizontal=True):
    if s.empty:
        st.info(f"{title}: no known values.")
        return
    table=pd.DataFrame({"Category":s.index.astype(str),"Titles":s.values})
    fig=px.bar(table,x="Titles" if horizontal else "Category",y="Category" if horizontal else "Titles",orientation="h" if horizontal else "v",title=title,color_discrete_sequence=[RED])
    if horizontal: fig.update_yaxes(autorange="reversed")
    show(fig)

def trend():
    s=timeline(df)
    if s.empty:
        st.info("No known addition dates.")
        return
    show(px.line(x=s.index.astype(int),y=s.values,markers=True,title="Recorded annual additions",labels={"x":"Addition year","y":"Titles"},color_discrete_sequence=[BLUE]))
    st.caption("Boundary years may be partial; missing addition dates are excluded.")

def histogram(col,title):
    s=df[col].dropna()
    if not len(s):
        st.info(f"{title}: no known values.")
        return
    show(px.histogram(x=s.astype(float),title=title,labels={"x":col.replace("_"," ").title()},color_discrete_sequence=[RED]))

def mix():
    s=counts(df,"type")
    show(px.pie(names=s.index,values=s.values,hole=.6,title="Content mix",color_discrete_sequence=[RED,BLUE]))

st.subheader(page)
if page=="Overview":
    a,b=st.columns([1,2])
    with a: mix()
    with b: trend()
    a,b=st.columns(2)
    with a: bar(dimension_counts(df,"country").head(10),"Top listed countries")
    with b: bar(dimension_counts(df,"listed_in").head(10),"Top listed genres")
elif page=="Content Analysis":
    a,b=st.columns(2)
    with a: histogram("movie_minutes","Movie runtime")
    with b: bar(counts(df,"tv_seasons").sort_index(),"TV show seasons",False)
    a,b=st.columns(2)
    with a: bar(dimension_counts(df,"director").head(10),"Top listed directors")
    with b: bar(dimension_counts(df,"cast").head(10),"Top listed cast members")
elif page=="Country Analysis":
    bar(dimension_counts(df,"country").head(20),"Listed countries")
    bar(dimension_counts(df[df.type.eq("Movie")],"country").head(10),"Movie countries")
    st.caption("Listed country is an attribution in source data, not a measure of audience or streaming availability.")
elif page=="Genre Analysis":
    bar(dimension_counts(df,"listed_in").head(20),"Listed genres")
    matrix=country_genre(df)
    if not matrix.empty:
        show(px.imshow(matrix.astype(int),text_auto=True,title="Country × genre title counts",color_continuous_scale="Reds",aspect="auto"))
elif page=="Ratings Analysis":
    bar(counts(df,"rating"),"Known ratings")
    r=df.assign(rating=df.rating.fillna("Unknown")).groupby(["type","rating"]).size().reset_index(name="Titles")
    show(px.bar(r,x="rating",y="Titles",color="type",barmode="group",title="Ratings by type",color_discrete_sequence=[RED,BLUE]))
elif page=="Historical Trends":
    trend()
    bar(timeline(df,"addition_month"),"Additions by month (1–12)",False)
    a=annual_by_type(df)
    if not a.empty: show(px.bar(a,x=a.index.astype(int),y=list(a.columns),title="Additions by content type",labels={"x":"Addition year","value":"Titles","variable":"Type"},color_discrete_sequence=[RED,BLUE]))
    histogram("release_to_addition_years","Approximate release-to-addition gap")
    histogram("release_year","Release year")
elif page=="Business Insights":
    for item in insights(df): st.markdown("- "+item)
    st.subheader("Recommendations for further analysis")
    for item in recommendations(df): st.markdown("- "+item)
    st.info("No viewer, revenue, profitability, or subscriber metrics are present in this source.")
    st.dataframe(descriptive(df),width="stretch",hide_index=True)
else:
    st.dataframe(df,width="stretch",hide_index=True)
    st.download_button("Download filtered CSV",df.to_csv(index=False).encode("utf-8"),"netflix_filtered.csv","text/csv")
st.divider()
st.caption("Source: Netflix Movies and TV Shows, Kaggle (shivamb/netflix-shows). Historical snapshot; not affiliated with Netflix.")
