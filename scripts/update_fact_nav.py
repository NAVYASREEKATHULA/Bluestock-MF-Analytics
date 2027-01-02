"""One-time utility to add the 24-Dec-2026 live NAV records to fact_nav.

This script is intentionally not called by run_pipeline.py. It is tied to a
specific historical refresh date and should only be run when that update is
explicitly required.
"""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "db" / "bluestock_mf.db"
DATE_KEY = 20261224
NAV_DATE = "24-12-2026"
LOGGER = logging.getLogger(__name__)


def update_fact_nav() -> int:
    """Insert missing NAV fact rows for the configured historical date."""
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    connection = sqlite3.connect(DB_PATH)
    inserted = 0
    try:
        cursor = connection.cursor()
        records = cursor.execute(
            "SELECT amfi_code, date, nav FROM nav_history WHERE date = ?",
            (NAV_DATE,),
        ).fetchall()
        if len(records) != 6:
            raise ValueError(f"Expected 6 live records for {NAV_DATE}, found {len(records)}.")

        cursor.execute(
            """
            INSERT OR IGNORE INTO dim_date
            (date_key, full_date, year, month, day, quarter, month_name)
            VALUES (?, '2026-12-24', 2026, 12, 24, 4, 'December')
            """,
            (DATE_KEY,),
        )

        for amfi_code, _date, nav_value in records:
            fund = cursor.execute(
                "SELECT fund_key FROM dim_fund WHERE amfi_code = ?",
                (amfi_code,),
            ).fetchone()
            if fund is None:
                raise ValueError(f"Unknown AMFI code: {amfi_code}")

            exists = cursor.execute(
                "SELECT 1 FROM fact_nav WHERE fund_key = ? AND date_key = ?",
                (fund[0], DATE_KEY),
            ).fetchone()
            if exists:
                continue

            cursor.execute(
                """
                INSERT INTO fact_nav (fund_key, date_key, nav, daily_return_pct)
                VALUES (?, ?, ?, NULL)
                """,
                (fund[0], DATE_KEY, nav_value),
            )
            inserted += 1

        connection.commit()
        total = cursor.execute("SELECT COUNT(*) FROM fact_nav").fetchone()[0]
        LOGGER.info(
            "Fact NAV update complete: %s source records, %s inserted, %s total fact rows",
            len(records),
            inserted,
            total,
        )
        return inserted
    except Exception:
        connection.rollback()
        LOGGER.exception("Fact NAV update failed; transaction rolled back")
        raise
    finally:
        connection.close()


def main() -> None:
    """Command-line entry point for the one-time fact table update."""
    update_fact_nav()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    main()
