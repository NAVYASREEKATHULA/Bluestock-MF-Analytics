"""Fetch the latest available NAV record for configured mutual fund schemes."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "live_nav_data.csv"
SCHEMES = {
    "HDFC_Top_100": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_Large_Cap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841",
}
LOGGER = logging.getLogger(__name__)


def fetch_latest_nav(timeout: int = 30) -> pd.DataFrame:
    """Fetch one latest NAV record per configured scheme from MFAPI."""
    records: list[dict[str, str | float]] = []
    failures: list[str] = []

    for scheme_name, scheme_code in SCHEMES.items():
        url = f"https://api.mfapi.in/mf/{scheme_code}"
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            payload = response.json()
            nav_records = payload.get("data", [])
            if not nav_records:
                raise ValueError("API returned no NAV records.")

            latest = nav_records[0]
            records.append(
                {
                    "scheme_name": scheme_name,
                    "amfi_code": scheme_code,
                    "date": latest["date"],
                    "nav": float(latest["nav"]),
                }
            )
            LOGGER.info("Fetched latest NAV for %s", scheme_name)
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            failures.append(f"{scheme_name}: {exc}")
            LOGGER.exception("NAV fetch failed for %s", scheme_name)

    if failures:
        raise RuntimeError("NAV fetch incomplete: " + "; ".join(failures))
    if len(records) != len(SCHEMES):
        raise RuntimeError("NAV fetch did not return all configured schemes.")

    return pd.DataFrame(records)


def main() -> Path:
    """Fetch NAV data and save it to data/raw/live_nav_data.csv."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    frame = fetch_latest_nav()
    frame.to_csv(OUTPUT_FILE, index=False)
    LOGGER.info("Saved %s live NAV records to %s", len(frame), OUTPUT_FILE)
    return OUTPUT_FILE


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    main()
