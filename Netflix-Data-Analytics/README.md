# Netflix Content Analytics & Visualization System

An independent, end-to-end data analytics portfolio project. Explore a historical Netflix catalogue using Python, Pandas, NumPy, SQL, Seaborn, Matplotlib, Plotly, Jupyter and Streamlit. It is not affiliated with Netflix.

## Business problem

Understand the catalogue's content mix, recorded addition dates, geography, genres, credits, ratings and duration. Use descriptive results to identify metadata gaps and questions for further analysis—not to infer viewer demand, profitability or current streaming availability.

## Dataset

[Netflix Movies and TV Shows — Shivam Bansal, Kaggle](https://www.kaggle.com/datasets/shivamb/netflix-shows). The original CSV downloaded from the Kaggle dataset API is included in `data/raw/netflix_titles.csv`. Kaggle's dataset metadata reports **CC0: Public Domain** and a last update of September 27, 2021. See `data/SOURCE.md` for provenance and checksums.

The 8,807 titles are a historical catalogue snapshot; the dataset is not a live Netflix feed. Country and genre fields can contain multiple values; counts use unique title/category pairs and therefore may sum to more than catalogue size. Missing values are not fabricated. The listed country is metadata attribution, not streaming geography.

## Windows (PowerShell) quick start

Extract the ZIP, open PowerShell in the extracted project folder, and confirm Python 3.12:

```powershell
python --version
.\start.ps1
```

If PowerShell blocks local scripts, run the manual commands below or allow only this process temporarily with `Set-ExecutionPolicy -Scope Process Bypass`, then retry. Do not change machine-wide policy.

The startup script creates a virtual environment, installs requirements, runs the pipeline (if the raw CSV exists), and opens the Streamlit server. Visit http://localhost:8501. On subsequent runs use `.\start.ps1 -SkipInstall` to avoid reinstalling dependencies.

### Manual commands

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.pipeline
python -m streamlit run dashboard/app.py
```

If activation fails, use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and the same interpreter for subsequent commands. Anaconda users may instead create and activate a Python 3.12 conda environment.

## Project structure

```text
Netflix-Data-Analytics/
  data/raw/                  Original Kaggle CSV and source notes
  data/processed/            Reproducible cleaned CSV
  notebooks/                 Three teaching notebooks
  src/                       Cleaning, statistics, visualizations, SQL, pipeline
  sql/                       Normalized schema and 24 documented SQL queries
  database/                  SQLite database
  dashboard/app.py           Eight interactive pages
  reports/                   Insights, quality report, statistics, charts, SQL results
  tests/                     Unit and integration tests
  .streamlit/config.toml     Theme configuration
  requirements.txt          Dependencies
  start.ps1                  Windows launcher
  README.md
```

## Workflow

1. **Ingest:** load CSV with explicit schema validation; inspect types, missing values and duplicates.
2. **Clean:** trim strings, remove exact duplicates, reject conflicting IDs, parse dates and release years, extract addition year/month/quarter, separate movie minutes and TV show seasons, repair a duration in the rating column only when duration is missing.
3. **Analyze:** use groupby, value_counts, explode, descriptive statistics, correlations and IQR outlier flags. Unknown values stay missing; negative approximate year gaps are retained and audited.
4. **Store:** create a normalized SQLite database with primary keys, foreign keys and indexes. Country, genre and credits have unique title-category pairs.
5. **Visualize:** save 15 figures and use Plotly for interactive exploration.
6. **Communicate:** generate data-quality, findings and recommendations reports from actual calculations.

### Notebooks

```powershell
python -m notebook
```

Run notebooks in this order using the same Python environment:
- `01_data_cleaning.ipynb` — input validation and preprocessing.
- `02_exploratory_analysis.ipynb` — category counts, timelines, 15 charts and SQLite results.
- `03_statistical_analysis.ipynb` — descriptive statistics, IQR, frequency and correlation.

### SQL

Open `database/netflix.db` using a SQLite browser, VS Code SQLite extension or Python's built-in sqlite3. Execute the queries in `sql/analysis_queries.sql` individually; each comment identifies its analytical purpose. The pipeline exports all 24 result tables to `reports/sql_results/`.

Example:
```sql
SELECT type, COUNT(*) AS titles
FROM titles
GROUP BY type;
```

### Charts

The pipeline writes all high-resolution PNG files into `reports/figures/`.

![Content mix](reports/figures/01_type.png)
![Annual additions](reports/figures/02_annual.png)
![Top listed countries](reports/figures/03_countries.png)

### Dashboard

Eight pages: Overview, Content Analysis, Country Analysis, Genre Analysis, Ratings Analysis, Historical Trends, Business Insights and Dataset Explorer. Six headline KPIs update with filters. Choose content type, country, genre, rating, addition year, release-year range or title text; choices within a dimension use OR and across dimensions use AND. Reset filters in the sidebar and export filtered CSV in Dataset Explorer.

The dashboard reads the local raw CSV when present, otherwise the processed CSV, or an uploaded raw CSV. An upload takes priority and stays in memory. Without source data the interface explicitly requests an upload.

## Key historical findings

Computed from the included source; see [business insights](reports/business_insights.md) and [data quality](reports/data_quality_report.md).

- 8,807 catalogued titles: 6,131 movies and 2,676 TV shows.
- 2019 has the largest recorded number of additions (2,016).
- United States is the most frequently listed country (3,690 titles).
- International Movies is the most frequently listed genre (2,752 titles).
- TV-MA is the most frequent known rating (3,207 titles).
- 831 titles have no listed country and 10 lack addition dates.

Do not equate catalogue count with audience popularity. Dates at the ends of the observation window may represent partial years. Movie runtime and TV seasons use different units; outliers are investigative signals. The count of listed credits depends on source formatting. Release-to-addition gaps are year differences, not elapsed dates.

## Tests

```powershell
python -m pytest tests -v
```

Or run `.\start.ps1 -Test -SkipInstall` after initial setup. Test fixtures are deliberately synthetic and used only inside temporary test directories; delivered analytics come from the real dataset. See `reports/VERIFICATION.md` for the actual verification record.

## GitHub and Streamlit deployment

Create an empty GitHub repository and run these in the project root:

```powershell
git init
git add .
git commit -m "Build Netflix catalogue analytics portfolio"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/Netflix-Data-Analytics.git
git push -u origin main
```

The raw dataset is included and can be tracked under its declared CC0 terms. Generated CSV/database/SQL outputs are ignored by Git (they are included in the ZIP for local use); chart PNGs are trackable, allowing the README previews to render on GitHub.

On [Streamlit Community Cloud](https://share.streamlit.io/), create a new app using your repository, the main branch, and main file `dashboard/app.py`. Select Python 3.12 if offered. Dependencies install from the root requirements file. The app reads the bundled dataset, or accepts uploads without an external database. No credentials or paid APIs are needed. Live deployment was not performed here.

## Future improvements

Add a trustworthy second historical snapshot for change analysis, dashboard accessibility evaluation, automated regression testing against real metadata, and audience/cost data only when obtained with permission.

Code is provided under the MIT license; the dataset has its own CC0 declaration.
