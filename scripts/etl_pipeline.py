"""Extract, clean, and load Bluestock mutual fund datasets into SQLite."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DB_DIR = PROJECT_ROOT / "db"
DB_PATH = DB_DIR / "bluestock_mf.db"

DATASETS = {
    "fund_master": "01_fund_master.csv",
    "nav_history": "02_nav_history.csv",
    "aum_by_fund_house": "03_aum_by_fund_house.csv",
    "monthly_sip_inflows": "04_monthly_sip_inflows.csv",
    "category_inflows": "05_category_inflows.csv",
    "industry_folio_count": "06_industry_folio_count.csv",
    "scheme_performance": "07_scheme_performance.csv",
    "investor_transactions": "08_investor_transactions.csv",
    "portfolio_holdings": "09_portfolio_holdings.csv",
    "benchmark_indices": "10_benchmark_indices.csv",
}

LOGGER = logging.getLogger(__name__)


def load_and_clean_datasets() -> tuple[dict[str, pd.DataFrame], list[str]]:
    """Read source CSV files, remove exact duplicate rows, and save processed CSVs."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    loaded: dict[str, pd.DataFrame] = {}
    errors: list[str] = []

    for table_name, filename in DATASETS.items():
        source_path = RAW_DIR / filename
        try:
            if not source_path.is_file():
                raise FileNotFoundError(f"Dataset not found: {source_path}")

            frame = pd.read_csv(source_path)
            original_rows = len(frame)
            duplicate_count = int(frame.duplicated().sum())
            frame = frame.drop_duplicates().copy()
            frame.to_csv(PROCESSED_DIR / f"{table_name}.csv", index=False)
            loaded[table_name] = frame

            LOGGER.info(
                "%s: %s rows loaded; %s duplicates removed; %s missing values",
                table_name,
                len(frame),
                duplicate_count,
                int(frame.isna().sum().sum()),
            )
            LOGGER.debug("%s original row count: %s", table_name, original_rows)
        except (OSError, pd.errors.ParserError, ValueError) as exc:
            errors.append(f"{table_name}: {exc}")
            LOGGER.exception("Could not process dataset %s", table_name)

    return loaded, errors


def load_sqlite_tables(data: dict[str, pd.DataFrame]) -> None:
    """Replace SQLite tables with the supplied processed DataFrames."""
    if not data:
        raise ValueError("No datasets were loaded; database was not updated.")

    DB_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        for table_name, frame in data.items():
            frame.to_sql(table_name, connection, if_exists="replace", index=False)
            LOGGER.info("Loaded SQLite table %s (%s rows)", table_name, len(frame))


def validate_database() -> dict[str, int]:
    """Return table row counts from the generated SQLite database."""
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"Database was not created: {DB_PATH}")

    with sqlite3.connect(DB_PATH) as connection:
        table_names = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        counts = {
            name: connection.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
            for (name,) in table_names
        }

    for name, count in counts.items():
        LOGGER.info("Validated table %s: %s rows", name, count)
    return counts


def run_etl() -> dict[str, int]:
    """Run extraction, cleaning, SQLite loading, and database validation."""
    LOGGER.info("Starting Bluestock ETL pipeline")
    data, errors = load_and_clean_datasets()

    if errors:
        raise RuntimeError("ETL stopped because one or more datasets failed: " + "; ".join(errors))

    load_sqlite_tables(data)
    counts = validate_database()
    LOGGER.info("ETL completed successfully: %s datasets loaded", len(counts))
    return counts


def main() -> None:
    """Command-line entry point for the ETL pipeline."""
    run_etl()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    main()
