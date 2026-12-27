# Verification record

Environment: Linux sandbox, Python 3.12.16. Source: official Kaggle download, exact CSV checksum in data/SOURCE.md. All reported catalogue findings are based on that source, not synthetic fixtures.

| Check | Observed result |
|---|---|
| Full analytics pipeline | PASS — 8,807 unique titles, 15 PNG charts, 24 SQL query outputs |
| Pytest (final run) | 17 passed, 1 third-party deprecation warning (10.31 s) |
| SQLite schema/foreign keys | PASS in integration tests; actual dataset integrity verified during pipeline |
| Dashboard with no dataset | PASS in first test run, displays explicit upload instructions |
| Dashboard fixture pages/filter/reset | PASS via Streamlit AppTest |
| Dashboard with actual dataset | PASS — all eight pages executed, overview KPI 8,807, Movie filter 6,131 |
| Streamlit server | Started; HTTP /_stcore/health returned `ok` |
| Notebook schemas | PASS — all three validated with nbformat |
| Notebook code cells | PASS — 13 cells ran in sequence with the actual dataset using in-process IPython |
| Full Jupyter kernel execution | Not verified: sandbox blocks both TCP and IPC ZeroMQ kernel sockets |
| Chart visual inspection | All 15 PNG figures rendered and reviewed |
| Browser screenshot | Not available: the installed Chromium launcher could not locate its executable. Real chart previews are included instead. |
| Windows launcher | Script provided; Windows PowerShell runtime unavailable in this environment |
| Live Streamlit Cloud deployment | Not performed; instructions provided |

No failing pytest tests. The single warning is a third-party anyio plugin deprecation for pytest 10, not a project test failure. Notebooks are delivered without cached outputs so they remain portable; execute them locally in Jupyter to display full results. Browser-level visual rendering and actual Windows execution are not claimed.

Synthetic fixtures in tests only are labeled artificial; the original CSV, processed CSV, database, charts, SQL exports, insights and statistical report are generated from the real dataset.

## Final pytest output

```text
.................                                                        [100%]
../../../../opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14
17 passed, 1 warning in 10.31s
```

## Actual notebook cell execution

```text
PASS 01_data_cleaning.ipynb cell 2
PASS 01_data_cleaning.ipynb cell 4
PASS 01_data_cleaning.ipynb cell 6
PASS 01_data_cleaning.ipynb cell 7
ALL CELLS PASS 01_data_cleaning.ipynb
PASS 02_exploratory_analysis.ipynb cell 2
PASS 02_exploratory_analysis.ipynb cell 4
PASS 02_exploratory_analysis.ipynb cell 6
PASS 02_exploratory_analysis.ipynb cell 8
PASS 02_exploratory_analysis.ipynb cell 10
PASS 02_exploratory_analysis.ipynb cell 12
ALL CELLS PASS 02_exploratory_analysis.ipynb
PASS 03_statistical_analysis.ipynb cell 2
PASS 03_statistical_analysis.ipynb cell 4
PASS 03_statistical_analysis.ipynb cell 6
ALL CELLS PASS 03_statistical_analysis.ipynb
```
