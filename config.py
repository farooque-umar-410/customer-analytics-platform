"""
Configuration module for the Customer Analytics & Growth Platform.
"""

from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REPORTS_DIR = BASE_DIR / "reports"

# Ensure directories exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, REPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# File Paths
RAW_CUSTOMERS_FILE = RAW_DATA_DIR / "customers_raw.csv"
RAW_TRANSACTIONS_FILE = RAW_DATA_DIR / "transactions_raw.csv"
CLEANED_TRANSACTIONS_FILE = PROCESSED_DATA_DIR / "transactions_cleaned.csv"
CUSTOMER_METRICS_FILE = PROCESSED_DATA_DIR / "customer_features.csv"
DASHBOARD_HTML_FILE = REPORTS_DIR / "executive_dashboard.html"
EXECUTIVE_REPORT_FILE = REPORTS_DIR / "executive_summary.md"

# Analytics Parameters
SIMULATION_CUSTOMERS = 2500
SIMULATION_MONTHS = 18
REFERENCE_DATE = "2026-08-01"
CHURN_THRESHOLD_DAYS = 90
RFM_QUANTILES = 4
