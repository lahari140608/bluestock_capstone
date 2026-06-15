"""
recommender.py — Simple Mutual Fund Recommender
Bluestock Fintech Capstone | Day 6

HOW TO USE (from terminal):
    python recommender.py

HOW IT WORKS:
    1. Load fund performance data (var_cvar_report.csv + fund_master.csv)
    2. Ask user for risk appetite: Low / Moderate / High / Very High
    3. Filter funds whose risk_category matches the input
    4. Return top 3 funds sorted by Sharpe Ratio (higher = better risk-adjusted return)
"""

import pandas as pd
import os

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))
VAR_PATH    = os.path.join(BASE, "outputs", "var_cvar_report.csv")
FUNDS_PATH  = os.path.join(BASE, "fund_master.csv")

def load_data():
    """Load and merge performance + fund master data."""
    perf  = pd.read_csv(VAR_PATH)
    funds = pd.read_csv(FUNDS_PATH)
    merged = perf.merge(funds[["amfi_code","risk_category","expense_ratio_pct"]],
                        on="amfi_code", how="left")
    return merged

def recommend(risk_appetite: str, df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter funds by risk appetite and return top 3 by Sharpe ratio.
    
    Parameters
    ----------
    risk_appetite : str
        One of: Low | Moderate | High | Very High
    df : pd.DataFrame
        Combined performance + fund master dataframe

    Returns
    -------
    pd.DataFrame with top 3 recommended funds
    """
    risk_appetite = risk_appetite.strip().title()
    valid = ["Low", "Moderate", "High", "Very High"]
    if risk_appetite not in valid:
        raise ValueError(f"Invalid input. Choose from: {valid}")

    filtered = df[df["risk_category"] == risk_appetite].copy()

    if filtered.empty:
        print(f"  No funds found for risk appetite: {risk_appetite}")
        return pd.DataFrame()

    top3 = (filtered
            .sort_values("sharpe_ratio", ascending=False)
            .head(3)
            [["scheme_name","fund_house","category","sharpe_ratio",
              "ann_return_pct","var_95_pct","expense_ratio_pct"]]
            .reset_index(drop=True))
    top3.index += 1   # 1-based ranking
    top3.columns = ["Fund Name","AMC","Category","Sharpe","Return (Ann%)","VaR 95%","Expense %"]
    return top3

def print_recommendation(risk_appetite: str, df: pd.DataFrame):
    """Pretty-print the recommendation table."""
    print("\n" + "═"*70)
    print(f"  🔍  Fund Recommendations for Risk Appetite: {risk_appetite.upper()}")
    print("═"*70)
    result = recommend(risk_appetite, df)
    if not result.empty:
        pd.set_option("display.width", 120)
        pd.set_option("display.max_colwidth", 40)
        print(result.to_string())
        print("\n  💡 Tip: Higher Sharpe = better return per unit of risk taken.")
        print("         Lower VaR = smaller potential daily loss in bad markets.")
    print("═"*70 + "\n")

# ── Main interactive loop ─────────────────────────────────────────────────────
if __name__ == "__main__":
    df = load_data()
    print("\n╔══════════════════════════════════════════════════╗")
    print("║  Bluestock Fintech — Fund Recommender  v1.0     ║")
    print("╚══════════════════════════════════════════════════╝")
    print("Available risk levels: Low | Moderate | High | Very High")
    print("Type 'quit' to exit.\n")

    # Demo: run all 4 risk levels automatically then ask for user input
    for demo_risk in ["Low", "Moderate", "High", "Very High"]:
        print_recommendation(demo_risk, df)

    while True:
        user_input = input("Enter your risk appetite (or 'quit'): ").strip()
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
        try:
            print_recommendation(user_input, df)
        except ValueError as e:
            print(f"  ⚠  {e}")
