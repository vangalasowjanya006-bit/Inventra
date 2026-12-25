"""Generate publication-quality business diagnostic charts for Inventra."""

from __future__ import annotations

import json
from pathlib import Path

from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

from python.analytics import load_fact_table
from python.config import BRAND_PALETTE, FIGURES_DIR, REPORTS_DIR


PALETTE = BRAND_PALETTE
INVENTRA_CMAP = LinearSegmentedColormap.from_list(
    "inventra_seq",
    [PALETTE["mint"], PALETTE["teal"], PALETTE["navy"]],
)


def _configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "axes.edgecolor": "#D6DEE7",
            "axes.linewidth": 0.9,
            "axes.labelcolor": PALETTE["dark_text"],
            "axes.titlecolor": PALETTE["navy"],
            "xtick.color": PALETTE["dark_text"],
            "ytick.color": PALETTE["dark_text"],
            "text.color": PALETTE["dark_text"],
            "figure.facecolor": PALETTE["light_bg"],
            "axes.facecolor": "#FFFFFF",
            "grid.color": "#E5EAF0",
            "grid.linewidth": 0.7,
            "font.size": 10,
        }
    )


def plot_monthly_revenue_and_velocity(df: pd.DataFrame, out_dir: Path) -> Path:
    """Plot complete-month Gross vs Net Revenue and daily-normalized unit velocity."""
    complete = df[df["Is_Complete_Month"] == 1].copy()
    complete["Year_Month"] = complete["Date"].str.slice(0, 7)
    monthly = (
        complete.groupby("Year_Month", as_index=False)
        .agg(
            Days=("Date", "nunique"),
            Units_Sold=("Units_Sold", "sum"),
            Gross_Revenue=("Gross_Revenue", "sum"),
            Net_Revenue=("Net_Revenue", "sum"),
        )
        .assign(Daily_Units=lambda x: x["Units_Sold"] / x["Days"])
        .sort_values("Year_Month")
    )

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12.2, 7.6), sharex=True, gridspec_kw={"height_ratios": [1.3, 1]}
    )
    x = np.arange(len(monthly))

    ax1.plot(
        x,
        monthly["Gross_Revenue"] / 1e6,
        marker="o",
        markersize=4.5,
        lw=2,
        color=PALETTE["neutral_grey"],
        ls="--",
        label="Gross Revenue ($M)",
    )
    ax1.plot(
        x,
        monthly["Net_Revenue"] / 1e6,
        marker="o",
        markersize=5,
        lw=2.6,
        color=PALETTE["navy"],
        label="Net Revenue ($M)",
    )
    ax1.fill_between(
        x,
        monthly["Net_Revenue"] / 1e6,
        monthly["Gross_Revenue"] / 1e6,
        color=PALETTE["amber"],
        alpha=0.22,
        label="Discount Amount",
    )
    ax1.set_title(
        "Inventra — Monthly Revenue Performance (24 Complete Months: Jan 2022 – Dec 2023)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax1.set_ylabel("Revenue ($ Millions)")
    ax1.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#D6DEE7")
    ax1.set_ylim(16, 25.4)

    ax2.bar(x, monthly["Daily_Units"], color=PALETTE["teal"], alpha=0.9, width=0.65)
    mean_daily = monthly["Daily_Units"].mean()
    ax2.axhline(
        mean_daily,
        color=PALETTE["amber"],
        ls="--",
        lw=2.0,
        label=f"24-Month Daily Avg: {mean_daily:,.0f} units/day",
    )
    ax2.set_title(
        "Daily-Normalized Unit Velocity (Removes 28-Day February Calendar Effect)",
        fontsize=11,
        fontweight="bold",
    )
    ax2.set_ylabel("Avg Units Sold / Day")
    ax2.set_xticks(x)
    ax2.set_xticklabels(monthly["Year_Month"], rotation=45, ha="right", fontsize=8.5)
    ax2.set_ylim(12000, 15000)
    ax2.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#D6DEE7")

    fig.tight_layout()
    out_path = out_dir / "fig01_monthly_revenue_velocity.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_discount_margin_leakage(df: pd.DataFrame, out_dir: Path) -> Path:
    """Visualize flat volume response vs sharp net revenue erosion across discount tiers."""
    disc = (
        df.groupby("Discount_Pct", as_index=False)
        .agg(
            Avg_Units=("Units_Sold", "mean"),
            Avg_Net_Rev=("Net_Revenue", "mean"),
            Total_Discount=("Discount_Amount", "sum"),
        )
        .sort_values("Discount_Pct")
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.2))
    labels = [f"{int(d)}%" for d in disc["Discount_Pct"]]

    bars1 = ax1.bar(labels, disc["Avg_Units"], color=PALETTE["teal"], width=0.55)
    ax1.set_ylim(0, 178)
    ax1.set_title(
        "Avg Units Sold per Record by Discount Tier\n(ANOVA F = 0.24, p = 0.918 — No Significant Volume Association)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax1.set_xlabel("Discount Percentage")
    ax1.set_ylabel("Average Units Sold")
    for b in bars1:
        ax1.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 3,
            f"{b.get_height():.1f}",
            ha="center",
            fontsize=9,
            fontweight="bold",
            color=PALETTE["navy"],
        )

    tier_colors = [PALETTE["navy"], "#23496B", PALETTE["teal"], "#67B3A9", PALETTE["amber"]]
    bars2 = ax2.bar(labels, disc["Avg_Net_Rev"], color=tier_colors, width=0.55)
    ax2.set_ylim(0, 8900)
    ax2.set_title(
        "Avg Net Revenue per Record by Discount Tier\n(Total Discount Amount = $55.26M / 10.04% of Gross)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax2.set_xlabel("Discount Percentage")
    ax2.set_ylabel("Average Net Revenue ($)")
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    for b, cost in zip(bars2, disc["Total_Discount"]):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 180,
            f"${b.get_height():,.0f}\n(-${cost/1e6:.1f}M)",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=PALETTE["dark_text"],
        )

    fig.suptitle(
        "Inventra — Discount Tier Comparison (Observational Data)",
        fontsize=12.5,
        fontweight="bold",
        color=PALETTE["navy"],
        y=1.02,
    )
    fig.tight_layout()
    out_path = out_dir / "fig02_discount_margin_leakage.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_inventory_health_and_ordering(df: pd.DataFrame, out_dir: Path) -> Path:
    """Show stock health distribution (with Invalid/Zero Forecast isolated) and flat Units_Ordered."""
    order = [
        "Inventory Depletion (100% Sold)",
        "Understocked (< Forecast)",
        "Invalid/Zero Forecast",
        "Balanced",
        "Overstocked (>2x Forecast)",
    ]
    summary = (
        df.groupby("Stock_Health_Status", as_index=False)
        .agg(
            Records=("Inventory_Fact_Key", "count"),
            Avg_Inventory=("Inventory_Level", "mean"),
            Avg_Ordered=("Units_Ordered", "mean"),
        )
    )
    summary["Stock_Health_Status"] = pd.Categorical(
        summary["Stock_Health_Status"], categories=order, ordered=True
    )
    summary = summary.sort_values("Stock_Health_Status")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.5))
    colors = [
        PALETTE["amber"],
        "#F0C070",
        PALETTE["neutral_grey"],
        PALETTE["teal"],
        PALETTE["navy"],
    ]
    pct = summary["Records"] / summary["Records"].sum() * 100.0

    bars1 = ax1.barh(summary["Stock_Health_Status"].astype(str), summary["Records"], color=colors)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 45500)
    ax1.set_title(
        "Inventory Health Classification (n = 73,100 Records)\n(Invalid/Zero Forecasts Isolated from Overstocked)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax1.set_xlabel("Store-Product-Day Records")
    for b, p in zip(bars1, pct):
        ax1.text(
            b.get_width() + 500,
            b.get_y() + b.get_height() / 2,
            f"{int(b.get_width()):,} ({p:.2f}%)",
            va="center",
            fontsize=8.8,
            fontweight="bold",
            color=PALETTE["dark_text"],
        )

    x = np.arange(len(summary))
    w = 0.36
    b_inv = ax2.bar(
        x - w / 2,
        summary["Avg_Inventory"],
        width=w,
        color=PALETTE["navy"],
        label="Avg Opening Inventory",
    )
    b_ord = ax2.bar(
        x + w / 2,
        summary["Avg_Ordered"],
        width=w,
        color=PALETTE["amber"],
        label="Avg Units Ordered",
    )
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Depletion", "Understocked", "Invalid FC", "Balanced", "Overstocked"], fontsize=8.8)
    ax2.set_ylim(0, 410)
    ax2.set_ylabel("Units per Record")
    ax2.set_title(
        "Replenishment Disconnect: Ordering Ignores Stock Level\n(Corr[Units_Ordered, Inventory_Level] = 0.0011)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax2.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#D6DEE7")
    for b in b_inv:
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 6,
            f"{b.get_height():.0f}",
            ha="center",
            fontsize=8.3,
            color=PALETTE["navy"],
        )
    for b in b_ord:
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 6,
            f"{b.get_height():.0f}",
            ha="center",
            fontsize=8.3,
            fontweight="bold",
            color="#B87616",
        )

    fig.suptitle(
        "Inventra — Inventory Health & Replenishment Audit",
        fontsize=12.5,
        fontweight="bold",
        color=PALETTE["navy"],
        y=1.02,
    )
    fig.tight_layout()
    out_path = out_dir / "fig03_inventory_health_and_ordering_disconnect.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_store_category_heatmap(df: pd.DataFrame, out_dir: Path) -> Path:
    """Plot Store x Category Net Revenue and Sell-Through matrix."""
    rev_piv = (
        df.pivot_table(index="Store_ID", columns="Category", values="Net_Revenue", aggfunc="sum") / 1e6
    )
    st_piv = (
        df.pivot_table(index="Store_ID", columns="Category", values="Units_Sold", aggfunc="sum")
        / df.pivot_table(index="Store_ID", columns="Category", values="Inventory_Level", aggfunc="sum")
        * 100.0
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.1))
    sns.heatmap(
        rev_piv,
        annot=True,
        fmt=".2f",
        cmap=INVENTRA_CMAP,
        ax=ax1,
        linewidths=0.6,
        linecolor="#FFFFFF",
        cbar_kws={"label": "Net Revenue ($M)"},
    )
    ax1.set_title("Net Revenue ($M) by Store & Category", fontsize=11.5, fontweight="bold")
    ax1.set_ylabel("Store ID")

    sns.heatmap(
        st_piv,
        annot=True,
        fmt=".1f",
        cmap=INVENTRA_CMAP,
        ax=ax2,
        linewidths=0.6,
        linecolor="#FFFFFF",
        cbar_kws={"label": "Sell-Through (%)"},
    )
    ax2.set_title("Sell-Through Rate (%) by Store & Category", fontsize=11.5, fontweight="bold")
    ax2.set_ylabel("")

    fig.suptitle(
        "Inventra — Store & Category Performance Matrix",
        fontsize=12.5,
        fontweight="bold",
        color=PALETTE["navy"],
        y=1.02,
    )
    fig.tight_layout()
    out_path = out_dir / "fig04_store_category_performance.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def plot_forecast_audit_and_models(df: pd.DataFrame, summary_json: dict, out_dir: Path) -> Path:
    """Plot forecast error bias distribution and chronological model comparison."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.4))

    ax1.hist(df["Forecast_Error"], bins=30, color=PALETTE["navy"], alpha=0.88, edgecolor="#FFFFFF")
    mean_bias = df["Forecast_Error"].mean()
    ax1.axvline(0, color=PALETTE["dark_text"], lw=1.5, ls="-", label="Zero Error")
    ax1.axvline(
        mean_bias,
        color=PALETTE["amber"],
        lw=2.4,
        ls="--",
        label=f"Mean Bias = +{mean_bias:.2f} units",
    )
    ax1.set_title(
        "Supplied Demand_Forecast Error Distribution\n(Uniform[-10, +20]; 66.7% Over-Forecasted; 673 Negative)",
        fontsize=10.5,
        fontweight="bold",
    )
    ax1.set_xlabel("Forecast Error (Demand_Forecast - Units_Sold)")
    ax1.set_ylabel("Record Frequency")
    ax1.set_ylim(0, 3150)
    ax1.legend(loc="upper left", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor="#D6DEE7")

    models = summary_json["forecasting_feasibility"]["models"]
    labels = [
        "Supplied Forecast\n(Holdout n=9,200)",
        "Ridge\n(With Opening Stock)",
        "HistGBR\n(With Opening Stock)",
        "Ridge\n(Lags + Market Only)",
        "HistGBR\n(Lags + Market Only)",
        "Historical SKU-Store\nMean Baseline",
        "7-Day Rolling\nLag Mean",
    ]
    keys = [
        "7_Supplied_Demand_Forecast_Column",
        "5_Ridge_With_Opening_Inventory",
        "6_HistGBR_With_Opening_Inventory",
        "3_Ridge_No_Inventory",
        "4_HistGBR_No_Inventory",
        "1_Historical_SKU_Store_Mean",
        "2_Lagged_7Day_Rolling_Mean",
    ]
    maes = [models[k]["MAE"] for k in keys]
    r2s = [models[k]["R2"] for k in keys]

    y_pos = np.arange(len(labels))
    bar_colors = [
        PALETTE["teal"],
        PALETTE["amber"],
        PALETTE["amber"],
        PALETTE["navy"],
        PALETTE["navy"],
        PALETTE["neutral_grey"],
        "#B0BCC9",
    ]
    bars = ax2.barh(y_pos, maes, color=bar_colors)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 126)
    ax2.set_xlabel("Out-of-Time Holdout MAE (Units, Oct–Dec 2023)")
    ax2.set_title(
        "Symmetric Forecasting Audit (With vs Without Opening Stock)\n(Lags Alone R² ≈ 0.00; Stock-Capped Sales ≠ Ex-Ante Demand)",
        fontsize=10.5,
        fontweight="bold",
    )
    for b, r2 in zip(bars, r2s):
        ax2.text(
            b.get_width() + 1.5,
            b.get_y() + b.get_height() / 2,
            f"MAE {b.get_width():.1f} | R²={r2:.3f}",
            va="center",
            fontsize=8.2,
            fontweight="bold",
            color=PALETTE["dark_text"],
        )

    fig.suptitle(
        "Inventra — Demand Forecast Bias & Model Feasibility Audit",
        fontsize=12.5,
        fontweight="bold",
        color=PALETTE["navy"],
        y=1.02,
    )
    fig.tight_layout()
    out_path = out_dir / "fig05_forecast_bias_and_model_audit.png"
    fig.savefig(out_path, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def generate_all_charts() -> list[Path]:
    """Generate all diagnostic figures and save them under reports/figures."""
    _configure_style()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    df = load_fact_table()
    summary_path = REPORTS_DIR / "analytics_summary.json"
    if not summary_path.exists():
        raise FileNotFoundError(
            f"Summary file not found at: {summary_path}. Run `python -m python.analytics` first."
        )
    with open(summary_path, encoding="utf-8") as f:
        summary_json = json.load(f)

    paths = [
        plot_monthly_revenue_and_velocity(df, FIGURES_DIR),
        plot_discount_margin_leakage(df, FIGURES_DIR),
        plot_inventory_health_and_ordering(df, FIGURES_DIR),
        plot_store_category_heatmap(df, FIGURES_DIR),
        plot_forecast_audit_and_models(df, summary_json, FIGURES_DIR),
    ]
    return paths


if __name__ == "__main__":
    created = generate_all_charts()
    for p in created:
        print(f"Generated: {p}")
