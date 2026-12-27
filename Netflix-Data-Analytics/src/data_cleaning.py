"""Validate and prepare the historical Netflix catalogue without imputation."""
from pathlib import Path
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/netflix_titles.csv"
CLEAN = ROOT / "data/processed/netflix_cleaned.csv"
REQUIRED = ("show_id", "type", "title", "director", "cast", "country",
            "date_added", "release_year", "rating", "duration", "listed_in", "description")
DURATION = re.compile(r"^(\d+)\s+(min|seasons?)$", re.I)

def clean_data(raw: pd.DataFrame):
    """Return clean titles and audit; reject missing IDs or contradictory IDs."""
    missing = set(REQUIRED) - set(raw.columns)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    df = raw.loc[:, list(REQUIRED)].copy()
    for col in REQUIRED:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    audit = {"rows_before": len(df), "missing_before": df.isna().sum().to_dict()}
    df = df.drop_duplicates()
    audit["exact_duplicates_removed"] = len(raw) - len(df)
    if df.show_id.isna().any() or df.show_id.duplicated().any():
        raise ValueError("Missing or conflicting show_id; resolve source rows before processing.")
    if df.title.isna().any():
        raise ValueError("Missing title; resolve source rows before processing.")
    df["type"] = df["type"].str.lower().map({"movie":"Movie", "tv show":"TV Show"}).astype("string")
    if df["type"].isna().any():
        raise ValueError("Unexpected content type; expected Movie or TV Show.")
    raw_dates = df.date_added.copy()
    df["date_added"] = pd.to_datetime(df.date_added, format="%B %d, %Y", errors="coerce")
    audit["invalid_dates"] = int((raw_dates.notna() & df.date_added.isna()).sum())
    df["addition_year"] = df.date_added.dt.year.astype("Int64")
    df["addition_month"] = df.date_added.dt.month.astype("Int64")
    df["addition_quarter"] = df.date_added.dt.quarter.astype("Int64")
    raw_years = df.release_year.copy()
    numeric = pd.to_numeric(df.release_year, errors="coerce")
    year_valid = numeric.between(1800, 2100) & numeric.mod(1).eq(0)
    df["release_year"] = numeric.where(year_valid).astype("Int64")
    audit["invalid_release_years"] = int((raw_years.notna() & df.release_year.isna()).sum())
    # Known data-entry pattern: a duration mistakenly placed in rating.
    misplaced = df.rating.str.fullmatch(DURATION, na=False) & df.duration.isna()
    df.loc[misplaced, "duration"] = df.loc[misplaced, "rating"]
    df.loc[misplaced, "rating"] = pd.NA
    audit["misplaced_durations_corrected"] = int(misplaced.sum())
    df["rating"] = df.rating.str.upper()
    parts = df.duration.str.extract(DURATION)
    qty = pd.to_numeric(parts[0], errors="coerce")
    units = parts[1].str.lower()
    df["movie_minutes"] = qty.where(df.type.eq("Movie") & units.eq("min") & qty.gt(0)).astype("Int64")
    df["tv_seasons"] = qty.where(df.type.eq("TV Show") & units.isin(["season", "seasons"]) & qty.gt(0)).astype("Int64")
    audit["invalid_or_inconsistent_durations"] = int((df.duration.notna() & df.movie_minutes.isna() & df.tv_seasons.isna()).sum())
    df["release_to_addition_years"] = (df.addition_year - df.release_year).astype("Int64")
    audit["negative_year_gaps"] = int(df.release_to_addition_years.lt(0).sum())
    audit.update(rows_after=len(df), missing_after=df.isna().sum().to_dict())
    return df.reset_index(drop=True), audit

def explode_dimension(df, column, label=None):
    """One unique title/token pair; missing values are excluded, not guessed."""
    label = label or column
    out = df[["show_id", column]].dropna().copy()
    out[column] = out[column].str.split(",")
    out = out.explode(column)
    out[column] = out[column].str.strip()
    return out.loc[out[column].ne("")].drop_duplicates().rename(columns={column:label})

def load_clean(path=CLEAN):
    df = pd.read_csv(path, dtype={"show_id":"string"})
    df["date_added"] = pd.to_datetime(df.date_added, errors="coerce")
    for col in ["release_year","addition_year","addition_month","addition_quarter",
                "movie_minutes","tv_seasons","release_to_addition_years"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    for col in REQUIRED:
        if col not in ["release_year","date_added"]:
            df[col] = df[col].astype("string")
    return df

def prepare(raw_path=RAW, clean_path=CLEAN):
    if not Path(raw_path).is_file():
        raise FileNotFoundError(f"Dataset missing: {raw_path}. Download the source CSV from Kaggle; see README.md.")
    df, audit = clean_data(pd.read_csv(raw_path, dtype="string"))
    if df.empty:
        raise ValueError("Dataset contains no titles.")
    Path(clean_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_path, index=False)
    return df, audit

def write_audit(audit, path=ROOT/"reports/data_quality_report.md"):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Data quality report", "", "Missing catalogue attributes remain unknown; multi-value dimensions are not imputed.", ""]
    for key, value in audit.items():
        if isinstance(value, dict):
            lines += [f"## {key.replace('_',' ').title()}", "", "| Column | Missing |", "|---|---:|"] + [f"| {k} | {v} |" for k,v in value.items()] + [""]
        else:
            lines.append(f"- {key.replace('_',' ').capitalize()}: {value}")
    path.write_text("\n".join(lines)+"\n", encoding="utf-8")
