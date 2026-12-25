# Inventra — Power BI Setup & Visual Design Guide

## 1. Project Format & Architecture

The dashboard is built in **Power BI Project (PBIP)** format using the enhanced **PBIR** report definition (`powerbi/Inventra.pbip`):

- `powerbi/Inventra.pbip` — PBIP entry point
- `powerbi/Inventra.SemanticModel/model.bim` — 7-table star schema (`dim_date`, `dim_store`, `dim_product`, `dim_category`, `dim_region`, `dim_market_context`, `fact_daily_inventory_sales`) + `_Measures` (**32 DAX measures**)
- `powerbi/Inventra.Report/definition/` — 4 redesigned interactive report pages (`89` total visual containers including navigation shell, accent rules, insight panels, and `69` data/UI visuals)
- `powerbi/Inventra.Report/StaticResources/RegisteredResources/InventraTheme.json` — Custom **Inventra** retail analytics corporate theme

## 2. Redesigned Dashboard Architecture (Distinct from RetailLedger)

Unlike the legacy top-header + uniform KPI row + 2×2 grid layout, **Inventra** uses a **deep-navy vertical navigation rail (`164px`, `#14283F`)** with a native vertical `pageNavigator`, compact right-aligned filter dock, and **four unique asymmetric page layouts**:

1. **Executive Overview (`ReportSectionExec`):** Hero `#14283F` `Net Revenue` KPI + 4 compact cards; 68%/32% middle split featuring a large `Monthly Gross vs Net Revenue` line chart alongside `Net Revenue by Store`; 3-column bottom band combining `Net Revenue by Category` (column chart), `Daily-Normalized Unit Velocity` (area chart), and an `Executive Insights` callout panel.
2. **Inventory & Replenishment (`ReportSectionInv`):** Dedicated left vertical 4-KPI risk tower (`Avg Opening Inventory`, `Avg Units Ordered`, `Depletion Days [Proxy]`, `Understocked Days`); hero `Stock Health Distribution` paired with highlight `Overstocked %` & `Est. Shortage Units` cards + proxy definition note; middle band (`Ordering Disconnect` + `Category Risk` horizontal bars); full-width `1080px` bottom `Store × Product Replenishment Risk Detail` table with conditional data bars on `Inventory Depletion Days` and `Estimated Shortage Units`.
3. **Pricing & Products (`ReportSectionPricing`):** 4-card top pricing strip; full-height `544px` left SKU portfolio leaderboard (displaying all 20 products without vertical scrolling); right dual discount-tier comparison charts (`Avg Units Sold` vs `Avg Net Revenue`); horizontal observational pricing takeaway banner; wide `Competitor Price Position & Promo Summary` table with conditional data bars.
4. **Forecast Audit & Context (`ReportSectionForecast`):** 4 error KPI cards + navy `Total Records Audited` scope card; middle 3-panel row (`Forecast MAE & Mean Bias by Category`, `Forecast Direction Split`, and `Model & Data Limitations` callout); asymmetric bottom row (`Store × Category Forecast Error Audit` table with conditional data bars + `Season × Weather` context chart).

## 3. Brand Palette

| Role | Hex | Usage |
| :--- | :---: | :--- |
| Deep Navy | `#14283F` | Left navigation rail, hero KPI cards, table headers, primary series |
| Teal | `#159A91` | Active nav state, secondary series, accent rules, highlights |
| Soft Mint | `#DDF3ED` | Insight panels, table totals, highlight KPI card |
| Warm Amber | `#E6A23C` | Discount leakage, depletion/bias warnings, negative anomalies |
| Light Background | `#F5F7FA` | Canvas background, alternating table rows |
| Dark Text | `#263445` | Body text, axis labels, table cells |
| Neutral Grey | `#8391A2` | Subtitles, secondary series/grid |

## 4. Opening & Refreshing Locally

1. Ensure the processed star-schema CSVs exist under `data/processed/` (run `python -m python.data_prep` if needed).
2. Double-click `powerbi/Inventra.pbip` to open in **Power BI Desktop**.
3. If opening on a different machine or directory, update the `File.Contents(...)` folder path in Power Query (**Transform data → Data source settings → Change Source**) to point to your local `Inventra/data/processed/` directory.
4. Click **Refresh** on the Home ribbon to reload all 7 tables and evaluate all 32 DAX measures.

## 5. Exporting the Two README Preview Screenshots

After opening `powerbi/Inventra.pbip` in Power BI Desktop and visually checking all 4 pages:

1. Capture/export **Executive Overview** to `assets/dashboard/01_executive_overview.png` (embedded in `README.md`).
2. Capture/export **Inventory & Replenishment** to `assets/dashboard/02_inventory_replenishment.png` (embedded in `README.md`).
3. Optionally export `Pricing & Products` and `Forecast Audit & Context` under `assets/dashboard/` for documentation only (do not embed them in `README.md`).
4. Confirm zero truncated KPI values, zero clipped labels, and correct left-rail navigation highlight before committing.
