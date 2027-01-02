"""Recommend mutual funds by the risk grade recorded in the Sharpe report."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "outputs" / "fund_sharpe_report.csv"
VALID_RISK_GRADES = {"Low", "Moderate", "High"}
LOGGER = logging.getLogger(__name__)


def recommend_funds(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    """Return the top funds for a requested risk grade, sorted by Sharpe ratio."""
    if not isinstance(top_n, int) or top_n < 1:
        raise ValueError("top_n must be a positive integer.")

    normalized_risk = risk_appetite.strip().title()
    if normalized_risk not in VALID_RISK_GRADES:
        raise ValueError("risk_appetite must be Low, Moderate, or High.")

    if not INPUT_FILE.is_file():
        raise FileNotFoundError(f"Fund Sharpe report not found: {INPUT_FILE}")

    report = pd.read_csv(INPUT_FILE)
    sharpe_column = "sharpe_ratio" if "sharpe_ratio" in report.columns else "Sharpe_Ratio"
    if "risk_grade" in report.columns:
        grade_column = "risk_grade"
    elif "risk_category" in report.columns:
        grade_values = set(
            report["risk_category"].dropna().astype(str).str.strip().str.title()
        )
        if not grade_values.intersection(VALID_RISK_GRADES):
            raise ValueError(
                "The report has no risk_grade column, and risk_category does not "
                "contain Low/Moderate/High labels. Provide a validated risk_grade mapping."
            )
        grade_column = "risk_category"
    else:
        grade_column = "risk_grade"

    required = {"scheme_name", "fund_house", sharpe_column, grade_column}
    missing = required.difference(report.columns)
    if missing:
        raise ValueError(f"Sharpe report is missing required columns: {sorted(missing)}")

    report[sharpe_column] = pd.to_numeric(report[sharpe_column], errors="coerce")
    selected = report[
        report[grade_column].astype(str).str.strip().str.title() == normalized_risk
    ]

    optional_columns = ["risk_category"] if "risk_category" in report.columns else []
    columns = ["scheme_name", "fund_house", *optional_columns, sharpe_column]
    recommendations = (
        selected.dropna(subset=[sharpe_column])
        .sort_values(sharpe_column, ascending=False)
        .head(top_n)[columns]
        .rename(columns={sharpe_column: "sharpe_ratio"})
        .reset_index(drop=True)
    )
    recommendations.index += 1
    LOGGER.info(
        "Generated %s recommendations for %s risk appetite",
        len(recommendations),
        normalized_risk,
    )
    return recommendations


def main() -> None:
    """Print recommendations for low, moderate, and high risk appetites."""
    for appetite in ("Low", "Moderate", "High"):
        result = recommend_funds(appetite)
        print(f"\nTop {len(result)} Funds for {appetite} Risk Appetite")
        print(result.to_string())


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    main()
