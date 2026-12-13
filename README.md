# ASOS BI Dashboard (BIDM - Group 5, Streamlit)

Interactive dashboard for the BIDM project (ASOS online retail, synthetic data, 2024-2025, GBP). It serves the two stakeholders and presents the three Data Mining results.

| Page | File | Business questions |
|---|---|---|
| Executive Overview | `app.py` | BQ1-BQ3 snapshot, KPIs, data health |
| Sophie Bennett - Merchandising & Returns | `pages/1_Merchandising_and_Returns.py` | BQ1-BQ4, BQ5/BQ10 summaries |
| Marcus Hale - Customer & Market | `pages/2_Customer_and_Market.py` | BQ6-BQ9, BQ10 summary |
| Association Rules (Apriori) | `pages/3_Association_Rules.py` | BQ5 |
| RFM Segmentation (K-Means) | `pages/4_RFM_Segmentation.py` | BQ8, BQ9 |
| Return Prediction | `pages/5_Return_Prediction.py` | BQ10 |

## Run it
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## Project layout
```
app.py                      Executive Overview (entry point)
pages/                      5 pages (Streamlit multipage)
bidm_core.py                data loading, KPI formulas, evaluation metrics, data-health checks (no Streamlit)
bidm_ui.py                  theme, cached loaders, sidebar filters, KPI cards
data/                       ASOS_CLean.csv + Group 2 outputs (association_rules, customer_segments, return_predictions)
tests/                      run_checks.py (data/KPI) and smoke_pages_stubbed.py (page logic)
.streamlit/config.toml      theme
Python_Dashboard_Insights.md      business insights, answers to BQs, recommendations
Python_Dashboard_Test_Report.md   test report and manual UI checklist
```

## Data source: CSV (default) or SQL Server Gold view
By default the app reads `data/` with relative paths. To read the Gold layer instead, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and set `[sql] conn_str` and `query` (or set the environment variables `BIDM_SQL_CONN` and `BIDM_SQL_QUERY`). Also `pip install sqlalchemy pyodbc`. The query must return the order-line grain with the columns listed in `bidm_core.REQUIRED_ORDER_COLS`. If the connection fails the app says so and falls back to the CSV. Segments, rules and predictions always come from the Group 2 CSV files.

## KPI rules (from 01_Business_Context_Stakeholders_KPIs.docx)
Revenue KPIs use Delivered lines only. Return Rate = Returned / (Delivered + Returned); Cancelled excluded. Orders and customers are distinct counts (not additive across groups). Repeat Customer Rate uses all statuses. Deltas compare with the same dates one year earlier.

## Tests
```bash
python tests/run_checks.py            # 65 data, KPI and filter checks (pandas/numpy only)
python tests/smoke_pages_stubbed.py   # runs every page with stub Streamlit/Plotly across 13 filter scenarios + a navigation test
```

## Deploy (Streamlit Community Cloud)
```bash
git init && git branch -M main
git add . && git commit -m "feat: launch ASOS BI dashboard"
git remote add origin https://github.com/<user>/<repo>.git
git push -u origin main
```
Then on share.streamlit.io: Create app, pick the repo, branch `main`, file `app.py`. Do not commit `.streamlit/secrets.toml`.
