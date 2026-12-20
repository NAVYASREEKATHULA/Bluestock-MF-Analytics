
import sqlite3
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Existing database
DB_PATH = PROJECT_ROOT / "db" / "bluestock_mf.db"

# Output SQL file
OUTPUT_PATH = PROJECT_ROOT / "sql" / "schema.sql"

# Connect to existing database
conn = sqlite3.connect(DB_PATH)

# Extract existing table definitions
tables = conn.execute("""
    SELECT sql
    FROM sqlite_master
    WHERE type = 'table'
      AND name NOT LIKE 'sqlite_%'
    ORDER BY name
""").fetchall()

# Write definitions into schema.sql
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    file.write("-- Bluestock Mutual Fund Analytics Database Schema\n\n")

    for table in tables:
        file.write(table[0] + ";\n\n")

conn.close()

print("Schema export completed!")
print("Tables exported:", len(tables))
print("Saved to:", OUTPUT_PATH)
