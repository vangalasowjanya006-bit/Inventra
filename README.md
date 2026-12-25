# Inventra – Retail Sales & Inventory Analytics

Inventra is an end-to-end retail analytics project that analyzes daily store sales, discount impact, inventory health, and demand forecast accuracy across multiple stores and products. Built with Python, Microsoft SQL Server, and Power BI, it turns 73,100 daily store-product records into clear commercial and operational insights.

---

## 1. Project Introduction

Retail teams need reliable visibility into revenue trends, discount costs, stock balance, and forecast quality to make sound day-to-day decisions. Inventra integrates data preparation and statistical checks in Python, structured warehousing and analytical queries in SQL Server (`InventraDB`), and interactive reporting in Power BI. The final output is a reproducible analytics workflow paired with a four-page Power BI dashboard designed for both executive review and operational analysis.

---

## 2. Business Objectives

- Track overall retail sales, gross revenue, discount amounts, and net revenue trends across 24 complete months.
- Evaluate discount tiers and pricing behavior relative to unit sales and realized revenue.
- Assess inventory health, overstock and understock exposure, and replenishment responsiveness.
- Audit the supplied demand forecast for systematic bias, error magnitude, and invalid values.
- Compare commercial and inventory performance across stores, products, and categories.

---

## 3. Tools & Technologies

- **Python:** Pandas, NumPy, SciPy, Scikit-learn, Matplotlib, Seaborn
- **Database:** Microsoft SQL Server, T-SQL (`InventraDB`)
- **Visualization:** Power BI, DAX, Power Query
- **Development:** Jupyter Notebook, Git, GitHub

---

## 4. Dashboard Preview

The Power BI report contains four analytical pages in total. Below are the two primary dashboard views.

**Dashboard 1 — Executive Overview**

Summarizes net and gross revenue, discount leakage, daily-normalized sales trends, store and category performance, and key business takeaways.

![Executive Overview](assets/dashboard/01_executive_overview.png)

**Dashboard 2 — Inventory & Replenishment**

Highlights stock health distribution, overstock and understock patterns, inventory depletion proxy days, replenishment ordering behavior, and Store × Product risk detail.

![Inventory & Replenishment](assets/dashboard/02_inventory_replenishment.png)

---

## 5. Dataset Overview

This project uses the synthetic *Retail Store Inventory Forecasting Dataset* created by Anirudh Chauhan on Kaggle (see [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md) for full dataset and source attribution).

- 73,100 daily store-product records
- 731 calendar dates (January 1, 2022 to January 1, 2024)
- 5 stores (`S001`–`S005`)
- 20 products (`P0001`–`P0020`)
- 5 product categories
- 4 regions
- Zero missing values
- Zero duplicate records at the intended grain (`Date × Store × Product`)

---

## 6. Key Business Findings

| Metric | Result |
| :--- | :--- |
| Gross Revenue | $550,228,884.91 |
| Discount Amount | $55,257,528.65 |
| Net Revenue | $494,971,356.26 |
| Units Sold | 9,975,582 |
| Sell-Through Rate | 49.72% |
| Inventory Depletion Days (Proxy) | 369 |
| Overstocked Records | 34,366 |
| Forecast MAE | 8.338 |

- **Discounts reduced net revenue without a detectable volume lift:** In this observational dataset, discount tiers of 5%–20% showed no statistically significant association with higher unit sales while reducing net revenue per record; this does not prove causation in real retail stores.
- **Replenishment and stock depletion appear uncalibrated:** Overstocked records (47.45% of valid-forecast rows) occurred alongside 369 inventory depletion days, while average units ordered stayed flat across stock tiers. Because the dataset lacks lost-sales records, depletion days are reported as a potential stockout proxy rather than confirmed stockouts.
- **Forecast evaluation reveals bias and anomalies:** The supplied forecast averaged +5.030 units above actual sales and contained 673 negative values (isolated from stock-ratio metrics). Forecast error metrics reflect the supplied column and must not be interpreted as proven ex-ante demand-prediction accuracy.

---

## 7. Project Structure

```text
Inventra/
├── assets/          # Dashboard preview screenshots
├── config/          # Sample SQL Server and pipeline configuration
├── data/            # Raw CSV and processed star-schema datasets
├── docs/            # Architecture, KPI definitions, setup, and audit notes
├── notebooks/       # Exploratory and analytical Jupyter notebooks
├── powerbi/         # Power BI PBIP project, semantic model, and report pages
├── python/          # Data preparation, analytics, and chart scripts
├── reports/         # Validation JSON, SQL execution log, and Python figures
├── sql/             # SQL Server DDL, ETL, views, and analytical queries
├── tests/           # Automated data quality and parity tests
├── README.md        # Project overview and usage guide
└── requirements.txt # Python package dependencies
```

---

## 8. How to Run

1. **Install dependencies**

   ```powershell
   pip install -r requirements.txt
   ```

2. **Run Python data preparation**

   ```powershell
   python -m python.data_prep
   ```

3. **Run the analytics pipeline**

   ```powershell
   python -m python.analytics
   ```

4. **Run automated tests**

   ```powershell
   python tests/test_pipeline.py
   ```

5. **Open the Power BI project**

   Open `powerbi/Inventra.pbip` in Power BI Desktop and click **Refresh**.

---

## 9. SQL Database Setup

The project uses a separate Microsoft SQL Server database named `InventraDB`. Execute the six scripts strictly in order using `sqlcmd`, Azure Data Studio, or SSMS:

1. `sql/schema/01_schema_ddl.sql`
2. `sql/staging/02_etl_load_and_dq.sql`
3. `sql/transformations/03_analytical_views.sql`
4. `sql/analysis/04_sales_and_pricing_queries.sql`
5. `sql/analysis/05_inventory_replenishment_queries.sql`
6. `sql/analysis/06_demand_forecast_audit_queries.sql`

---

## 10. Power BI Dashboard

- **Entry point:** `powerbi/Inventra.pbip`
- **Analytical pages (4):** Executive Overview, Inventory & Replenishment, Pricing & Products, and Forecast Audit & Context
- **Semantic model:** Star schema with 6 conformed dimension tables (`dim_date`, `dim_store`, `dim_product`, `dim_category`, `dim_region`, `dim_market_context`) and 1 fact table (`fact_daily_inventory_sales`)
- **DAX measures:** 32 measures stored in the `_Measures` table
- **Refresh:** Open the PBIP file in Power BI Desktop, verify the local CSV folder path under **Data source settings** if moved, and click **Refresh**
