# Inventra — Deep Technical Audit & Validation Report

This report records verified outcomes across Python, statistical testing, forecasting evaluation, **Microsoft SQL Server 2022 (`InventraDB`)** live execution, Power BI PBIP/PBIR static validation, and repository independence checks.

---

## 1. Verification Status Summary

| Component | Verification Scope | Status | Evidence & Audit Notes |
| :--- | :--- | :--- | :--- |
| **Python Data Pipeline (`python/data_prep.py`)** | Schema, `73,100` rows, exact base-10 `ROUND_HALF_UP` financials, invalid/zero forecast isolation, depletion proxy, star-schema CSV export | **COMPLETED AND VERIFIED** | Exit code 0; 7 CSVs exported (`dim_date`: 731, `dim_store`: 5, `dim_product`: 20, `dim_category`: 5, `dim_region`: 4, `dim_market_context`: 32, `fact_daily_inventory_sales`: 73,100). |
| **Statistical & Forecasting Audit (`python/analytics.py`)** | Executive KPIs, Levene + Kruskal-Wallis, 100-pair FE cluster-robust OLS, within-cell paired test, symmetric 2×2 ML holdout | **COMPLETED AND VERIFIED** | Exit code 0; `reports/analytics_summary.json` regenerated (`$550,228,884.91` gross, `$55,257,528.65` discount, `$494,971,356.26` net). |
| **Diagnostic Figures (`python/charts.py`)** | 5 multi-panel high-resolution PNG figures styled with **Inventra** brand palette (`#14283F`, `#159A91`, `#E6A23C`, `#F5F7FA`, `#8391A2`) | **COMPLETED AND VERIFIED** | All 5 PNGs regenerated and visually reviewed (`fig01`–`fig05` under `reports/figures/`). |
| **Automated Test Suite (`tests/test_pipeline.py`)** | 8 test suites: raw DQ, FK integrity, inventory edge cases, SQLite parity, base-10 financial precision & T-SQL parity, stock-health boundaries, PBIP static integrity, branding/independence check | **COMPLETED AND VERIFIED** | `ALL_INVENTRA_TESTS_PASSED` (exit code 0). |
| **SQL Server 2022 (`sql/**/*.sql`, `InventraDB`)** | Isolated verification container (`mcr.microsoft.com/mssql/server:2022-latest`, port `127.0.0.1:1434`), all 6 scripts executed strictly in order, live KPI & grain-duplicate check | **COMPLETED AND VERIFIED** | Exit code 0; `reports/sql_execution_log.txt` recorded live output (`73,100` rows, `0` grain duplicates, exact `$0.00` discrepancy vs Python). Original `retailledger-sql` / `RetailLedgerDB` was NOT touched; ephemeral container removed after verification. |
| **Jupyter Notebooks (`notebooks/*.ipynb`)** | Updated imports (`from python.*`), Inventra titles, fixed stale `47.93%` / "Stockouts" markdown wording in Notebook 02, re-executed end-to-end | **COMPLETED AND VERIFIED** | Executed non-interactively via `jupyter nbconvert --execute --inplace` with persisted outputs (see session verification). |
| **Power BI PBIP Model & PBIR Report (`powerbi/`)** | Renamed to `Inventra.*`, custom `InventraTheme.json`, all 7 `File.Contents` paths updated to `Inventra`, 52 visuals restyled (`card` `24pt`, `tableEx` `#14283F` headers, `8px` radius), 32 DAX measures, 4 PBIR pages | **COMPLETED AND VERIFIED (Static)** | Static JSON parsing and visual/column/measure reference checks passed (`tests/test_pipeline.py`). |
| **Power BI Live GUI Render & Screenshots (`assets/dashboard/`)** | Visual rendering inside Power BI Desktop and fresh PNG/PDF export | **BLOCKED (GUI Required)** | `PBIDesktopStore.exe` is installed on the host, but cannot render/export PDF or PNGs headlessly from the CLI. Legacy `RetailLedger` screenshots were archived outside the repo rather than misrepresented as `Inventra` screenshots. |

---

## 2. Live Cross-Engine Reconciliation (`InventraDB` vs Python)

| Metric | Python (`python/analytics.py`) | SQL Server 2022 (`InventraDB`) | Discrepancy |
| :--- | ---: | ---: | ---: |
| Total Records | `73,100` | `73,100` | `0` |
| Active Days | `731` | `731` | `0` |
| Grain Duplicates (`Date × Store × Product`) | `0` | `0` | `0` |
| Total Units Sold | `9,975,582` | `9,975,582` | `0` |
| Total Units Ordered | `8,041,327` | `8,041,327` | `0` |
| Total Opening Inventory | `20,063,748` | `20,063,748` | `0` |
| Gross Revenue | `$550,228,884.91` | `$550,228,884.91` | `$0.00` |
| Discount Amount | `$55,257,528.65` | `$55,257,528.65` | `$0.00` |
| Net Revenue | `$494,971,356.26` | `$494,971,356.26` | `$0.00` |
| Discount Leakage % | `10.04%` | `10.04%` | `0.00 pp` |
| Weighted Avg Net Price | `$49.62` | `$49.62` | `$0.00` |
| Overall Sell-Through % | `49.72%` | `49.72%` | `0.00 pp` |
| Inventory Depletion Days (Proxy) | `369` | `369` | `0` |
| Negative Forecast Rows | `673` | `673` | `0` |
| Zero Forecast Rows | `0` | `0` | `0` |
| Valid Forecast Rows | `72,427` | `72,427` | `0` |
| Forecast MAE | `8.338` | `8.338` | `0.000` |
| Forecast Mean Bias | `+5.030` | `+5.030` | `0.000` |

---

## 3. Core Analytical Integrity Safeguards

1. **Invalid/Zero Forecast Isolation (`673` negative, `0` zero):** Excluded from forecast-ratio stock health & excess/shortage sums (`Overstocked (>2x Forecast)` = `34,366` = `47.01%` of all `73,100` / `47.45%` of `72,427` valid forecasts).
2. **Stale Notebook Note Fixed:** Corrected a legacy markdown line in `notebooks/02_inventory_demand_and_pricing_deep_dive.ipynb` that previously cited `47.93%` and called depletion days "Stockouts".
3. **Stockout Terminology:** Consistently reported `Units_Sold == Inventory_Level` (`369` days) as **Inventory Depletion Days (Potential Stockout Proxy)**.
4. **Statistical Methodology:** Exact within-`(Store_ID × Product_ID)` pair fixed-effects OLS (100 clusters, `p >= 0.489` on `Units_Sold`; `-$392.97` to `-$1,484.22`, `p < 0.0001` on `Net_Revenue`) and Levene-validated Kruskal-Wallis (`W = 0.3350, p = 0.8545`; `H = 1.6936, p = 0.7919`). No causal claims are made from synthetic observational data.
5. **Independent Branding & Paths:** Verified zero stale `RetailLedger`, `RetailLodger`, or `retailledger-sql` references across `python/`, `sql/`, `config/`, and `powerbi/`.
