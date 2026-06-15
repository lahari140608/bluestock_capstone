"""Builds the fund scorecard (composite 0-100 score) from scheme_performance.csv."""
import pandas as pd
import numpy as np

BASE = "/home/claude/bluestock_mf_capstone/data/processed"
perf = pd.read_csv(f"{BASE}/scheme_performance.csv")

# Rank-based scoring (higher rank = better, normalized 0-100)
perf["r3_rank"]      = perf["return_3yr_pct"].rank(pct=True) * 100
perf["sharpe_rank"]  = perf["sharpe_ratio"].rank(pct=True) * 100
perf["alpha_rank"]   = perf["alpha"].rank(pct=True) * 100
perf["expense_rank"] = (1 - perf["expense_ratio_pct"].rank(pct=True)) * 100  # inverse
perf["maxdd_rank"]   = perf["max_drawdown_pct"].rank(pct=True) * 100         # less negative = higher pct rank = better

perf["composite_score"] = (
    0.30*perf["r3_rank"] + 0.25*perf["sharpe_rank"] + 0.20*perf["alpha_rank"]
    + 0.15*perf["expense_rank"] + 0.10*perf["maxdd_rank"]
).round(1)

scorecard = perf.sort_values("composite_score", ascending=False)[
    ["amfi_code","scheme_name","fund_house","category","return_3yr_pct",
     "sharpe_ratio","alpha","expense_ratio_pct","max_drawdown_pct","composite_score"]
]
scorecard.to_csv(f"{BASE}/fund_scorecard.csv", index=False)
print("Top 5 by Composite Score:")
print(scorecard.head(5).to_string(index=False))
print("\nBottom 5 by Composite Score:")
print(scorecard.tail(5).to_string(index=False))
