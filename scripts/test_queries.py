"""Execute the analytical SQL statements against the Bluestock SQLite database."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "db" / "bluestock_mf.db"
SQL_PATH = PROJECT_ROOT / "sql" / "queries.sql"
LOGGER = logging.getLogger(__name__)


def test_queries() -> tuple[int, int]:
    """Run semicolon-separated SQL statements and return passed/failed counts."""
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")
    if not SQL_PATH.is_file():
        raise FileNotFoundError(f"SQL query file not found: {SQL_PATH}")

    sql_content = SQL_PATH.read_text(encoding="utf-8")
    queries = [query.strip() for query in sql_content.split(";") if query.strip()]
    passed = failed = 0

    # Open database in read-only mode to avoid accidental modifications.
    database_uri = DB_PATH.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(database_uri, uri=True) as connection:
        LOGGER.info("SQLite version: %s", sqlite3.sqlite_version)
        for index, query in enumerate(queries, start=1):
            try:
                result = pd.read_sql_query(query, connection)
                LOGGER.info("Query %s passed; %s rows returned", index, len(result))
                LOGGER.debug("Query %s preview:\n%s", index, result.head(10).to_string(index=False))
                passed += 1
            except (sqlite3.Error, pd.errors.DatabaseError, ValueError):
                LOGGER.exception("Query %s failed", index)
                failed += 1

    LOGGER.info("SQL test summary: %s total, %s passed, %s failed", len(queries), passed, failed)
    return passed, failed


def main() -> None:
    """Run SQL tests and exit with a non-zero status if any query fails."""
    passed, failed = test_queries()
    if failed:
        raise RuntimeError(f"{failed} SQL query/queries failed; {passed} passed.")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    main()
