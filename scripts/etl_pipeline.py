import pandas as pd
import sqlite3
from pathlib import Path

# ============================================================
# 1. PROJECT PATH CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DB_DIR = PROJECT_ROOT / "db"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "bluestock_mf.db"

# ============================================================
# 2. DATASET FILE CONFIGURATION
# ============================================================

files = {
    "fund_master": "01_fund_master.csv",
    "nav_history": "02_nav_history.csv",
    "aum_by_fund_house": "03_aum_by_fund_house.csv",
    "monthly_sip_inflows": "04_monthly_sip_inflows.csv",
    "category_inflows": "05_category_inflows.csv",
    "industry_folio_count": "06_industry_folio_count.csv",
    "scheme_performance": "07_scheme_performance.csv",
    "investor_transactions": "08_investor_transactions.csv",
    "portfolio_holdings": "09_portfolio_holdings.csv",
    "benchmark_indices": "10_benchmark_indices.csv"
}

data = {}
errors = []

# ============================================================
# 3. EXTRACT AND TRANSFORM DATA
# ============================================================

print("=" * 65)
print("BLUESTOCK MUTUAL FUND ETL PIPELINE")
print("=" * 65)

for name, filename in files.items():

    file_path = DATA_DIR / filename

    try:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset file not found: {file_path}"
            )

        # Extract CSV
        df = pd.read_csv(file_path)

        original_rows = len(df)

        # Remove completely duplicated rows
        duplicate_count = df.duplicated().sum()
        df = df.drop_duplicates()

        # Store cleaned dataset
        data[name] = df

        # Save processed CSV
        output_path = PROCESSED_DIR / f"{name}.csv"
        df.to_csv(output_path, index=False)

        # Display dataset information
        print(f"\nDATASET: {name.upper()}")
        print("-" * 65)
        print(f"Original rows       : {original_rows}")
        print(f"Cleaned rows        : {len(df)}")
        print(f"Columns             : {len(df.columns)}")
        print(f"Duplicates removed  : {duplicate_count}")
        print(f"Missing values      : {df.isnull().sum().sum()}")
        print(f"Processed file      : {output_path}")

    except Exception as e:
        error_message = f"{name}: {str(e)}"
        errors.append(error_message)
        print(f"\nERROR: {error_message}")

# ============================================================
# 4. LOAD DATA INTO SQLITE DATABASE
# ============================================================

if data:

    try:
        with sqlite3.connect(DB_PATH) as conn:

            for name, df in data.items():

                df.to_sql(
                    name,
                    conn,
                    if_exists="replace",
                    index=False
                )

                print(f"Successfully loaded table: {name}")

    except Exception as e:
        error_message = f"Database loading error: {str(e)}"
        errors.append(error_message)
        print(f"\nERROR: {error_message}")

# ============================================================
# 5. DATABASE VALIDATION
# ============================================================

if DB_PATH.exists():

    try:
        with sqlite3.connect(DB_PATH) as conn:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                ORDER BY name
            """)

            tables = cursor.fetchall()

            print("\nDATABASE TABLE VALIDATION")
            print("-" * 65)

            for table in tables:
                table_name = table[0]

                cursor.execute(
                    f'SELECT COUNT(*) FROM "{table_name}"'
                )

                row_count = cursor.fetchone()[0]

                print(
                    f"{table_name:<30} {row_count:>10} rows"
                )

    except Exception as e:
        error_message = f"Database validation error: {str(e)}"
        errors.append(error_message)
        print(f"\nERROR: {error_message}")

# ============================================================
# 6. FINAL ETL SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("ETL PIPELINE SUMMARY")
print("=" * 65)

print(f"Total datasets       : {len(files)}")
print(f"Successfully loaded  : {len(data)}")
print(f"Failed datasets      : {len(errors)}")
print(f"Processed directory  : {PROCESSED_DIR}")
print(f"Database location    : {DB_PATH}")

if errors:

    print("\nERROR DETAILS:")

    for error in errors:
        print("-", error)

    raise RuntimeError(
        "ETL pipeline completed with errors. "
        "Please check the error details."
    )

print("\nETL PIPELINE COMPLETED SUCCESSFULLY!")
print("=" * 65)
