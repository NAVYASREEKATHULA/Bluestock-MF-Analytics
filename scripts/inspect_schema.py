
import sqlite3

conn = sqlite3.connect("db/mutual_fund.db")

# Get all table names
tables = conn.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
      AND name NOT LIKE 'sqlite_%'
""").fetchall()

for table in tables:
    table_name = table[0]

    print("\n" + "=" * 50)
    print("TABLE:", table_name)
    print("=" * 50)

    columns = conn.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    for column in columns:
        print(
            "Column:", column[1],
            "| Type:", column[2],
            "| Primary Key:", column[5]
        )

conn.close()
