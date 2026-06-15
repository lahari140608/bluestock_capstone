"""Generates Day 4 performance analytics charts."""
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings("ignore")

BASE = "/home/claude/bluestock_mf_capstone/data/processed"
OUT  = "/home/claude/bluestock_mf_capstone/reports"
plt.rcParams.update({'figure.facecolor':'#FFFFFF','axes.facecolor':'#FFFFFF','font.size':10})

perf = pd.read_csv(f"{BASE}/scheme_performance.csv")
nav  = pd.read_csv(f"{BASE}/nav_history.csv", parse_dates=["date"])
bench = pd.read_csv(f"{BASE}/benchmark_indices.csv", parse_dates=["date"])
scorecard = pd.read_csv(f"{BASE}/fund_scorecard.csv")

# 1. Return vs Risk scatter (bubble = |alpha| as proxy for AUM size)
fig, ax = plt.subplots(figsize=(11,7))
colors_map = {c:plt.cm.tab10(i) for i,c in enumerate(perf.category.unique())}
for cat, grp in perf.groupby("category"):
    ax.scatter(grp.std_dev_ann_pct, grp.return_3yr_pct,
                s=np.abs(grp.alpha)*8+30, alpha=0.65, label=cat, color=colors_map[cat])
ax.axhline(0, color='gray', linewidth=0.8)
ax.set_xlabel("Annualised Risk / Std Dev (%)")
ax.set_ylabel("3-Year Return (%)")
ax.set_title("Risk vs Return — All 40 Funds (bubble size = |Alpha|)", fontsize=13, fontweight='bold')
ax.legend(fontsize=8, ncol=2)
ax.grid(True, alpha=0.3)
plt.tight_layout(); plt.savefig(f"{OUT}/perf_risk_return_scatter.png", dpi=150, bbox_inches='tight'); plt.close()

# 2. Benchmark comparison: top 5 funds vs Nifty 50/100 (last 3 years, indexed to 100)
fig, ax = plt.subplots(figsize=(12,6))
top5 = scorecard.head(5)
cutoff = nav.date.max() - pd.DateOffset(years=3)
for _, row in top5.iterrows():
    grp = nav[(nav.amfi_code==row.amfi_code) & (nav.date>=cutoff)].sort_values("date")
    idx = grp.nav / grp.nav.iloc[0] * 100
    ax.plot(grp.date, idx, linewidth=1.6, label=row.scheme_name[:30])

for idx_name in ["Nifty 50","Nifty 100"]:
    grp = bench[(bench.index_name==idx_name) & (bench.date>=cutoff)].sort_values("date")
    idx = grp.close_value / grp.close_value.iloc[0] * 100
    ax.plot(grp.date, idx, linewidth=2.2, linestyle='--', label=idx_name, color='black' if idx_name=="Nifty 50" else 'gray')

ax.set_title("Top 5 Funds vs Nifty 50 / Nifty 100 — Last 3 Years (Indexed to 100)",
              fontsize=13, fontweight='bold')
ax.set_ylabel("Indexed Value (Start = 100)"); ax.set_xlabel("Date")
ax.legend(fontsize=8, ncol=2)
ax.grid(True, alpha=0.3)
plt.tight_layout(); plt.savefig(f"{OUT}/perf_benchmark_comparison.png", dpi=150, bbox_inches='tight'); plt.close()

# Tracking error
te_rows=[]
nifty100 = bench[bench.index_name=="Nifty 100"].sort_values("date").set_index("date")["close_value"].pct_change()
for _, row in top5.iterrows():
    grp = nav[nav.amfi_code==row.amfi_code].sort_values("date").set_index("date")["nav"].pct_change()
    joined = pd.concat([grp, nifty100], axis=1, keys=["fund","bench"]).dropna()
    te = (joined["fund"]-joined["bench"]).std()*np.sqrt(252)*100
    te_rows.append({"scheme_name":row.scheme_name, "tracking_error_pct": round(te,2)})
te_df = pd.DataFrame(te_rows)
te_df.to_csv(f"{BASE}/tracking_error.csv", index=False)

print("Saved: perf_risk_return_scatter.png, perf_benchmark_comparison.png, tracking_error.csv")
print(te_df.to_string(index=False))
