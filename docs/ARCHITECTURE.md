# Inventra — System Architecture & Execution Guide

## 1. End-to-End Architecture

```text
data/raw/retail_store_inventory.csv  (73,100 rows, DD-MM-YYYY dates)
        │
        ├──► Python Pipeline (python/)
        │      ├── config.py        Paths, thresholds, Inventra brand palette
        │      ├── data_prep.py     Schema check, DQ audit, exact base-10 financials,
        │      │                    forecast validity isolation, star-schema export
        │      ├── analytics.py     KPIs, Levene/Kruskal-Wallis, 100-pair FE OLS,
        │      │                    symmetric 2x2 chronological forecasting audit
        │      └── charts.py        5 publication-quality PNG diagnostics (reports/figures/)
        │             │
        │             ▼
        │      data/processed/*.csv (6 conformed dimensions + 1 fact table)
        │             │
        │             ▼
        │      Power BI Desktop (powerbi/Inventra.pbip)
        │        ├── Inventra.SemanticModel/model.bim (7 tables + _Measures, 32 DAX measures)
        │        └── Inventra.Report/ (4 PBIR pages + InventraTheme.json)
        │
        └──► Microsoft SQL Server (InventraDB)
               ├── sql/schema/01_schema_ddl.sql             Database, stg/dw schemas, PK/FK, computed cols
               ├── sql/staging/02_etl_load_and_dq.sql       BULK INSERT, dimension upsert, fact load, DQ checks
               ├── sql/transformations/03_analytical_views.sql   4 reusable dw.* analytical views
               └── sql/analysis/
                     ├── 04_sales_and_pricing_queries.sql
                     ├── 05_inventory_replenishment_queries.sql
                     └── 06_demand_forecast_audit_queries.sql
```

## 2. Star-Schema Design Rationale

Profiling confirmed two critical non-hierarchical properties in the raw dataset:
- Every `Store_ID` (`S001`–`S005`) appears across all **4 regions**.
- Every `Product_ID` (`P0001`–`P0020`) appears across all **5 categories**.

Accordingly, `dim_category` and `dim_region` are modeled as **independent conformed dimensions** linked directly to `fact_daily_inventory_sales` rather than attributes of `dim_store` or `dim_product`.

| Table | Role | Grain | Row Count |
| :--- | :--- | :--- | ---: |
| `dim_date` | Date dimension (`dataCategory: Time`) | 1 row per calendar date | 731 |
| `dim_store` | Store dimension | 1 row per `Store_ID` | 5 |
| `dim_product` | Product dimension | 1 row per `Product_ID` | 20 |
| `dim_category` | Category dimension | 1 row per `Category_Name` | 5 |
| `dim_region` | Region dimension | 1 row per `Region_Name` | 4 |
| `dim_market_context` | Weather × Season × Promo | 1 row per unique combination | 32 |
| `fact_daily_inventory_sales` | Fact table | 1 row per `Date × Store × Product` | 73,100 |

## 3. SQL Execution Order

Execute strictly in numeric order against `InventraDB`:

1. `sql/schema/01_schema_ddl.sql` — creates `InventraDB`, schemas `stg` and `dw`, staging table, 6 dimension tables, and fact table with persisted computed columns and constraints.
2. `sql/staging/02_etl_load_and_dq.sql` — bulk-loads `retail_store_inventory.csv`, populates conformed dimensions, loads the fact table, and outputs DQ counts.
3. `sql/transformations/03_analytical_views.sql` — creates `dw.vw_executive_kpi_summary`, `dw.vw_monthly_performance`, `dw.vw_inventory_replenishment_alerts`, and `dw.vw_discount_margin_audit`.
4. `sql/analysis/04_sales_and_pricing_queries.sql` — store ranking, MoM daily-normalized trends, ABC Pareto tiers, discount audit, competitor positioning.
5. `sql/analysis/05_inventory_replenishment_queries.sql` — stock health breakdown, category turnover, Store × Product risk matrix, replenishment calibration.
6. `sql/analysis/06_demand_forecast_audit_queries.sql` — forecast bias/MAE/RMSE, direction split, Store × Category error audit, debiased counterfactual.

## 4. Analytical Methodology & Known Limitations

- **Synthetic Observational Data:** All 73,100 records originate from a synthetic Kaggle dataset; discount/price findings reflect statistical *association*, not causal store experiments.
- **No Unmet-Demand Column:** `Units_Sold == Inventory_Level` (`369` records) is reported strictly as **Inventory Depletion Days (potential stockout proxy)** — not confirmed lost sales.
- **Invalid Forecast Isolation:** `673` negative `Demand_Forecast` values (`0` zero values) are preserved verbatim and flagged as `Invalid/Zero Forecast`, excluded from stock-ratio and excess/shortage calculations.
- **Ex-Ante vs Constrained Forecasting:** Opening `Inventory_Level` bounds `Units_Sold`, creating an apparent `R² ≈ 0.34` lift when included. Without same-day stock, models achieve `R² ≈ 0.000`, and `Inventory_Level` itself cannot be predicted from `t-1` (`R² = 0.00077`).
- **Financial Precision Parity:** Both Python (`decimal.Decimal` `ROUND_HALF_UP`) and T-SQL (`DECIMAL(14, 2)`) apply exact base-10 commercial rounding per row so `Gross_Revenue - Discount_Amount = Net_Revenue` with `$0.00` cross-engine discrepancy.
