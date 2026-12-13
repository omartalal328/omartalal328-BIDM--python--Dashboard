# Python Dashboard - Test Report

**Project:** BIDM - ASOS Online Retail Analytics | **Group 5 - Python Dashboard (Streamlit)** | **Test date:** 12 Dec 2026

## 1. Scope and honest status

| Area | How it was tested | Status |
|---|---|---|
| Data quality and reconciliation (orders, segments, predictions, rules) | `tests/run_checks.py` (12 checks, also shown live in the app's "Data health checks" panel) | **PASS 12/12** |
| KPI correctness against the agreed definitions | `tests/run_checks.py`: independent re-computation from the raw CSV, 53 checks (KPIs, additivity, status rules, prior-year window, AUC vs scikit-learn, risk bands, gains, filter logic) | **PASS 53/53** |
| Page logic (app.py + 5 pages) under filter scenarios | `tests/smoke_pages_stubbed.py`: runs every script on the real data with stubbed Streamlit/Plotly, 13 scenarios x 6 scripts + a 5-page navigation run | **PASS** (all runs complete; the empty-filter scenario stops cleanly with a hint, as designed) |
| Visual rendering, real Streamlit/Plotly behaviour, browser/mobile, SQL connection | Manual checklist in section 4 | **NOT YET EXECUTED** - Streamlit and Plotly were not installed in the test environment and it had no network access |

The automated tests show that the numbers and the Python logic are correct. They do **not** prove that every chart renders correctly in a browser. Please run the checklist in section 4 on your machine before submitting and fill in the last column.

## 2. Environment

Python 3.12.3, pandas 3.0.6, numpy 2.5.4, scikit-learn (only for the AUC cross-check). Target runtime: `requirements.txt` (streamlit >= 1.40 and < 1.50, pandas >= 2.0, plotly >= 5.20). `use_container_width` is used through two wrapper functions in `bidm_ui.py` (`show`, `table`), so it can be changed in one place if a newer Streamlit version requires `width="stretch"`.

## 3. Automated results

### 3.1 Reconciliation (also visible in the app)
All 12 pass: one row per order line (0 duplicates); valid statuses; period 2024-01-01 to 2025-12-31; net = gross - discount on every line; `is_returned` consistent with status; segment monetary total £534,751.47 equals Delivered net revenue £534,751.47; 3,000 unique segment customers, all present in orders; 16,033 scored lines = exactly the Delivered + Returned lines; probabilities within 0.018-0.785; actual labels match orders; all 17 rule items are real sub-categories; all 33 rules have lift > 1.

### 3.2 KPI verification (full period)
Gross £595,300.71; Discount £60,549.24; Net £534,751.47; Orders 8,145; Units 15,429; AOV £65.65; Return Rate 22.42%; Returned Value £183,688.97; Cancellation 3.68%; Active Customers 2,844; Repeat Customer Rate 67.97%; Avg Rating 3.91; Discounted Share 36.48%; Revenue per Customer £188.03. Each matches an independent calculation. Grouped summaries (category, country, device, payment, month, discount band) add back to the total revenue and line count. Distinct-count rule confirmed: category order counts sum to more than the distinct total. Cancelled and Returned lines contribute zero revenue. YoY 2025 vs 2024 net revenue: +70.3%. Test-split AUC 0.6918 equals scikit-learn's value; risk bands are monotonic (12.6% / 25.0% / 41.3%).

### 3.3 Scenarios in the stubbed smoke test
Default (2025 vs 2024); all dates (no prior year); UK + Mobile App; narrow slice (Netherlands + Beauty, 2024); empty slice (must show a warning and stop cleanly); Klarna only (2024); all rule strengths + all scored lines + age-group breakdown + high threshold.

### 3.4 Defects found and fixed during testing
| # | Defect | Found by | Fix |
|---|---|---|---|
| 1 | Association Rules page crashed with `KeyError: 'pair'` when building the "strongest bundle" insight | smoke test | read `pair_key` from the un-renamed table |
| 2 | Overview crashed with `IndexError` when narrow filters left no category with 100+ lines (return-hotspot insight) | smoke test (narrow slice) | fall back to all remaining categories |

## 4. Manual UI test checklist (to execute: `pip install -r requirements.txt`, then `streamlit run app.py`)

| # | Test | Expected | Result (fill in) |
|---|---|---|---|
| 1 | App starts, no traceback, sidebar visible on every page | Overview loads with 6 KPI cards | |
| 2 | Default date range 1 Jan 2025 to 31 Dec 2025 | KPI deltas shown (YoY vs 2024) | |
| 3 | Select the full range 2024-2025 | Deltas hidden, caption explains why | |
| 4 | Pick only a start date | Sidebar asks for an end date, no error | |
| 5 | Country + Category + Device + Payment filters together | All charts and KPIs update, filter label in the caption | |
| 6 | Filter combination with no data | Warning shown, page stops cleanly | |
| 7 | Overview: trend chart, category chart, insight boxes, page links | Render; links open the right pages | |
| 8 | Sophie page: 5 tabs, treemap, product slider, scorecard progress bars | Render; slider changes the top-N chart | |
| 9 | Marcus page: 4 tabs, heatmap, Klarna insight, segments tab | Render; segments tab states filters do not apply | |
| 10 | Association Rules: sliders, strength filter, bundle table, empty result (set lift to max and strength to Weak only) | Warning on empty, no traceback | |
| 11 | RFM page: segment selection, scatter, box plot, download | Render; empty selection shows a warning | |
| 12 | Return Prediction: threshold slider, split radio, breakdown selector, risk table filters | Metrics and confusion matrix change with the threshold | |
| 13 | Download buttons (Overview, Sophie, Association Rules, RFM, Return Prediction, Marcus) | CSV files open in Excel with correct columns | |
| 14 | Data health panel (Overview) | 12 checks, all PASS | |
| 15 | Phone-size browser window | Pages usable, charts scroll/resize | |
| 16 | Optional SQL mode: set `[sql]` in `.streamlit/secrets.toml` with a view exposing the required columns | Sidebar says "SQL Server (Gold view)"; on failure a warning appears and the CSV is used | |
| 17 | Dark theme (restyle): sidebar active-page pill, KPI card pills, chart cards, tabs, alerts, tables, buttons | Readable text everywhere, no light-theme leftovers, no dark-on-dark series | |

## 5. Known limitations and assumptions
- SQL Server loading is implemented (`bidm_core.load_orders_sql`, optional `sqlalchemy` + `pyodbc`) but could not be tested without access to the Group 1 Gold layer. The view name in `secrets.toml.example` is a placeholder.
- Segments, association rules and return predictions come from Group 2's CSV files and are not recomputed by the dashboard; the filters do not apply to them (stated on each page).
- Date filters apply to order date; the prior-year comparison is the same dates one year earlier, shown only when that window exists in the data.
- Avg Rating covers all non-null ratings (the business document does not restrict it to a status).
- The datasets are synthetic; conclusions are for the academic exercise.

## 6. Reproducibility
`python tests/run_checks.py` (data and KPI checks, needs pandas/numpy only) and `python tests/smoke_pages_stubbed.py` (page logic) are deterministic and take a few seconds. Both exit with a non-zero code on any failure.


## 7. Filter fix (sidebar) - what changed and how it is tested
Problems found in the previous sidebar: (1) every selection was reset after visiting Association Rules, RFM or Return Prediction, because Streamlit drops widget state on pages that do not draw the widget; (2) picking only a start date blanked the whole page; (3) the KPI cards said "Year to date" for any range starting on 1 January; (4) the Association Rules sliders could have a maximum below the real maximum because of rounding; (5) an empty result only said "no lines match".

Fixes: a Period selector (calendar years, All time, Last 12 months, Last 90 days, Custom range) replaces the raw date box; selections are kept across all pages and invalid saved values are repaired; a Reset filters button; option labels show line counts for the chosen period; a live "N of M lines match" counter; a mid-selection custom range keeps showing the previous range; an empty result tells you which filter to clear and how many lines you would get back; KPI sub-titles show the real period; slider maxima use ceil; pages 3-5 show a note that the order filters do not apply to them.

Tests: 13 pure-function checks (period resolution, inclusive dates, partitions add up to the total, AND/OR logic, empty-result diagnosis) and a stubbed navigation run (page 1 -> Association Rules -> RFM -> Return Prediction -> page 2). Mutation check: with the persistence fix switched off, the navigation test fails, so it does detect the original bug. The widgets themselves (selectbox, multiselect, date_input, button) must still be exercised in a real browser: checklist items 2-6 and 18-21 above/below.

| # | Test | Expected | Result (fill in) |
|---|---|---|---|
| 18 | Choose Year 2024, Country = Germany, then open Association Rules, RFM, Return Prediction, then Sophie page | Period and country still selected, KPIs reflect them | |
| 19 | Reset filters button | Period back to the latest year, all dimension filters empty | |
| 20 | Custom range: click only the start date | Sidebar says to pick an end date; page keeps showing the previous range, no blank page | |
| 21 | Country = Netherlands + Category = Beauty + Payment = Klarna, Custom range 1-2 Jan 2024 | Warning names which filter to clear and how many lines come back | |

Overview chart (your custom version): the revenue axis was fixed at 0-50k with a 25k step and the return-rate axis at 0-25%, so filters such as Klarna only, Womenswear (return rate above 25%) or a small country made the line disappear and the bars look flat. Both axes now follow the filtered data (never below 25% for the rate), and the month labels include the year when more than 12 months are shown. Checklist item 22: choose Payment = Klarna and confirm the return-rate line is visible; choose Country = Netherlands and confirm the bars fill the chart.

### Review of the latest version (13 Dec 2026)
Found and fixed: on the Sophie page, the "Return rate by category / sub-category" chart set its axis to `[0, nan]` when the current filters left no group with 30+ lines (for example Netherlands + Beauty at sub-category level), which gives a blank or broken chart; it now shows a short message and a valid axis. The smoke test now scans every figure for NaN/inf axis ranges and uses a generic Plotly stub, so new chart types (Pie, Heatmap, ...) no longer need the stub to be edited. Also added to the package: `.streamlit/config.toml` (dark theme base; without it Streamlit's default text colour is dark on the dark page background) and `.gitignore`. Checklist item 23: open the app with no `.streamlit` folder removed and confirm text is readable everywhere.
