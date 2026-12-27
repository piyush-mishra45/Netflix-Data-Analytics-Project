"""Build normalized SQLite tables and run every documented query."""
import sqlite3
from contextlib import closing
from pathlib import Path
import re
import pandas as pd
from .data_cleaning import ROOT, explode_dimension

def build_database(df, path=ROOT/"database/netflix.db"):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix(".building.db")
    if temporary.exists():
        temporary.unlink()
    try:
        with closing(sqlite3.connect(temporary)) as con, con:
            con.executescript((ROOT/"sql/schema.sql").read_text(encoding="utf-8"))
            con.execute("PRAGMA foreign_keys=ON")
            titles=df.copy()
            titles["date_added"]=titles.date_added.dt.strftime("%Y-%m-%d")
            titles.to_sql("titles",con,if_exists="append",index=False)
            for col,label,table,dim in [("country","country","title_countries","countries"),("listed_in","genre","title_genres","genres"),("director","director","title_directors",None),("cast","performer","title_cast",None)]:
                pairs=explode_dimension(df,col,label)
                if dim:
                    pairs[[label]].drop_duplicates().to_sql(dim,con,if_exists="append",index=False)
                pairs.to_sql(table,con,if_exists="append",index=False)
            if con.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Foreign-key integrity check failed")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path

def run_queries(path, output_dir=None):
    sql=(ROOT/"sql/analysis_queries.sql").read_text(encoding="utf-8")
    entries=re.split(r"(?m)^-- (Q\d+) \| (.+)\n",sql)[1:]
    results={}
    with closing(sqlite3.connect(path)) as con:
        for i in range(0,len(entries),3):
            key,description,statement=entries[i:i+3]
            frame=pd.read_sql_query(statement,con)
            results[key]=(description,frame)
            if output_dir is not None:
                output_dir=Path(output_dir)
                output_dir.mkdir(parents=True,exist_ok=True)
                frame.to_csv(output_dir/f"{key}.csv",index=False)
    return results
