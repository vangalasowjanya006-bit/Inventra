"""Project paths, analytical thresholds, and brand palette for Inventra."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = ROOT_DIR / "data" / "raw" / "retail_store_inventory.csv"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
FIGURES_DIR = ROOT_DIR / "reports" / "figures"
REPORTS_DIR = ROOT_DIR / "reports"
DOCS_DIR = ROOT_DIR / "docs"
CONFIG_EXAMPLE_PATH = ROOT_DIR / "config" / "config.example.yaml"

# Operational thresholds
OVERSTOCK_MULTIPLIER = 2.0
COMPLETE_PERIOD_END = "2023-12-31"
RANDOM_SEED = 42

# Inventra brand visual palette
BRAND_PALETTE = {
    "navy": "#14283F",
    "teal": "#159A91",
    "mint": "#DDF3ED",
    "amber": "#E6A23C",
    "light_bg": "#F5F7FA",
    "dark_text": "#263445",
    "neutral_grey": "#8391A2",
}
