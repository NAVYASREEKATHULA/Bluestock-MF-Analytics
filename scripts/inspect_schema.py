"""Display SQLite table names and column metadata for the Bluestock database."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "db" / "bluestock_mf.db"
LOGGER = logging.getLogger(__name__)


def inspect_schema() -> dict[str, list[tuple]]:
    """Return column metadata for each user table in the SQLite database."""
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    schema: dict[str, list[tuple]] = {}
    with sqlite3.connect(DB_PATH) as connection:
        table_names = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        for (table_name,) in table_names:
            # Table names come from sqlite_master, not user input.
            escaped_name = table_name.replace('"', '""')
            columns = connection.execute(
                f'PRAGMA table_info("{escaped_name}")'
            ).fetchall()
            schema[table_name] = columns

    for table_name, columns in schema.items():
        LOGGER.info("Table %s", table_name)
        for column in columns:
            LOGGER.info(
                "Column=%s | Type=%s | Primary key=%s",
                column[1],
                column[2],
                column[5],
            )
    return schema


def main() -> None:
    """Command-line entry point."""
    inspect_schema()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    main()
