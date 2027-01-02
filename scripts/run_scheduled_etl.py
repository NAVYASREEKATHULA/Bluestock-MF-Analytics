"""Fetch live NAV, merge it into history, and execute the ETL pipeline."""

from __future__ import annotations

import logging
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
RAW_DIR = PROJECT_ROOT / "data" / "raw"
HISTORICAL_NAV = RAW_DIR / "02_nav_history.csv"
LIVE_NAV = RAW_DIR / "live_nav_data.csv"
BACKUP_NAV = RAW_DIR / "02_nav_history_backup.csv"
LOGGER = logging.getLogger(__name__)


def _run_script(script_name: str) -> None:
    """Run a project script with the current Python interpreter."""
    script_path = SCRIPTS_DIR / script_name
    if not script_path.is_file():
        raise FileNotFoundError(f"Required script not found: {script_path}")
    subprocess.run([sys.executable, str(script_path)], cwd=PROJECT_ROOT, check=True)


def merge_live_nav() -> int:
    """Validate and merge live NAV records into historical NAV without duplicates."""
    for path in (HISTORICAL_NAV, LIVE_NAV, RAW_DIR / "01_fund_master.csv"):
        if not path.is_file():
            raise FileNotFoundError(f"Required input file not found: {path}")

    historical = pd.read_csv(HISTORICAL_NAV)
    live = pd.read_csv(LIVE_NAV)
    fund_master = pd.read_csv(RAW_DIR / "01_fund_master.csv")
    required_columns = {"amfi_code", "date", "nav"}

    for label, frame in (("historical", historical), ("live", live)):
        if not required_columns.issubset(frame.columns):
            raise ValueError(f"{label.title()} NAV file is missing required columns.")

    live = live[["amfi_code", "date", "nav"]].copy()
    historical["amfi_code"] = historical["amfi_code"].astype(str).str.strip()
    live["amfi_code"] = live["amfi_code"].astype(str).str.strip()
    live["nav"] = pd.to_numeric(live["nav"], errors="raise")

    if live["nav"].isna().any() or (live["nav"] <= 0).any():
        raise ValueError("Live NAV contains missing or non-positive NAV values.")

    valid_codes = set(fund_master["amfi_code"].astype(str).str.strip())
    unknown_codes = set(live["amfi_code"]) - valid_codes
    if unknown_codes:
        raise ValueError(f"Live NAV contains unknown AMFI codes: {sorted(unknown_codes)}")

    if not BACKUP_NAV.exists():
        shutil.copy2(HISTORICAL_NAV, BACKUP_NAV)
        LOGGER.info("Created historical NAV backup: %s", BACKUP_NAV)

    historical["date"] = pd.to_datetime(
        historical["date"], format="mixed", dayfirst=True, errors="raise"
    )
    live["date"] = pd.to_datetime(
        live["date"], format="mixed", dayfirst=True, errors="raise"
    )

    combined = pd.concat([historical, live], ignore_index=True)
    before_deduplication = len(combined)
    combined = combined.drop_duplicates(
        subset=["amfi_code", "date"], keep="last"
    ).sort_values(["amfi_code", "date"])
    combined["date"] = combined["date"].dt.strftime("%d-%m-%Y")
    combined.to_csv(HISTORICAL_NAV, index=False)

    removed = before_deduplication - len(combined)
    LOGGER.info(
        "NAV merge complete: %s historical + %s live; %s duplicates removed; %s total rows",
        len(historical),
        len(live),
        removed,
        len(combined),
    )
    return len(combined)


def main() -> None:
    """Run live NAV fetching, safe merge, and the regular ETL pipeline."""
    LOGGER.info("Starting scheduled Bluestock ETL")
    _run_script("live_nav_fetch.py")
    merge_live_nav()
    _run_script("etl_pipeline.py")
    LOGGER.info("Scheduled ETL completed successfully")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    main()
