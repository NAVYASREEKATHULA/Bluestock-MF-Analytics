import sqlite3

conn = sqlite3.connect("db/bluestock_mf.db")
cursor = conn.cursor()

print("\n========== DATABASE TABLES ==========\n")

tables = cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""").fetchall()

for (table,) in tables:
    print(f"\nTABLE: {table}")

    columns = cursor.execute(
        f"PRAGMA table_info('{table}')"
    ).fetchall()

    for col in columns:
        print(
            f"Column: {col[1]}, "
            f"Type: {col[2]}, "
            f"Primary Key: {col[5]}"
        )

    foreign_keys = cursor.execute(
        f"PRAGMA foreign_key_list('{table}')"
    ).fetchall()

    for fk in foreign_keys:
        print(
            f"Foreign Key: {fk[3]} -> "
            f"{fk[2]}.{fk[4]}"
        )

conn.close()