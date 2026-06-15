"""Generates EDA charts (Day 3) for the final report."""
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

BASE = "/home/claude/bluestock_mf_capstone/data/processed"
OUT  = "/home/claude/bluestock_mf_capstone/reports"

plt.rcParams.update({'figure.facecolor':'#FFFFFF','axes.facecolor':'#FFFFFF','font.size':10})

funds = pd.read_csv(f"{BASE}/fund_master.csv")
nav   = pd.read_csv(f"{BASE}/nav_history.csv", parse_dates=["date"])
aum   = pd.read_csv(f"{BASE}/aum_by_fund_house.csv")
sip   = pd.read_csv(f"{BASE}/monthly_sip_inflows.csv")
folio = pd.read_csv(f"{BASE}/industry_folio_count.csv")
tx    = pd.read_csv(f"{BASE}/investor_transactions.csv", parse_dates=["transaction_date"])
cat_inflow = pd.read_csv(f"{BASE}/category_inflows.csv")

# 1. NAV trend lines (sample of 8 funds for clarity)
fig, ax = plt.subplots(figsize=(12,6))
sample_codes = funds.amfi_code.unique()[:8]
for code in sample_codes:
    grp = nav[nav.amfi_code==code].sort_values("date")
    name = funds[funds.amfi_code==code].scheme_name.values[0][:25]
    ax.plot(grp.date, grp.nav, linewidth=1, alpha=0.8, label=name)
ax.set_title("NAV Trends — Sample of 8 Schemes (2022–2026)", fontsize=13, fontweight='bold')
ax.set_xlabel("Date"); ax.set_ylabel("NAV (₹)")
ax.legend(fontsize=7, ncol=2)
ax.grid(True, alpha=0.3)
plt.tight_layout(); plt.savefig(f"{OUT}/eda_nav_trends.png", dpi=150, bbox_inches='tight'); plt.close()

# 2. AUM growth by fund house
fig, ax = plt.subplots(figsize=(12,6))
aum_pivot = aum.pivot_table(index="quarter", columns="fund_house", values="aum_crore", aggfunc='sum')
aum_yearly = aum.copy()
aum_yearly["year"] = aum_yearly["quarter"].str[:4]
yearly = aum_yearly.groupby(["year","fund_house"])["aum_crore"].mean().reset_index()
yearly_pivot = yearly.pivot(index="year", columns="fund_house", values="aum_crore")
yearly_pivot.plot(kind="bar", ax=ax, width=0.8)
ax.set_title("AUM Growth by Fund House (₹ Crore, Yearly Avg)", fontsize=13, fontweight='bold')
ax.set_ylabel("AUM (₹ Crore)"); ax.set_xlabel("Year")
ax.legend(fontsize=7, ncol=2)
ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout(); plt.savefig(f"{OUT}/eda_aum_growth.png", dpi=150, bbox_inches='tight'); plt.close()

# 3. SIP inflow trend
fig, ax = plt.subplots(figsize=(12,5))
sip['month_dt'] = pd.to_datetime(sip['month'])
ax.plot(sip.month_dt, sip.sip_inflow_crore, color='#2563EB', linewidth=2)
ax.scatter([sip.month_dt.iloc[-1]],[sip.sip_inflow_crore.iloc[-1]], color='red', zorder=5, s=60)
ax.annotate(f'₹{sip.sip_inflow_crore.iloc[-1]:,.0f} Cr\n(Dec 2025, all-time high)',
             xy=(sip.month_dt.iloc[-1], sip.sip_inflow_crore.iloc[-1]),
             xytext=(-140,-30), textcoords='offset points', fontsize=10, fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='red'))
ax.set_title("Monthly SIP Inflow Trend (Jan 2022 – Dec 2025)", fontsize=13, fontweight='bold')
ax.set_ylabel("SIP Inflow (₹ Crore)"); ax.set_xlabel("Month")
ax.grid(True, alpha=0.3)
plt.tight_layout(); plt.savefig(f"{OUT}/eda_sip_trend.png", dpi=150, bbox_inches='tight'); plt.close()

# 4. Category-wise inflow heatmap
fig, ax = plt.subplots(figsize=(12,5))
cat_pivot = cat_inflow.pivot_table(index="category", columns="month", values="net_inflow_crore", aggfunc='sum')
sns.heatmap(cat_pivot, cmap="RdYlGn", center=0, ax=ax, cbar_kws={'label':'Net Inflow (₹ Cr)'})
ax.set_title("Category-wise Net Inflows — FY 2024-25 (₹ Crore)", fontsize=13, fontweight='bold')
ax.set_xlabel("Month"); ax.set_ylabel("Category")
plt.xticks(rotation=45, ha='right')
plt.tight_layout(); plt.savefig(f"{OUT}/eda_category_heatmap.png", dpi=150, bbox_inches='tight'); plt.close()

# 5. Demographics: age distribution + SIP boxplot
fig, axes = plt.subplots(1,2, figsize=(12,5))
age_order = ["18-25","26-35","36-45","46-55","56+"]
age_counts = tx.drop_duplicates("investor_id").age_group.value_counts().reindex(age_order)
axes[0].pie(age_counts, labels=age_counts.index, autopct='%1.1f%%', startangle=90,
            colors=sns.color_palette("Set2"))
axes[0].set_title("Investor Age Group Distribution", fontweight='bold')

sip_tx = tx[tx.transaction_type=="SIP"]
sns.boxplot(data=sip_tx, x="age_group", y="amount_inr", order=age_order, ax=axes[1], palette="Set2")
axes[1].set_title("SIP Amount Distribution by Age Group", fontweight='bold')
axes[1].set_ylabel("SIP Amount (₹)"); axes[1].set_xlabel("Age Group")
plt.tight_layout(); plt.savefig(f"{OUT}/eda_demographics.png", dpi=150, bbox_inches='tight'); plt.close()

# 6. Geographic distribution
fig, axes = plt.subplots(1,2, figsize=(13,5))
state_amt = tx.groupby("state").amount_inr.sum().sort_values(ascending=True)
axes[0].barh(state_amt.index, state_amt.values/1e7, color='#16A34A')
axes[0].set_title("Total Transaction Amount by State (₹ Crore)", fontweight='bold')
axes[0].set_xlabel("Amount (₹ Crore)")

tier_counts = tx.drop_duplicates("investor_id").city_tier.value_counts()
axes[1].pie(tier_counts, labels=tier_counts.index, autopct='%1.1f%%', startangle=90,
            colors=["#2563EB","#D97706"])
axes[1].set_title("Investor Distribution: T30 vs B30 Cities", fontweight='bold')
plt.tight_layout(); plt.savefig(f"{OUT}/eda_geo_distribution.png", dpi=150, bbox_inches='tight'); plt.close()

# 7. Folio count growth
fig, ax = plt.subplots(figsize=(10,5))
total_folio = folio[folio.category=="Total"]
yearly_totals = folio[folio.category!="Total"].groupby("year").folios_crore.sum().reset_index()
all_points = pd.concat([yearly_totals, total_folio.rename(columns={"year":"year"})[["year","folios_crore"]]])
all_points = all_points.sort_values("year")
ax.plot(all_points.year, all_points.folios_crore, marker='o', color='#7C3AED', linewidth=2)
ax.annotate('26.12 Cr\n(Dec 2025)', xy=(2025.5, 26.12), xytext=(2023.5, 24),
             fontsize=10, fontweight='bold', arrowprops=dict(arrowstyle='->'))
ax.set_title("Total Mutual Fund Folio Count Growth (2022–2025)", fontsize=13, fontweight='bold')
ax.set_ylabel("Folios (Crore)"); ax.set_xlabel("Year")
ax.grid(True, alpha=0.3)
plt.tight_layout(); plt.savefig(f"{OUT}/eda_folio_growth.png", dpi=150, bbox_inches='tight'); plt.close()

# 8. Correlation matrix of NAV returns (10 funds)
fig, ax = plt.subplots(figsize=(9,7))
sample10 = funds.amfi_code.unique()[:10]
returns_dict = {}
for code in sample10:
    grp = nav[nav.amfi_code==code].sort_values("date").set_index("date")
    name = funds[funds.amfi_code==code].scheme_name.values[0][:20]
    returns_dict[name] = grp["nav"].pct_change()
ret_df = pd.DataFrame(returns_dict).dropna()
corr = ret_df.corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax,
            cbar_kws={'label':'Correlation'}, annot_kws={"size":7})
ax.set_title("Correlation Matrix — Daily Returns (10 Funds)", fontsize=13, fontweight='bold')
plt.xticks(rotation=45, ha='right', fontsize=7); plt.yticks(fontsize=7)
plt.tight_layout(); plt.savefig(f"{OUT}/eda_correlation_matrix.png", dpi=150, bbox_inches='tight'); plt.close()

# 9. Sector allocation donut
ph = pd.read_csv(f"{BASE}/portfolio_holdings.csv")
fig, ax = plt.subplots(figsize=(8,8))
sector_wts = ph.groupby("sector").weight_pct.sum().sort_values(ascending=False)
colors = sns.color_palette("tab20", len(sector_wts))
wedges, texts, autotexts = ax.pie(sector_wts, labels=sector_wts.index, autopct='%1.1f%%',
       startangle=90, colors=colors, wedgeprops=dict(width=0.4))
ax.set_title("Sector Allocation Across All Equity Fund Portfolios", fontsize=13, fontweight='bold')
plt.tight_layout(); plt.savefig(f"{OUT}/eda_sector_allocation.png", dpi=150, bbox_inches='tight'); plt.close()

print("All 9 EDA charts generated in reports/")
