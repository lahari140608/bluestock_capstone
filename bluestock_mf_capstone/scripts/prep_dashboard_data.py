"""Prepares JSON data summaries for dashboard mockup pages."""
import pandas as pd, json
BASE = "/home/claude/bluestock_mf_capstone/data/processed"

funds = pd.read_csv(f"{BASE}/fund_master.csv")
aum   = pd.read_csv(f"{BASE}/aum_by_fund_house.csv")
sip   = pd.read_csv(f"{BASE}/monthly_sip_inflows.csv")
perf  = pd.read_csv(f"{BASE}/scheme_performance.csv")
tx    = pd.read_csv(f"{BASE}/investor_transactions.csv", parse_dates=["transaction_date"])
scorecard = pd.read_csv(f"{BASE}/fund_scorecard.csv")

# Page 1: Industry overview
aum_2025 = aum[aum.quarter=="2025Q4"].groupby("fund_house").aum_crore.sum().sort_values(ascending=False).head(10)
industry_aum_trend = aum.groupby("quarter").aum_crore.sum().reset_index()

# Page 3: Investor analytics
state_amt = tx.groupby("state").amount_inr.sum().sort_values(ascending=False).head(8)
tx_type_split = tx.transaction_type.value_counts()
age_sip = tx[tx.transaction_type=="SIP"].groupby("age_group").amount_inr.mean()

# Page 4: SIP & market trends
sip['month_dt'] = pd.to_datetime(sip['month'])
sip_recent = sip.tail(24)

data = {
    "page1": {
        "total_aum_lakh_cr": 81,
        "sip_inflow_cr": 31002,
        "folios_cr": 26.12,
        "num_schemes": 1908,
        "aum_by_house": [{"name":k,"value":round(v/100000,2)} for k,v in aum_2025.items()],
        "industry_aum_trend": [{"q":r.quarter,"v":round(r.aum_crore/100000,2)} for _,r in industry_aum_trend.iterrows()][::6]
    },
    "page2": {
        "scorecard": scorecard.head(8)[["scheme_name","category","return_3yr_pct","sharpe_ratio","composite_score"]].to_dict("records")
    },
    "page3": {
        "state_amt": [{"name":k,"value":round(v/1e7,1)} for k,v in state_amt.items()],
        "tx_split": {k:int(v) for k,v in tx_type_split.items()},
        "age_sip": {k:round(v,0) for k,v in age_sip.items()}
    },
    "page4": {
        "sip_recent": [{"m":r.month,"v":r.sip_inflow_crore} for _,r in sip_recent.iterrows()],
        "sip_accounts_growth_pct": round((9.35-4.5)/4.5*100,1)
    }
}
with open("/home/claude/bluestock_mf_capstone/dashboard_mockup/data.json","w") as f:
    json.dump(data, f)
print("Dashboard data prepared.")
print(json.dumps(data["page1"], indent=2)[:500])
