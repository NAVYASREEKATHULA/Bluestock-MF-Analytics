
import subprocess
import sys
import shutil
from pathlib import Path
import pandas as pd

# ==================================================
# 1. PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
RAW_DIR = PROJECT_ROOT / "data" / "raw"

HISTORICAL_NAV = RAW_DIR / "02_nav_history.csv"
LIVE_NAV = RAW_DIR / "live_nav_data.csv"
BACKUP_NAV = RAW_DIR / "02_nav_history_backup.csv"

# ==================================================
# 2. FETCH LATEST NAV
# ==================================================

print("=" * 60)
print("BLUESTOCK SCHEDULED ETL")
print("=" * 60)

print("\nStep 1: Fetching latest NAV data...")

subprocess.run(
    [sys.executable, str(SCRIPTS_DIR / "live_nav_fetch.py")],
    cwd=PROJECT_ROOT,
    check=True
)

# ==================================================
# 3. VALIDATE AND MERGE NAV DATA
# ==================================================

print("\nStep 2: Validating and merging NAV data...")

if not HISTORICAL_NAV.exists():
    raise FileNotFoundError(HISTORICAL_NAV)

if not LIVE_NAV.exists():
    raise FileNotFoundError(LIVE_NAV)

historical = pd.read_csv(HISTORICAL_NAV)
live = pd.read_csv(LIVE_NAV)

required_columns = {"amfi_code", "date", "nav"}

if not required_columns.issubset(historical.columns):
    raise ValueError("Historical NAV file has unexpected columns.")

if not required_columns.issubset(live.columns):
    raise ValueError("Live NAV file has unexpected columns.")

# Keep only the columns used in historical NAV data
live = live[["amfi_code", "date", "nav"]].copy()

historical["amfi_code"] = historical["amfi_code"].astype(str)
live["amfi_code"] = live["amfi_code"].astype(str)

live["nav"] = pd.to_numeric(live["nav"], errors="raise")
if (live["nav"] <= 0).any():
    raise ValueError("Invalid NAV value detected.")

# Confirm live schemes exist in fund master
fund_master = pd.read_csv(RAW_DIR / "01_fund_master.csv")
valid_codes = set(fund_master["amfi_code"].astype(str))

if not set(live["amfi_code"]).issubset(valid_codes):
    raise ValueError("Live NAV contains unknown AMFI codes.")

# Create a one-time backup before modifying historical data
if not BACKUP_NAV.exists():
    shutil.copy2(HISTORICAL_NAV, BACKUP_NAV)
    print("Historical NAV backup created.")


# Convert historical and live NAV dates safely
historical["date"] = pd.to_datetime(
    historical["date"],
    format="mixed",
    dayfirst=True,
    errors="raise"
)

live["date"] = pd.to_datetime(
    live["date"],
    format="mixed",
    dayfirst=True,
    errors="raise"
)

# Merge historical and live NAV records
combined = pd.concat([historical, live], ignore_index=True)

# Remove duplicate scheme-date combinations
combined = combined.drop_duplicates(
    subset=["amfi_code", "date"],
    keep="last"
)

# Sort NAV records
combined = combined.sort_values(
    ["amfi_code", "date"]
)
# Preserve the original date format
combined["date"] = combined["date"].dt.strftime("%d-%m-%Y")

combined.to_csv(HISTORICAL_NAV, index=False)

print("Historical NAV records:", len(historical))
print("Live NAV records:", len(live))
print("Updated NAV records:", len(combined))

# ==================================================
# 4. RUN EXISTING ETL PIPELINE
# ==================================================

print("\nStep 3: Running existing ETL pipeline...")

subprocess.run(
    [sys.executable, str(SCRIPTS_DIR / "etl_pipeline.py")],
    cwd=PROJECT_ROOT,
    check=True
)

# ==================================================
# 5. FINAL SUMMARY
# ==================================================

print("\n" + "=" * 60)
print("SCHEDULED ETL COMPLETED SUCCESSFULLY")
print("=" * 60)
