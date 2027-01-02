"""Generate mutual fund risk, Sharpe ratio, and sector concentration reports."""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
RISK_FREE_RATE = 0.065
TRADING_DAYS = 252
LOGGER = logging.getLogger(__name__)


def _read_nav_file() -> pd.DataFrame:
    """Read the sorted NAV file, falling back to the processed NAV history file."""
    candidates = [
        PROCESSED_DIR / "nav_history_sorted.csv",
        PROCESSED_DIR / "nav_history.csv",
    ]
    for path in candidates:
        if path.is_file():
            LOGGER.info("Using NAV input: %s", path)
            frame = pd.read_csv(path)
            frame["date"] = pd.to_datetime(frame["date"], dayfirst=True, errors="coerce")
            frame["nav"] = pd.to_numeric(frame["nav"], errors="coerce")
            frame["amfi_code"] = frame["amfi_code"].astype(str).str.strip()
            return frame
    raise FileNotFoundError(
        "NAV input not found. Expected data/processed/nav_history_sorted.csv "
        "or data/processed/nav_history.csv."
    )


def calculate_metrics() -> dict[str, Path]:
    """Calculate VaR/CVaR, annualized Sharpe ratios, rolling Sharpe, and sector HHI."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    nav = _read_nav_file()
    fund_master_path = PROCESSED_DIR / "fund_master.csv"
    holdings_path = PROCESSED_DIR / "portfolio_holdings.csv"

    for required in (fund_master_path, holdings_path):
        if not required.is_file():
            raise FileNotFoundError(f"Required processed dataset not found: {required}")

    fund_master = pd.read_csv(fund_master_path)
    holdings = pd.read_csv(holdings_path)
    for frame in (fund_master, holdings):
        frame["amfi_code"] = frame["amfi_code"].astype(str).str.strip()

    nav = nav.dropna(subset=["date", "nav"])
    nav = nav[nav["nav"] > 0].sort_values(["amfi_code", "date"])
    nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
    returns_data = nav.dropna(subset=["daily_return"]).copy()
    if returns_data.empty:
        raise ValueError("No valid daily NAV returns are available for analytics.")

    LOGGER.info(
        "Loaded %s NAV observations across %s funds",
        len(nav),
        nav["amfi_code"].nunique(),
    )

    # Historical 5th percentile loss threshold and mean of observations in the tail.
    var_rows: list[dict[str, float | int | str]] = []
    for code, group in returns_data.groupby("amfi_code"):
        returns_pct = group["daily_return"] * 100
        var_95 = float(np.percentile(returns_pct, 5))
        cvar_95 = float(returns_pct[returns_pct <= var_95].mean())
        var_rows.append(
            {
                "amfi_code": code,
                "VaR_95_pct": var_95,
                "CVaR_95_pct": cvar_95,
                "observations": len(returns_pct),
            }
        )

    var_report = pd.DataFrame(var_rows).merge(
        fund_master[["amfi_code", "scheme_name", "category"]],
        on="amfi_code",
        how="left",
    )
    var_path = OUTPUT_DIR / "var_cvar_report.csv"
    var_report.to_csv(var_path, index=False)

    daily_rf = (1 + RISK_FREE_RATE) ** (1 / TRADING_DAYS) - 1
    sharpe_rows: list[dict[str, float | str]] = []
    for code, group in returns_data.groupby("amfi_code"):
        daily_returns = group["daily_return"]
        volatility = daily_returns.std()
        sharpe = (
            (daily_returns.mean() - daily_rf) / volatility * np.sqrt(TRADING_DAYS)
            if pd.notna(volatility) and volatility != 0
            else np.nan
        )
        sharpe_rows.append({"amfi_code": code, "sharpe_ratio": sharpe})

    sharpe_report = pd.DataFrame(sharpe_rows).merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "risk_category"]],
        on="amfi_code",
        how="left",
    )
    # Preserve a title-case alias for compatibility with earlier report consumers.
    sharpe_report["Sharpe_Ratio"] = sharpe_report["sharpe_ratio"]
    if "risk_grade" not in sharpe_report.columns:
        # Only reuse risk_category when its values are already the requested
        # recommendation grades; do not guess a mapping from fund categories.
        valid_grades = {"Low", "Moderate", "High"}
        observed_grades = set(
            sharpe_report["risk_category"].dropna().astype(str).str.strip().str.title()
        )
        if observed_grades and observed_grades.issubset(valid_grades):
            sharpe_report["risk_grade"] = (
                sharpe_report["risk_category"].astype(str).str.strip().str.title()
            )
    sharpe_path = OUTPUT_DIR / "fund_sharpe_report.csv"
    sharpe_report.to_csv(sharpe_path, index=False)

    selected_funds = [
        "Mirae Asset Large Cap",
        "ICICI Pru Midcap",
        "Kotak Flexicap",
        "HDFC Mid-Cap Opportunities",
        "ICICI Pru Bluechip",
    ]
    fig, axis = plt.subplots(figsize=(14, 7))
    for fund_name in selected_funds:
        matches = fund_master.loc[
            fund_master["scheme_name"].astype(str).str.contains(
                fund_name, case=False, na=False
            ),
            "amfi_code",
        ]
        if matches.empty:
            LOGGER.warning("Rolling Sharpe fund not found: %s", fund_name)
            continue
        code = matches.iloc[0]
        fund_data = returns_data[returns_data["amfi_code"] == code]
        rolling_std = fund_data["daily_return"].rolling(90).std()
        rolling_sharpe = (
            fund_data["daily_return"].rolling(90).mean()
            / rolling_std
            * np.sqrt(TRADING_DAYS)
        )
        axis.plot(fund_data["date"], rolling_sharpe, label=fund_name)

    axis.set_title("90-Day Rolling Sharpe Ratio")
    axis.set_xlabel("Date")
    axis.set_ylabel("Rolling Sharpe Ratio")
    if axis.lines:
        axis.legend()
    axis.grid(alpha=0.3)
    fig.tight_layout()
    rolling_path = OUTPUT_DIR / "rolling_sharpe_chart.png"
    fig.savefig(rolling_path, dpi=300)
    plt.close(fig)

    holdings["weight_pct"] = pd.to_numeric(holdings["weight_pct"], errors="coerce")
    holdings = holdings.dropna(subset=["amfi_code", "sector", "weight_pct"])
    sector_weights = (
        holdings.groupby(["amfi_code", "sector"], as_index=False)["weight_pct"].sum()
    )
    hhi = (
        sector_weights.assign(squared_weight=sector_weights["weight_pct"] ** 2)
        .groupby("amfi_code", as_index=False)["squared_weight"]
        .sum()
        .rename(columns={"squared_weight": "HHI"})
        .merge(fund_master[["amfi_code", "scheme_name"]], on="amfi_code", how="left")
        .sort_values("HHI", ascending=False)
    )
    hhi_path = OUTPUT_DIR / "sector_hhi_report.csv"
    hhi.to_csv(hhi_path, index=False)

    fig, axis = plt.subplots(figsize=(13, 7))
    axis.barh(hhi["scheme_name"], hhi["HHI"])
    axis.set_title("Sector Concentration - HHI")
    axis.set_xlabel("Herfindahl-Hirschman Index")
    axis.set_ylabel("Mutual Fund")
    axis.invert_yaxis()
    fig.tight_layout()
    hhi_chart_path = OUTPUT_DIR / "sector_hhi_comparison.png"
    fig.savefig(hhi_chart_path, dpi=300)
    plt.close(fig)

    outputs = {
        "var_cvar": var_path,
        "sharpe": sharpe_path,
        "rolling_sharpe_chart": rolling_path,
        "sector_hhi": hhi_path,
        "sector_hhi_chart": hhi_chart_path,
    }
    LOGGER.info("Advanced metrics completed; generated %s output files", len(outputs))
    return outputs


def main() -> None:
    """Command-line entry point for advanced metrics generation."""
    calculate_metrics()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    main()
