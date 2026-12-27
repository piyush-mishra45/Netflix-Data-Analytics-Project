"""Reusable, denominator-aware catalogue analytics."""
import numpy as np
import pandas as pd
from .data_cleaning import explode_dimension

def counts(df, column):
    return df[column].dropna().value_counts().rename_axis(column).sort_index().sort_values(ascending=False, kind="stable")

def dimension_counts(df, column):
    return counts(explode_dimension(df, column), column)

def timeline(df, period="addition_year"):
    return df.dropna(subset=[period]).groupby(period).size().sort_index()

def annual_by_type(df):
    return df.dropna(subset=["addition_year"]).groupby(["addition_year","type"]).size().unstack(fill_value=0).sort_index()

def country_genre(df, top=10):
    countries = dimension_counts(df,"country").head(top).index
    genres = dimension_counts(df,"listed_in").head(top).index
    a = explode_dimension(df,"country")
    b = explode_dimension(df,"listed_in")
    pairs = a[a.country.isin(countries)].merge(b[b.listed_in.isin(genres)], on="show_id")
    return pd.crosstab(pairs.country, pairs.listed_in).reindex(index=countries,columns=genres,fill_value=0)

def kpis(df):
    minutes = df.movie_minutes.dropna()
    return {"Total titles":len(df),"Movies":int(df.type.eq("Movie").sum()),
            "TV shows":int(df.type.eq("TV Show").sum()),
            "Listed countries":len(dimension_counts(df,"country")),
            "Unique genres":len(dimension_counts(df,"listed_in")),
            "Avg movie minutes":float(minutes.mean()) if len(minutes) else None}

def descriptive(df):
    rows = []
    for col in ["movie_minutes","tv_seasons","release_to_addition_years","release_year"]:
        s = df[col].dropna().to_numpy(dtype=float)
        if len(s)==0:
            continue
        q1, median, q3 = np.quantile(s,[.25,.5,.75])
        iqr = q3-q1
        rows.append({"variable":col,"n":len(s),"mean":np.mean(s),"median":median,
                     "mode":", ".join(str(x) for x in pd.Series(s).mode().tolist()),
                     "std_sample":np.std(s,ddof=1) if len(s)>1 else np.nan,
                     "variance_sample":np.var(s,ddof=1) if len(s)>1 else np.nan,
                     "q1":q1,"q3":q3,"iqr":iqr,
                     "outliers":int(((s<q1-1.5*iqr)|(s>q3+1.5*iqr)).sum())})
    return pd.DataFrame(rows)

def filter_titles(df, types=(), countries=(), genres=(), ratings=(), release_range=None, years=(), query=""):
    mask = pd.Series(True,index=df.index)
    for col, selected in [("type",types),("rating",ratings),("addition_year",years)]:
        if selected:
            mask &= df[col].isin(selected)
    for col, selected in [("country",countries),("listed_in",genres)]:
        if selected:
            d = explode_dimension(df,col)
            mask &= df.show_id.isin(d.loc[d[col].isin(selected),"show_id"])
    if release_range is not None:
        mask &= df.release_year.between(*release_range).fillna(False)
    if query.strip():
        mask &= df.title.str.contains(query.strip(),case=False,regex=False,na=False)
    return df.loc[mask].copy()

def insights(df):
    """Actual calculations only; no viewership, popularity, or revenue claims."""
    total=len(df)
    if not total:
        return []
    k=kpis(df)
    result=[f"The selected catalogue contains {total:,} unique titles.",
            f"Movies account for {k['Movies']:,} ({k['Movies']/total:.1%}) of titles.",
            f"TV shows account for {k['TV shows']:,} ({k['TV shows']/total:.1%}) of titles."]
    def leader(series, name):
        if not series.empty:
            leaders = ", ".join(map(str,series[series.eq(series.max())].index))
            result.append(f"{name}: {leaders} ({int(series.max()):,} titles each).")
    leader(timeline(df),"Highest recorded addition year")
    leader(timeline(df,"addition_month"),"Highest recorded addition month (1–12, pooled across years)")
    leader(dimension_counts(df,"country"),"Most frequently listed country")
    leader(dimension_counts(df[df.type.eq("Movie")],"country"),"Most frequently listed movie country")
    leader(dimension_counts(df,"listed_in"),"Most frequently listed genre")
    leader(counts(df,"rating"),"Most frequent known rating")
    leader(dimension_counts(df,"director"),"Most frequently listed director")
    leader(dimension_counts(df,"cast"),"Most frequently listed cast member")
    if k["Avg movie minutes"] is not None:
        result.append(f"Mean known movie length: {k['Avg movie minutes']:.1f} minutes (n={df.movie_minutes.notna().sum():,}).")
    if df.tv_seasons.notna().any():
        result.append(f"Median known TV show season count: {df.tv_seasons.median():g} (n={df.tv_seasons.notna().sum():,}).")
    result.append(f"Addition dates are missing for {df.date_added.isna().sum():,} titles; date trends exclude them.")
    result.append(f"Country is missing for {df.country.isna().sum():,} titles; country counts exclude them.")
    return result

def recommendations(df):
    if df.empty:
        return []
    out=[]
    for col,label in [("country","country"),("listed_in","genre"),("rating","rating")]:
        s=dimension_counts(df,col) if col!="rating" else counts(df,col)
        if len(s):
            out.append(f"Audit representation of {label} categories starting with the largest and smallest observed groups ({s.index[0]}: {s.iloc[0]:,}; {s.index[-1]}: {s.iloc[-1]:,}); validate demand separately before investing.")
    out.append(f"Review addition-date completeness ({df.date_added.isna().sum():,} missing) before comparing historical periods; exclude potentially partial boundary years.")
    out.append(f"Audit missing country metadata ({df.country.isna().sum():,} titles) before geographic planning; obtain viewing and cost data before making commercial decisions.")
    return out
