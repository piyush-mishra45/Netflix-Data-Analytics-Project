"""Run the full reproducible analytics pipeline from the project root."""
import argparse
from pathlib import Path
import hashlib
from .data_cleaning import ROOT, RAW, prepare, write_audit
from .analysis import descriptive, insights, recommendations
from .database import build_database, run_queries
from .visualization import save_figures

def run(raw=RAW, output=ROOT):
    output=Path(output)
    reports=output/"reports"
    reports.mkdir(parents=True,exist_ok=True)
    df,audit=prepare(raw,output/"data/processed/netflix_cleaned.csv")
    audit["source_filename"]=Path(raw).name
    audit["source_sha256"]=hashlib.sha256(Path(raw).read_bytes()).hexdigest()
    write_audit(audit,reports/"data_quality_report.md")
    figures=save_figures(df,reports/"figures")
    db=build_database(df,output/"database/netflix.db")
    queries=run_queries(db,reports/"sql_results")
    descriptive(df).to_csv(reports/"descriptive_statistics.csv",index=False)
    df[["release_year","movie_minutes"]].corr(min_periods=3).to_csv(reports/"movie_correlation.csv")
    lines=["# Catalogue findings","", "Historical source metadata only; not current Netflix figures. Multi-country/genre titles are counted once in each listed category; no inference about audience demand.", "", "## Calculated insights", ""] 
    lines += ["- "+x for x in insights(df)]
    lines += ["","## Recommendations for further analysis",""]+["- "+x for x in recommendations(df)]
    (reports/"business_insights.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"Processed {len(df)} titles; {len(figures)} charts; {len(queries)} SQL queries.")
    return df

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw",type=Path,default=RAW)
    parser.add_argument("--output",type=Path,default=ROOT)
    args=parser.parse_args()
    try:
        run(args.raw,args.output)
    except (FileNotFoundError,ValueError) as exc:
        parser.exit(1,f"Error: {exc}\n")
