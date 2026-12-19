
import pandas as pd
from pathlib import Path

# Project data directory
DATA_DIR = Path(__file__).resolve().parent / "data" / "raw"

# All 10 CSV datasets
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

print("=" * 60)
print("BLUESTOCK MUTUAL FUND DATA INGESTION")
print("=" * 60)

for name, filename in files.items():

    file_path = DATA_DIR / filename

    if not file_path.exists():
        print(f"\nERROR: File not found: {file_path}")
        continue

    df = pd.read_csv(file_path)
    data[name] = df

    print(f"\nDATASET: {name.upper()}")
    print("-" * 60)

    print("Shape:", df.shape)

    print("\nData Types:")
    print(df.dtypes)

    print("\nFirst 5 Records:")
    print(df.head())

print("\n" + "=" * 60)
print(f"Successfully loaded {len(data)} out of {len(files)} datasets.")
print("=" * 60)
