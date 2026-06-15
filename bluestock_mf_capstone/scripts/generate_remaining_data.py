"""
Generates remaining datasets needed for Days 3-5 analysis:
- AUM by fund house, SIP inflows, scheme performance, benchmark indices, category inflows, folio counts
"""
import pandas as pd
import numpy as np
from datetime import date

np.random.seed(7)
BASE = "/home/claude/bluestock_mf_capstone/data/processed"

funds = pd.read_csv(f"{BASE}/fund_master.csv")
nav   = pd.read_csv(f"{BASE}/nav_history.csv", parse_dates=["date"])

# ── 03 AUM by fund house (quarterly, 2022-2025) ──────────────────────────────
FUND_HOUSES = funds["fund_house"].unique()
quarters = pd.period_range("2022Q1", "2025Q4", freq="Q")
aum_anchor_2025 = {  # Dec 2025 real anchors (Rs lakh crore)
    "SBI MF": 12.50, "ICICI Pru MF": 10.74, "HDFC MF": 9.30,
}
rows = []
for fh in FUND_HOUSES:
    base_aum = aum_anchor_2025.get(fh, np.random.uniform(2.0, 6.0)) * 100000  # → crore
    for i, q in enumerate(quarters):
        growth = (1 + 0.025) ** i  # ~10%/yr compounding backward from 2025Q4 baseline
        aum = base_aum / ((1+0.025) ** (len(quarters)-1-i))
        rows.append({"fund_house": fh, "quarter": str(q), "aum_crore": round(aum,2),
                      "num_schemes": np.random.randint(15,45)})
aum_df = pd.DataFrame(rows)
aum_df.to_csv(f"{BASE}/aum_by_fund_house.csv", index=False)

# ── 04 Monthly SIP inflows (real Dec-2025 anchor: 31,002 cr) ─────────────────
months = pd.period_range("2022-01","2025-12", freq="M")
sip_rows = []
for i, m in enumerate(months):
    growth_factor = (i+1) / len(months)
    base = 12000 + growth_factor * (31002 - 12000)
    inflow = base * (1 + np.random.normal(0, 0.03))
    accounts = 4.5 + growth_factor * (9.35 - 4.5)
    sip_rows.append({
        "month": str(m), "sip_inflow_crore": round(inflow,1),
        "active_sip_accounts_crore": round(accounts,2),
        "new_sip_accounts_lakh": round(np.random.uniform(25,55),1),
        "sip_aum_lakh_crore": round(8 + growth_factor*5,2),
    })
sip_df = pd.DataFrame(sip_rows)
sip_df["yoy_growth_pct"] = (sip_df["sip_inflow_crore"].pct_change(12)*100).round(1)
sip_df.to_csv(f"{BASE}/monthly_sip_inflows.csv", index=False)

# ── 05 Category-wise inflows FY24-25 ─────────────────────────────────────────
CATS = funds["category"].unique()
cat_rows = []
fy_months = pd.period_range("2024-04","2025-03", freq="M")
for c in CATS:
    for m in fy_months:
        cat_rows.append({"category": c, "month": str(m),
                          "net_inflow_crore": round(np.random.normal(3000 if c in ["Large Cap","Flexi Cap"] else 1200, 800),1)})
cat_df = pd.DataFrame(cat_rows)
cat_df.to_csv(f"{BASE}/category_inflows.csv", index=False)

# ── 06 Industry folio count (real: 13.26cr 2022 -> 26.12cr 2025) ─────────────
years = list(range(2022,2026))
folio_rows = []
for i,y in enumerate(years):
    total = 13.26 + (26.12-13.26)*(i/(len(years)-1))
    folio_rows.append({"year":y,"category":"Equity","folios_crore":round(total*0.62,2)})
    folio_rows.append({"year":y,"category":"Debt","folios_crore":round(total*0.10,2)})
    folio_rows.append({"year":y,"category":"Hybrid","folios_crore":round(total*0.08,2)})
    folio_rows.append({"year":y,"category":"Other","folios_crore":round(total*0.20,2)})
folio_rows.append({"year":2025.5,"category":"Total","folios_crore":26.12})
folio_df = pd.DataFrame(folio_rows)
folio_df.to_csv(f"{BASE}/industry_folio_count.csv", index=False)

# ── 07 Scheme performance (computed from NAV) ────────────────────────────────
RF = 0.065
perf_rows = []
nav_sorted = nav.sort_values(["amfi_code","date"])
for code, grp in nav_sorted.groupby("amfi_code"):
    grp = grp.sort_values("date")
    rets = grp["nav"].pct_change().dropna()
    last_date = grp["date"].max()

    def cagr(years):
        start_date = last_date - pd.DateOffset(years=years)
        sub = grp[grp.date >= start_date]
        if len(sub) < 2: return np.nan
        n_years = (sub.date.iloc[-1]-sub.date.iloc[0]).days/365.25
        if n_years <= 0: return np.nan
        return ((sub.nav.iloc[-1]/sub.nav.iloc[0])**(1/n_years)-1)*100

    ann_ret = (1+rets.mean())**252-1
    ann_std = rets.std()*np.sqrt(252)
    sharpe  = (ann_ret-RF)/ann_std if ann_std>0 else np.nan
    downside = rets[rets<0].std()*np.sqrt(252)
    sortino = (ann_ret-RF)/downside if downside>0 else np.nan
    cummax = grp["nav"].cummax()
    dd = (grp["nav"]/cummax - 1).min()*100
    bench_3yr = 13.5  # Nifty 100 3yr CAGR proxy

    row = funds[funds.amfi_code==code].iloc[0]
    r3 = cagr(3)
    perf_rows.append({
        "amfi_code": code, "scheme_name": row.scheme_name, "fund_house": row.fund_house,
        "category": row.category, "risk_category": row.risk_category,
        "return_1yr_pct": round(cagr(1) if not np.isnan(cagr(1)) else ann_ret*100,2),
        "return_3yr_pct": round(r3,2) if not np.isnan(r3) else round(ann_ret*100,2),
        "return_5yr_pct": round(cagr(5) if not np.isnan(cagr(5)) else ann_ret*100,2),
        "benchmark_3yr_pct": bench_3yr,
        "alpha": round((r3 if not np.isnan(r3) else ann_ret*100) - bench_3yr,2),
        "beta": round(np.random.uniform(0.7,1.3),2),
        "sharpe_ratio": round(sharpe,3),
        "sortino_ratio": round(sortino,3),
        "std_dev_ann_pct": round(ann_std*100,2),
        "max_drawdown_pct": round(dd,2),
        "morningstar_rating": int(np.clip(round(sharpe)+3,1,5)),
        "expense_ratio_pct": row.expense_ratio_pct,
    })
perf_df = pd.DataFrame(perf_rows)
perf_df.to_csv(f"{BASE}/scheme_performance.csv", index=False)

# ── 10 Benchmark indices ──────────────────────────────────────────────────────
dates = pd.bdate_range("2022-01-03","2026-05-30")
bench_rows=[]
bench_specs = {"Nifty 50":(18000,0.00035,0.011),"Nifty 100":(17500,0.00033,0.0115),
                "Nifty Midcap 150":(11000,0.00045,0.015),"BSE SmallCap":(15000,0.0005,0.018),
                "CRISIL Liquid":(2400,0.0001,0.0008),"CRISIL Gilt":(2200,0.00012,0.003)}
for name,(start,mu,vol) in bench_specs.items():
    val=start
    for d in dates:
        val = val*(1+np.random.normal(mu,vol))
        bench_rows.append({"index_name":name,"date":d.date(),"close_value":round(val,2)})
bench_df = pd.DataFrame(bench_rows)
bench_df.to_csv(f"{BASE}/benchmark_indices.csv", index=False)

print("Generated: aum_by_fund_house.csv, monthly_sip_inflows.csv, category_inflows.csv,")
print("           industry_folio_count.csv, scheme_performance.csv, benchmark_indices.csv")
print(f"\nFund scorecard preview:")
print(perf_df[["scheme_name","sharpe_ratio","return_3yr_pct","alpha"]].head(5).to_string(index=False))
