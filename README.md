# Inventra – Retail Sales & Inventory Analytics

Inventra is a retail analytics project that helps understand sales performance, revenue, discounts, inventory levels, and demand forecasts across multiple stores and products. It uses **Python, Microsoft SQL Server, and Power BI** to analyze 73,100 retail records and turn them into useful business insights.

---

## 1. Project Overview

Retail businesses need to understand how their products perform, how discounts affect revenue, and whether inventory is being managed effectively.

Inventra brings these areas together through a complete analytics workflow:

- Python for data cleaning, preparation, and analysis.
- SQL Server for storing data and performing business queries.
- Power BI for interactive dashboards and visual reporting.

The project helps identify sales trends, pricing patterns, inventory risks, and forecast issues.

## 2. Business Objectives

- Analyze sales, revenue, and discount performance.
- Understand product, category, and store performance.
- Identify overstock and understock situations.
- Evaluate inventory and replenishment patterns.
- Measure demand forecast errors and identify unusual values.

## 3. Tools & Technologies

| Area                   | Technologies                                   |
| :--------------------- | :--------------------------------------------- |
| Programming & Analysis | Python, Pandas, NumPy, SciPy, Scikit-learn     |
| Database               | Microsoft SQL Server, T-SQL                    |
| Visualization          | Power BI, DAX, Power Query                     |
| Development            | Jupyter Notebook, Git, GitHub                  |

## 4. Dashboard Preview

The Inventra Power BI report contains four interactive analytical pages. The two main dashboards are shown below.

**Executive Overview**

Provides a summary of revenue, discounts, sales trends, and store and category performance.

![Executive Overview](assets/dashboard/01_executive_overview.png)

**Inventory & Replenishment**

Shows inventory health, overstock and understock patterns, potential stock depletion, and replenishment risks.

![Inventory & Replenishment](assets/dashboard/02_inventory_replenishment.png)

## 5. Dataset Overview

The project uses the synthetic *Retail Store Inventory Forecasting Dataset* by Anirudh Chauhan, available on Kaggle. Source details are provided in [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md).

| Dataset Detail    |  Count |
| :---------------- | -----: |
| Total Records     | 73,100 |
| Calendar Dates    |    731 |
| Stores            |      5 |
| Products          |     20 |
| Categories        |      5 |
| Regions           |      4 |
| Missing Values    |      0 |
| Duplicate Records |      0 |

The data covers January 2022 to January 2024, with daily records for each store and product.

## 6. Key Business Findings

| Metric                           |          Result |
| :------------------------------- | --------------: |
| Gross Revenue                    | $550,228,884.91 |
| Discount Amount                  |  $55,257,528.65 |
| Net Revenue                      | $494,971,356.26 |
| Units Sold                       |       9,975,582 |
| Sell-Through Rate                |          49.72% |
| Inventory Depletion Days (Proxy) |             369 |
| Overstocked Records              |          34,366 |
| Forecast MAE                     |           8.338 |

**Key Insights**

- **Discount performance:** Higher discount tiers reduced net revenue, but the analysis found no statistically significant increase in unit sales.
- **Inventory management:** Overstock occurred alongside potential inventory depletion, indicating opportunities to improve replenishment planning.
- **Forecast evaluation:** The supplied forecasts showed an average positive bias of 5.030 units and contained 673 negative values.

*Note: Inventory depletion is treated as a potential stockout indicator, not confirmed lost sales. Discount findings are observational and do not establish causation. Forecast evaluation does not prove real-world demand-prediction accuracy.*

## 7. Project Structure

```text
Inventra/
├── assets/          # Dashboard screenshots
├── config/          # Configuration files
├── data/            # Raw and processed datasets
├── docs/            # Project documentation
├── notebooks/       # Jupyter notebooks
├── powerbi/         # Power BI report and data model
├── python/          # Data preparation and analysis
├── reports/         # Analysis outputs and figures
├── sql/             # Database and analytical queries
├── tests/           # Automated tests
├── README.md
└── requirements.txt
```

## 8. How to Run

**1. Install dependencies**

```powershell
pip install -r requirements.txt
```

**2. Prepare the data**

```powershell
python -m python.data_prep
```

**3. Run the analysis**

```powershell
python -m python.analytics
```

**4. Generate analytical charts**

```powershell
python -m python.charts
```

**5. Run automated tests**

```powershell
python tests/test_pipeline.py
```

## 9. SQL Database Setup

Inventra uses Microsoft SQL Server with a dedicated database named `InventraDB`.

Execute the following SQL scripts in order using SQL Server Management Studio (SSMS), Azure Data Studio, or `sqlcmd`.

1. `sql/schema/01_schema_ddl.sql`
2. `sql/staging/02_etl_load_and_dq.sql`
3. `sql/transformations/03_analytical_views.sql`
4. `sql/analysis/04_sales_and_pricing_queries.sql`
5. `sql/analysis/05_inventory_replenishment_queries.sql`
6. `sql/analysis/06_demand_forecast_audit_queries.sql`

## 10. Power BI Dashboard

The Power BI report provides four analytical pages:

1. Executive Overview
2. Inventory & Replenishment
3. Pricing & Products
4. Forecast Audit & Context

**Project details:**

- Report file: `powerbi/Inventra.pbip`
- Data model: 7 tables arranged in a star schema.
- DAX: 32 analytical measures.

Open `powerbi/Inventra.pbip` in Power BI Desktop, verify the data source paths if the project has been moved, and select **Refresh** to load the data.
