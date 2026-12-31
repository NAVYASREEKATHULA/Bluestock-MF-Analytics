import sqlite3
from pathlib import Path

for filename in ["bluestock_mf.db", "mutual_fund.db"]:
    path = Path("db") / filename

    print("\nDATABASE:", filename)

    if not path.exists():
        print("Not found")
        continue

    conn = sqlite3.connect(path)

    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()

    for (name,) in tables:
        count = conn.execute(
            f'SELECT COUNT(*) FROM "{name}"'
        ).fetchone()[0]
        print(name, ":", count, "records")

    conn.close()
