from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "outputs" / "fund_sharpe_report.csv"


def recommend_funds(risk_appetite, top_n=3):

    risk_appetite = risk_appetite.strip().title()

    if risk_appetite not in ["Low", "Moderate", "High"]:
        print("Invalid risk appetite. Choose Low, Moderate, or High.")
        return None

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Fund Sharpe report not found: {INPUT_FILE}"
        )

    sharpe_df = pd.read_csv(INPUT_FILE)

    recommendations = (
        sharpe_df[
            sharpe_df["risk_grade"] == risk_appetite
        ]
        .sort_values("sharpe_ratio", ascending=False)
        .head(top_n)
        [["scheme_name", "fund_house", "risk_category", "sharpe_ratio"]]
        .reset_index(drop=True)
    )

    recommendations.index += 1

    print(f"\nTop {top_n} Funds for {risk_appetite} Risk Appetite")
    print(recommendations.to_string())

    return recommendations


if __name__ == "__main__":

    recommend_funds("Low")
    recommend_funds("Moderate")
    recommend_funds("High")