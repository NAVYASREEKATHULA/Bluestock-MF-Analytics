"""Export CREATE TABLE statements from the Bluestock SQLite database."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "db" / "bluestock_mf.db"
OUTPUT_PATH = PROJECT_ROOT / "sql" / "schema.sql"
LOGGER = logging.getLogger(__name__)


def export_schema() -> int:
    """Write non-system table definitions from SQLite into sql/schema.sql."""
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as connection:
        rows = connection.execute(
            "SELECT sql FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "AND sql IS NOT NULL ORDER BY name"
        ).fetchall()

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        file.write("-- Bluestock Mutual Fund Analytics Database Schema\n\n")
        for (definition,) in rows:
            file.write(definition.rstrip(";") + ";\n\n")

    LOGGER.info("Exported %s table definitions to %s", len(rows), OUTPUT_PATH)
    return len(rows)


def main() -> None:
    """Command-line entry point."""
    export_schema()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    main()
