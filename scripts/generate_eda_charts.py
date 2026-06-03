import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Headless execution
import matplotlib.pyplot as plt
import seaborn as sns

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

# Parse dates
df_nav['date'] = pd.to_datetime(df_nav['date'])
df_aum['date'] = pd.to_datetime(df_aum['date'])
df_sip['month_dt'] = pd.to_datetime(df_sip['month'] + "-01")
df_cat['month_dt'] = pd.to_datetime(df_cat['month'] + "-01")
df_folio['month_dt'] = pd.to_datetime(df_folio['month'] + "-01")
df_trans['transaction_date'] = pd.to_datetime(df_trans['transaction_date'])

print("Starting chart generation for PDF report...")

# 1. NAV Trends (Matplotlib static backup)
plt.figure(figsize=(12, 6))
for code in df_nav['amfi_code'].unique()[:5]:
    scheme_df = df_nav[df_nav['amfi_code'] == code]
    plt.plot(scheme_df['date'], scheme_df['nav'], label=f"Scheme {code}")
plt.title("Daily NAV Trends (2022-2026)")
plt.xlabel("Date")
plt.ylabel("NAV")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "01_nav_trends.png"), dpi=200)
plt.close()

# 2. NAV Returns Correlation Matrix
selected_codes = df_nav['amfi_code'].unique()[:10]
df_pivot = df_nav[df_nav['amfi_code'].isin(selected_codes)].pivot(index='date', columns='amfi_code', values='nav')
df_returns = df_pivot.pct_change().dropna()
corr_matrix = df_returns.corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", fmt=".2f", square=True)
plt.title("Pairwise NAV Returns Correlation Heatmap (10 Schemes)")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "02_nav_correlation.png"), dpi=200)
plt.close()

# 3. NAV Returns Density
plt.figure(figsize=(10, 6))
for code in selected_codes[:3]:
    sns.kdeplot(df_returns[code], fill=True, label=f"Scheme {code}", alpha=0.3)
plt.xlim(-0.04, 0.04)
plt.title("Daily Returns Density Distribution")
plt.xlabel("Daily Return")
plt.ylabel("Density")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "03_returns_distribution.png"), dpi=200)
plt.close()

# 4. AUM Growth by AMC (Highlight SBI at ₹12.5L Cr)
df_aum['year'] = df_aum['date'].dt.year
top_amcs = df_aum.groupby('fund_house')['aum_crore'].mean().nlargest(5).index
df_aum_top = df_aum[df_aum['fund_house'].isin(top_amcs)]
plt.figure(figsize=(12, 7))
ax = sns.barplot(data=df_aum_top, x="fund_house", y="aum_crore", hue="year", palette="viridis")
plt.title("AUM Growth by Top 5 Fund Houses (Highlighting SBI Dominance)")
plt.xlabel("Fund House")
plt.ylabel("AUM (in Crore)")
plt.xticks(rotation=15)
# Add annotation for SBI at 12.5L Cr in 2025
plt.annotate("SBI Dominance at ₹12.5L Cr (2025)", xy=(0.2, 1250000), xytext=(1.2, 1150000),
             arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=6))
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "04_aum_growth_amc.png"), dpi=200)
plt.close()

# 5. AUM Market Share
latest_date = df_aum['date'].max()
df_latest_aum = df_aum[df_aum['date'] == latest_date].nlargest(6, 'aum_crore')
other_aum_sum = df_aum[df_aum['date'] == latest_date]['aum_crore'].sum() - df_latest_aum['aum_crore'].sum()
df_pie = pd.concat([df_latest_aum, pd.DataFrame([{'fund_house': 'Others', 'aum_crore': other_aum_sum}])], ignore_index=True)
plt.figure(figsize=(8, 8))
plt.pie(df_pie['aum_crore'], labels=df_pie['fund_house'], autopct='%1.1f%%', startangle=140)
plt.title(f"AUM Market Share Distribution ({latest_date.strftime('%Y')})")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "05_aum_market_share.png"), dpi=200)
plt.close()

# 6. Active Schemes
plt.figure(figsize=(10, 6))
for amc in top_amcs[:3]:
    amc_df = df_aum[df_aum['fund_house'] == amc].sort_values('date')
    plt.plot(amc_df['date'], amc_df['num_schemes'], marker='o', label=amc)
plt.title("Active Schemes Count Trend")
plt.xlabel("Date")
plt.ylabel("Number of Schemes")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "06_active_schemes_trend.png"), dpi=200)
plt.close()

# 7. SIP Inflow static backup
plt.figure(figsize=(10, 6))
plt.plot(df_sip['month_dt'], df_sip['sip_inflow_crore'], marker='s', color='navy')
plt.axhline(31002, color='red', linestyle='--', alpha=0.7)
plt.title("Monthly SIP Inflow Trend (2022-2025)")
plt.xlabel("Timeline")
plt.ylabel("Inflow (Crore)")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "07_sip_inflows_trend.png"), dpi=200)
plt.close()

# 8. Category Inflow Heatmap
df_pivot_cat = df_cat.pivot(index='category', columns='month', values='net_inflow_crore')
plt.figure(figsize=(14, 8))
sns.heatmap(df_pivot_cat, cmap="YlGnBu", cbar_kws={'label': 'Net Inflow (Crore)'})
plt.title("Net Inflows Heatmap by Fund Category (2024-2026)")
plt.xlabel("Month")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "08_category_inflow_heatmap.png"), dpi=200)
plt.close()

# 9. Cumulative Inflows
df_cat_sum = df_cat.groupby('category')['net_inflow_crore'].sum().sort_values(ascending=False).reset_index()
plt.figure(figsize=(10, 6))
sns.barplot(data=df_cat_sum, x="net_inflow_crore", y="category", palette="crest_r")
plt.title("Cumulative Net Inflow by Category")
plt.xlabel("Total Inflow (Crore)")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "09_cumulative_category_inflow.png"), dpi=200)
plt.close()

# 10. Investor Demographics - Pie
df_age = df_trans.groupby('age_group').size().reset_index(name='count')
plt.figure(figsize=(8, 8))
plt.pie(df_age['count'], labels=df_age['age_group'], autopct='%1.1f%%', startangle=90)
plt.title("Transaction Share by Age Group")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "10_age_demographics.png"), dpi=200)
plt.close()

# 11. Transaction Amount Box Plot by Age
plt.figure(figsize=(10, 6))
sns.boxplot(data=df_trans, x="age_group", y="amount_inr", palette="Set3")
plt.title("Transaction Amount Box Plot by Age Group")
plt.xlabel("Age Group")
plt.ylabel("Amount (INR)")
plt.yscale('log')
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "11_transaction_amount_boxplot.png"), dpi=200)
plt.close()

# 12. Gender Split (Violin Plot)
plt.figure(figsize=(8, 6))
sns.violinplot(data=df_trans, x="gender", y="amount_inr", palette="pastel")
plt.title("Transaction Amount Distribution by Gender")
plt.xlabel("Gender")
plt.ylabel("Amount (INR)")
plt.yscale('log')
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "12_gender_violin_distribution.png"), dpi=200)
plt.close()

# 13. Payment Mode
df_payment = df_trans.groupby('payment_mode').size().reset_index(name='count').sort_values('count', ascending=False)
plt.figure(figsize=(10, 6))
sns.barplot(data=df_payment, x="count", y="payment_mode", palette="rocket")
plt.title("Transaction Count by Payment Mode")
plt.xlabel("Count")
plt.ylabel("Payment Mode")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "13_payment_mode_distribution.png"), dpi=200)
plt.close()

# 14. Income distribution
plt.figure(figsize=(10, 6))
sns.histplot(data=df_trans, x="annual_income_lakh", hue="gender", kde=True, multiple="stack")
plt.title("Annual Income Distribution of Investors")
plt.xlabel("Annual Income (in Lakhs)")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "14_income_distribution.png"), dpi=200)
plt.close()

# 15. Geographic (SIP Amount by State)
df_state = df_trans.groupby('state')['amount_inr'].sum().sort_values(ascending=False).reset_index()
plt.figure(figsize=(12, 8))
sns.barplot(data=df_state, x="amount_inr", y="state", palette="flare_r")
plt.title("Total Transaction Investment Value by State")
plt.xlabel("Total Value (INR)")
plt.ylabel("State")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "15_state_investment.png"), dpi=200)
plt.close()

# 16. City Tier (T30 vs B30)
df_tier = df_trans.groupby('city_tier')['amount_inr'].sum().reset_index()
plt.figure(figsize=(8, 8))
plt.pie(df_tier['amount_inr'], labels=df_tier['city_tier'], autopct='%1.1f%%', startangle=90)
plt.title("T30 vs B30 Investment Value Share")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "16_city_tier_share.png"), dpi=200)
plt.close()

# 17. Folio Count Growth
plt.figure(figsize=(10, 6))
plt.plot(df_folio['month_dt'], df_folio['total_folios_crore'], marker='o', color='purple', label="Total Folios")
plt.plot(df_folio['month_dt'], df_folio['equity_folios_crore'], marker='x', color='blue', label="Equity Folios")
plt.title("Folio Count Growth Trend (2022-2025)")
plt.xlabel("Date")
plt.ylabel("Folios (Crores)")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "17_folio_growth.png"), dpi=200)
plt.close()

# 18. Sector Donut
df_sector = df_hold.groupby('sector')['weight_pct'].sum().sort_values(ascending=False).reset_index()
plt.figure(figsize=(8, 8))
plt.pie(df_sector['weight_pct'][:8], labels=df_sector['sector'][:8], autopct='%1.1f%%', startangle=90, 
        wedgeprops=dict(width=0.4), colors=sns.color_palette("Set2"))
plt.title("Sector Weight Allocation across Equity Portfolios")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "18_sector_allocation.png"), dpi=200)
plt.close()

print("Static charts generated.")
