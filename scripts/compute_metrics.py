
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

RISK_FREE_RATE = 0.065
TRADING_DAYS = 252


# ==================================================
# 2. LOAD DATA
# ==================================================

nav = pd.read_csv(DATA_DIR / "nav_history_sorted.csv")
fund_master = pd.read_csv(DATA_DIR / "fund_master.csv")
holdings = pd.read_csv(DATA_DIR / "portfolio_holdings.csv")

# Standardize AMFI codes for reliable merging
for df in [nav, fund_master, holdings]:
    df["amfi_code"] = df["amfi_code"].astype(str).str.strip()

nav["date"] = pd.to_datetime(nav["date"])
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

nav = nav.dropna(subset=["date", "nav"])
nav = nav.sort_values(["amfi_code", "date"])

print("Datasets loaded successfully.")
print(f"NAV records: {len(nav)}")
print(f"Funds: {nav['amfi_code'].nunique()}")


# ==================================================
# 3. CALCULATE DAILY RETURNS
# ==================================================

nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"].pct_change()
)

nav = nav.dropna(subset=["daily_return"])


# ==================================================
# 4. VALUE AT RISK AND CONDITIONAL VAR
# ==================================================

var_results = []

for code, group in nav.groupby("amfi_code"):

    returns = group["daily_return"] * 100

    var_95 = np.percentile(returns, 5)
    cvar_95 = returns[returns <= var_95].mean()

    var_results.append({
        "amfi_code": code,
        "VaR_95_pct": var_95,
        "CVaR_95_pct": cvar_95,
        "observations": len(returns)
    })

var_report = pd.DataFrame(var_results)

var_report = var_report.merge(
    fund_master[["amfi_code", "scheme_name", "category"]],
    on="amfi_code",
    how="left"
)

var_report.to_csv(
    OUTPUT_DIR / "var_cvar_report.csv",
    index=False
)

print("VaR and CVaR report saved.")


# ==================================================
# 5. HISTORICAL SHARPE RATIO
# ==================================================

daily_rf = (1 + RISK_FREE_RATE) ** (1 / TRADING_DAYS) - 1

sharpe_results = []

for code, group in nav.groupby("amfi_code"):

    returns = group["daily_return"]
    excess_returns = returns - daily_rf

    volatility = returns.std()

    if volatility == 0 or pd.isna(volatility):
        sharpe = np.nan
    else:
        sharpe = (
            excess_returns.mean() / volatility
        ) * np.sqrt(TRADING_DAYS)

    sharpe_results.append({
        "amfi_code": code,
        "Sharpe_Ratio": sharpe
    })

sharpe_report = pd.DataFrame(sharpe_results)

sharpe_report = sharpe_report.merge(
    fund_master[
        ["amfi_code", "scheme_name", "fund_house", "risk_category"]
    ],
    on="amfi_code",
    how="left"
)

sharpe_report.to_csv(
    OUTPUT_DIR / "fund_sharpe_report.csv",
    index=False
)

print("Historical Sharpe report saved.")


# ==================================================
# 6. ROLLING 90-DAY SHARPE RATIO
# ==================================================

selected_funds = [
    "Mirae Asset Large Cap",
    "ICICI Pru Midcap",
    "Kotak Flexicap",
    "HDFC Mid-Cap Opportunities",
    "ICICI Pru Bluechip"
]

plt.figure(figsize=(14, 7))

for fund_name in selected_funds:

    fund_codes = fund_master.loc[
        fund_master["scheme_name"].str.contains(
            fund_name, case=False, na=False
        ),
        "amfi_code"
    ]

    if fund_codes.empty:
        print(f"Fund not found: {fund_name}")
        continue

    code = fund_codes.iloc[0]

    fund_data = nav[
        nav["amfi_code"] == code
    ].copy()

    returns = fund_data["daily_return"]

    rolling_mean = returns.rolling(90).mean()
    rolling_std = returns.rolling(90).std()

    rolling_sharpe = (
        rolling_mean / rolling_std
    ) * np.sqrt(TRADING_DAYS)

    plt.plot(
        fund_data["date"],
        rolling_sharpe,
        label=fund_name
    )

plt.title("90-Day Rolling Sharpe Ratio")
plt.xlabel("Date")
plt.ylabel("Rolling Sharpe Ratio")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "rolling_sharpe_chart.png",
    dpi=300
)

plt.close()

print("Rolling Sharpe chart saved.")


# ==================================================
# 7. SECTOR CONCENTRATION - HHI
# ==================================================

holdings["weight_pct"] = pd.to_numeric(
    holdings["weight_pct"],
    errors="coerce"
)

holdings = holdings.dropna(
    subset=["amfi_code", "sector", "weight_pct"]
)

sector_weights = (
    holdings.groupby(["amfi_code", "sector"])["weight_pct"]
    .sum()
    .reset_index()
)

hhi = (
    sector_weights.assign(
        squared_weight=lambda x: x["weight_pct"] ** 2
    )
    .groupby("amfi_code")["squared_weight"]
    .sum()
    .reset_index(name="HHI")
)

hhi = hhi.merge(
    fund_master[["amfi_code", "scheme_name"]],
    on="amfi_code",
    how="left"
)

hhi = hhi.sort_values("HHI", ascending=False)

hhi.to_csv(
    OUTPUT_DIR / "sector_hhi_report.csv",
    index=False
)

plt.figure(figsize=(13, 7))

plt.barh(
    hhi["scheme_name"],
    hhi["HHI"]
)

plt.title("Sector Concentration - HHI")
plt.xlabel("Herfindahl-Hirschman Index")
plt.ylabel("Mutual Fund")
plt.gca().invert_yaxis()
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "sector_hhi_comparison.png",
    dpi=300
)

plt.close()

print("Sector HHI report and chart saved.")


# ==================================================
# 8. COMPLETION SUMMARY
# ==================================================

print("\n===================================")
print("COMPUTE METRICS COMPLETED")
print("===================================")

print("1. outputs/var_cvar_report.csv")
print("2. outputs/fund_sharpe_report.csv")
print("3. outputs/rolling_sharpe_chart.png")
print("4. outputs/sector_hhi_report.csv")
print("5. outputs/sector_hhi_comparison.png")
