
import sqlite3
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"
SQL_PATH = BASE_DIR / "sql" / "queries.sql"

# Connect to existing database (read-only)
connection = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)

print("SQLite Version:", sqlite3.sqlite_version)
print("\nTesting analytical SQL queries...\n")

# Read SQL file
sql_content = SQL_PATH.read_text(encoding="utf-8")

# Split into individual queries
queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

passed = 0
failed = 0

for index, query in enumerate(queries, start=1):
    try:
        result = pd.read_sql_query(query, connection)

        print("=" * 60)
        print(f"QUERY {index}: PASSED")
        print("=" * 60)
        print(result.head(10).to_string(index=False))
        print(f"\nRows returned: {len(result)}\n")

        passed += 1

    except Exception as error:
        print(f"\nQUERY {index}: FAILED")
        print("Error:", error)
        failed += 1

print("\n" + "=" * 60)
print("FINAL TEST SUMMARY")
print("=" * 60)
print("Total queries:", len(queries))
print("Passed:", passed)
print("Failed:", failed)

connection.close()

