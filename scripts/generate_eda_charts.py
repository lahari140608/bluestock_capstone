import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Headless execution
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go

# Setup paths
PROCESSED_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\processed"
CHARTS_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\reports\charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# Set plotting styles
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 16,
    'figure.figsize': (10, 6)
})

# Load datasets
df_nav = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_nav.csv"))
df_aum = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_aum.csv"))
df_sip = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_sip_inflows.csv"))
df_cat = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_category_inflows.csv"))
df_trans = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_transactions.csv"))
df_folio = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_folio_count.csv"))
df_hold = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_portfolio_holdings.csv"))
df_perf = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_performance.csv"))

# Parse dates
df_nav['date'] = pd.to_datetime(df_nav['date'])
df_aum['date'] = pd.to_datetime(df_aum['date'])
df_sip['month_dt'] = pd.to_datetime(df_sip['month'] + "-01")
df_cat['month_dt'] = pd.to_datetime(df_cat['month'] + "-01")
df_folio['month_dt'] = pd.to_datetime(df_folio['month'] + "-01")
df_trans['transaction_date'] = pd.to_datetime(df_trans['transaction_date'])

print("All cleaned datasets loaded. Starting chart generation...")

# ==========================================
# CHART 1: NAV Trend Lines (2022-2026)
# ==========================================
plt.figure(figsize=(14, 7))
for code in df_nav['amfi_code'].unique()[:5]:  # Plot first 5 schemes for visual clarity
    scheme_df = df_nav[df_nav['amfi_code'] == code]
    plt.plot(scheme_df['date'], scheme_df['nav'], label=f"Scheme {code}", alpha=0.85)

# Annotate key market phases
plt.axvspan(pd.to_datetime('2022-01-01'), pd.to_datetime('2022-06-30'), color='gray', alpha=0.1)
plt.text(pd.to_datetime('2022-03-01'), plt.ylim()[0] + 5, "COVID Recovery\n& Inflation Fears", fontsize=9, style='italic')

plt.axvspan(pd.to_datetime('2023-01-01'), pd.to_datetime('2023-12-31'), color='green', alpha=0.08)
plt.text(pd.to_datetime('2023-06-01'), plt.ylim()[0] + 5, "2023 Bull Market Rally", fontsize=9, fontweight='bold', color='darkgreen')

plt.axvspan(pd.to_datetime('2024-03-01'), pd.to_datetime('2024-06-30'), color='red', alpha=0.08)
plt.text(pd.to_datetime('2024-04-15'), plt.ylim()[0] + 15, "2024 Election\nCorrections", fontsize=9, color='darkred')

plt.title("Daily NAV Trends & Key Market Phases (2022-2026)")
plt.xlabel("Date")
plt.ylabel("Net Asset Value (NAV)")
plt.legend(loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "01_nav_trends.png"), dpi=200)
plt.close()

# ==========================================
# CHART 2: Correlation Matrix Heatmap
# ==========================================
# Pivot NAV to compute daily returns correlation across 10 schemes
selected_codes = df_nav['amfi_code'].unique()[:10]
df_pivot = df_nav[df_nav['amfi_code'].isin(selected_codes)].pivot(index='date', columns='amfi_code', values='nav')
df_returns = df_pivot.pct_change().dropna()
corr_matrix = df_returns.corr()

plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", fmt=".2f", cbar=True, square=True)
plt.title("Pairwise NAV Returns Correlation Heatmap (10 Schemes)")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "02_nav_correlation.png"), dpi=200)
plt.close()

# ==========================================
# CHART 3: NAV Daily Returns Distribution
# ==========================================
plt.figure(figsize=(10, 6))
for code in selected_codes[:3]:
    scheme_returns = df_returns[code]
    sns.kdeplot(scheme_returns, fill=True, label=f"Scheme {code}", alpha=0.3)
plt.xlim(-0.04, 0.04)
plt.title("Daily Returns Density Distribution (Select Schemes)")
plt.xlabel("Daily Return")
plt.ylabel("Density")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "03_returns_distribution.png"), dpi=200)
plt.close()

# ==========================================
# CHART 4: AUM Growth by AMC (2022-2025)
# ==========================================
df_aum['year'] = df_aum['date'].dt.year
top_amcs = df_aum.groupby('fund_house')['aum_crore'].mean().nlargest(5).index
df_aum_top = df_aum[df_aum['fund_house'].isin(top_amcs)]

plt.figure(figsize=(12, 7))
sns.barplot(data=df_aum_top, x="fund_house", y="aum_crore", hue="year", palette="viridis")
plt.title("AUM Growth by Top 5 Fund Houses (2022-2025)")
plt.xlabel("Fund House")
plt.ylabel("AUM (in Crore)")
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "04_aum_growth_amc.png"), dpi=200)
plt.close()

# ==========================================
# CHART 5: AUM Market Share Distribution
# ==========================================
latest_date = df_aum['date'].max()
df_latest_aum = df_aum[df_aum['date'] == latest_date].nlargest(6, 'aum_crore')
# Group others
other_aum_sum = df_aum[df_aum['date'] == latest_date]['aum_crore'].sum() - df_latest_aum['aum_crore'].sum()
df_pie = pd.concat([df_latest_aum, pd.DataFrame([{'fund_house': 'Others', 'aum_crore': other_aum_sum}])], ignore_index=True)

plt.figure(figsize=(8, 8))
plt.pie(df_pie['aum_crore'], labels=df_pie['fund_house'], autopct='%1.1f%%', startangle=140, colors=sns.color_palette("Set2"))
plt.title(f"AUM Market Share Distribution (As of {latest_date.strftime('%b %Y')})")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "05_aum_market_share.png"), dpi=200)
plt.close()

# ==========================================
# CHART 6: Active Schemes Count by AMC
# ==========================================
plt.figure(figsize=(10, 6))
for amc in top_amcs[:3]:
    amc_df = df_aum[df_aum['fund_house'] == amc].sort_values('date')
    plt.plot(amc_df['date'], amc_df['num_schemes'], marker='o', label=amc)
plt.title("Active Schemes Count Trend by Major AMCs")
plt.xlabel("Date")
plt.ylabel("Number of Active Schemes")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "06_active_schemes_trend.png"), dpi=200)
plt.close()

# ==========================================
# CHART 7: SIP Inflow Time-Series (Milestone Marked)
# ==========================================
plt.figure(figsize=(12, 6))
plt.plot(df_sip['month_dt'], df_sip['sip_inflow_crore'], color='darkblue', linewidth=2.5, marker='s', markersize=4)

# Highlight Dec 2025 Rs.31,002 Cr milestone
milestone_date = pd.to_datetime('2025-12-01')
milestone_val = 31002.0
plt.plot(milestone_date, milestone_val, marker='o', color='red', markersize=10, label="Dec 2025 Milestone (Rs.31,002 Cr)")
plt.annotate("Rs.31,002 Cr Milestone\nDec 2025", 
             xy=(milestone_date, milestone_val), 
             xytext=(pd.to_datetime('2025-01-01'), 28000),
             arrowprops=dict(facecolor='red', arrowstyle="->", connectionstyle="arc3,rad=-0.1"),
             fontsize=10, color='red', fontweight='bold')

plt.title("Monthly Systematic Investment Plan (SIP) Inflows (2022-2025)")
plt.xlabel("Timeline")
plt.ylabel("SIP Inflow Amount (in Crore)")
plt.legend(loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "07_sip_inflows_trend.png"), dpi=200)
plt.close()

# ==========================================
# CHART 8: Category Inflow Heatmap
# ==========================================
df_pivot_cat = df_cat.pivot(index='category', columns='month', values='net_inflow_crore')
plt.figure(figsize=(14, 8))
sns.heatmap(df_pivot_cat, cmap="YlGnBu", cbar_kws={'label': 'Net Inflow (Crore)'}, annot=False)
plt.title("Net Inflows Heatmap by Fund Category (2024-2026)")
plt.xlabel("Month")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "08_category_inflow_heatmap.png"), dpi=200)
plt.close()

# ==========================================
# CHART 9: Cumulative Net Inflow by Category
# ==========================================
df_cat_sum = df_cat.groupby('category')['net_inflow_crore'].sum().sort_values(ascending=False).reset_index()
plt.figure(figsize=(10, 6))
sns.barplot(data=df_cat_sum, x="net_inflow_crore", y="category", palette="crest_r")
plt.title("Cumulative Net Inflow by Mutual Fund Category")
plt.xlabel("Total Net Inflow (in Crore)")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "09_cumulative_category_inflow.png"), dpi=200)
plt.close()

# ==========================================
# CHART 10: Investor Demographics (Age Group Pie)
# ==========================================
df_age = df_trans.groupby('age_group').size().reset_index(name='count')
plt.figure(figsize=(8, 8))
plt.pie(df_age['count'], labels=df_age['age_group'], autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel"))
plt.title("Transaction Distribution by Investor Age Group")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "10_age_demographics.png"), dpi=200)
plt.close()

# ==========================================
# CHART 11: Transaction Amount Box Plot by Age Group
# ==========================================
plt.figure(figsize=(10, 6))
sns.boxplot(data=df_trans, x="age_group", y="amount_inr", palette="Set3")
plt.title("Transaction Amount Box Plot across Age Groups")
plt.xlabel("Age Group")
plt.ylabel("Transaction Amount (INR)")
plt.yscale('log')  # Log scale to handle range variation
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "11_transaction_amount_boxplot.png"), dpi=200)
plt.close()

# ==========================================
# CHART 12: Violin Plot of Amount by Gender
# ==========================================
plt.figure(figsize=(8, 6))
sns.violinplot(data=df_trans, x="gender", y="amount_inr", palette="pastel", split=True)
plt.title("Transaction Amount Violin Distribution by Gender")
plt.xlabel("Gender")
plt.ylabel("Transaction Amount (INR)")
plt.yscale('log')
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "12_gender_violin_distribution.png"), dpi=200)
plt.close()

# ==========================================
# CHART 13: Transaction Count by Payment Mode
# ==========================================
df_payment = df_trans.groupby('payment_mode').size().reset_index(name='count').sort_values('count', ascending=False)
plt.figure(figsize=(10, 6))
sns.barplot(data=df_payment, x="count", y="payment_mode", palette="rocket")
plt.title("Transaction Volume Distribution by Payment Mode")
plt.xlabel("Number of Transactions")
plt.ylabel("Payment Mode")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "13_payment_mode_distribution.png"), dpi=200)
plt.close()

# ==========================================
# CHART 14: Annual Income Distribution by Gender
# ==========================================
plt.figure(figsize=(10, 6))
sns.histplot(data=df_trans, x="annual_income_lakh", hue="gender", kde=True, multiple="stack", palette="muted")
plt.title("Annual Income Distribution of Investors by Gender")
plt.xlabel("Annual Income (in Lakhs)")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "14_income_distribution.png"), dpi=200)
plt.close()

# ==========================================
# CHART 15: Geographic Distribution (SIP Amount by State)
# ==========================================
df_state = df_trans.groupby('state')['amount_inr'].sum().sort_values(ascending=False).reset_index()
plt.figure(figsize=(12, 8))
sns.barplot(data=df_state, x="amount_inr", y="state", palette="flare_r")
plt.title("Total Transaction Investment Value by Indian State")
plt.xlabel("Total Investment Value (INR)")
plt.ylabel("State")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "15_state_investment.png"), dpi=200)
plt.close()

# ==========================================
# CHART 16: T30 vs B30 City Tier Value Share
# ==========================================
df_tier = df_trans.groupby('city_tier')['amount_inr'].sum().reset_index()
plt.figure(figsize=(8, 8))
plt.pie(df_tier['amount_inr'], labels=df_tier['city_tier'], autopct='%1.1f%%', startangle=90, colors=['#4ea8de', '#90e0ef'])
plt.title("T30 vs B30 City Tier Investment Value Share")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "16_city_tier_share.png"), dpi=200)
plt.close()

# ==========================================
# CHART 17: Folio Count Growth (2022-2025)
# ==========================================
plt.figure(figsize=(10, 6))
plt.plot(df_folio['month_dt'], df_folio['total_folios_crore'], label="Total Folios", marker='o', color='purple')
plt.plot(df_folio['month_dt'], df_folio['equity_folios_crore'], label="Equity Folios", marker='x', color='blue')
plt.title("Folio Count Growth Trend (Jan 2022 - Dec 2025)")
plt.xlabel("Date")
plt.ylabel("Folio Count (in Crores)")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "17_folio_growth.png"), dpi=200)
plt.close()

# ==========================================
# CHART 18: Sector Weight Allocation across Portfolios
# ==========================================
df_sector = df_hold.groupby('sector')['weight_pct'].mean().sort_values(ascending=False).reset_index()
plt.figure(figsize=(10, 6))
plt.pie(df_sector['weight_pct'][:8], labels=df_sector['sector'][:8], autopct='%1.1f%%', startangle=90, 
        colors=sns.color_palette("viridis", 8), wedgeprops=dict(width=0.4))
plt.title("Top 8 Sector Allocation Weight across Equity Portfolios")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "18_sector_allocation.png"), dpi=200)
plt.close()

print("All charts generated and saved inside reports/charts/.")
