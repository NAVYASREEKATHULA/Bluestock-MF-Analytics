
import sqlite3
from pathlib import Path
import os

# ==========================================
# 1. DATABASE PATH
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent
DB_PATH = PROJECT_DIR / "db" / "mutual_fund.db"

print("=" * 55)
print("       BLUESTOCK MF ANALYTICS - DATABASE CHECK")
print("=" * 55)

# ==========================================
# 2. CHECK DATABASE FILE
# ==========================================

if not DB_PATH.exists():
    print("\nERROR: Database file not found!")
    print("Expected location:", DB_PATH)
    exit()

print("\nDatabase file exists: True")
print("Database location:", DB_PATH)

# Check database size
db_size = os.path.getsize(DB_PATH) / (1024 * 1024)
print(f"Database size: {db_size:.2f} MB")

# ==========================================
# 3. CONNECT TO DATABASE
# ==========================================

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\nDatabase connection: Successful")

    # ==========================================
    # 4. DISPLAY ALL TABLES
    # ==========================================

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    print("\n========== DATABASE TABLES ==========")

    for table in tables:
        print("-", table[0])

    print("\nTotal tables:", len(tables))

    # ==========================================
    # 5. COUNT RECORDS IN EACH TABLE
    # ==========================================

    print("\n========== RECORD COUNTS ==========")

    total_records = 0

    for table in tables:
        table_name = table[0]

        cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"')
        count = cursor.fetchone()[0]

        print(f"{table_name}: {count:,} records")

        total_records += count

    print("\nTotal records:", f"{total_records:,}")

    # ==========================================
    # 6. DATABASE INTEGRITY CHECK
    # ==========================================

    print("\n========== INTEGRITY CHECK ==========")

    cursor.execute("PRAGMA integrity_check")
    integrity = cursor.fetchone()[0]

    print("Database integrity:", integrity)

    # ==========================================
    # 7. CHECK FOREIGN KEY VIOLATIONS
    # ==========================================

    print("\n========== FOREIGN KEY CHECK ==========")

    cursor.execute("PRAGMA foreign_key_check")
    violations = cursor.fetchall()

    if len(violations) == 0:
        print("Foreign key violations: None")
    else:
        print("Foreign key violations found:")
        for violation in violations:
            print(violation)

    # ==========================================
    # 8. FINAL SUMMARY
    # ==========================================

    print("\n========== FINAL SUMMARY ==========")

    print("Database exists: Yes")
    print("Connection: Successful")
    print("Total tables:", len(tables))
    print("Total records:", f"{total_records:,}")
    print("Database integrity:", integrity)

    if integrity == "ok" and not violations:
        print("\nDatabase verification completed successfully!")
    else:
        print("\nDatabase verification completed with issues.")

    conn.close()

except sqlite3.Error as error:
    print("\nDatabase error:", error)

finally:
    if 'conn' in locals() and conn:
        conn.close()

print("\n" + "=" * 55)
print("             VERIFICATION FINISHED")
print("=" * 55)
