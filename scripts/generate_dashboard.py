import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Headless execution
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.gridspec as gridspec

# Setup paths
PROCESSED_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\processed"
REPORTS_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\reports"
CHARTS_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\reports\charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# Colors
BG_COLOR = "#0A192F"      # Premium dark blue background
TEXT_COLOR = "#E2E8F0"    # Soft white for text
GRID_COLOR = "#172A45"    # Dark grid line
ACCENT_BLUE = "#00B4D8"   # Bright cyan
ACCENT_GOLD = "#F77F00"   # Warm gold
ACCENT_PURPLE = "#9d4edd" # Violet

# Apply custom dark theme styles
plt.rcParams.update({
    'figure.facecolor': BG_COLOR,
    'axes.facecolor': BG_COLOR,
    'text.color': TEXT_COLOR,
    'axes.labelcolor': TEXT_COLOR,
    'xtick.color': TEXT_COLOR,
    'ytick.color': TEXT_COLOR,
    'grid.color': GRID_COLOR,
    'font.size': 10,
    'axes.titlesize': 12,
    'figure.titlesize': 16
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
df_scorecard = pd.read_csv(os.path.join(REPORTS_DIR, "fund_scorecard.csv"))
df_fund = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_fund_master.csv"))
df_bench = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_benchmark_indices.csv"))
df_bench['date'] = pd.to_datetime(df_bench['date'])

# Parse dates and compute daily returns
df_nav['date'] = pd.to_datetime(df_nav['date'])
df_nav = df_nav.sort_values(by=['amfi_code', 'date']).reset_index(drop=True)
df_nav['daily_return'] = df_nav.groupby('amfi_code')['nav'].pct_change()

df_aum['date'] = pd.to_datetime(df_aum['date'])
df_sip['month_dt'] = pd.to_datetime(df_sip['month'] + "-01")
df_cat['month_dt'] = pd.to_datetime(df_cat['month'] + "-01")
df_folio['month_dt'] = pd.to_datetime(df_folio['month'] + "-01")
df_trans['transaction_date'] = pd.to_datetime(df_trans['transaction_date'])

# Compute annualized volatility from NAV history
df_vol = df_nav.groupby('amfi_code')['daily_return'].std().reset_index()
df_vol['annual_volatility'] = df_vol['daily_return'] * np.sqrt(252) * 100  # In percentage
df_vol = df_vol.drop(columns=['daily_return'])

pdf_pages = PdfPages(os.path.join(REPORTS_DIR, "Dashboard.pdf"))

# ----------------------------------------------------
# PAGE 1: Industry Overview
# ----------------------------------------------------
print("Generating Page 1: Industry Overview...")
fig = plt.figure(figsize=(15, 10))
fig.suptitle("BLUESTOCK MUTUAL FUND ANALYTICS - INDUSTRY OVERVIEW", fontsize=16, color=ACCENT_BLUE, fontweight='bold')

# Grid definition
gs = gridspec.GridSpec(3, 4, figure=fig, height_ratios=[0.2, 0.4, 0.4])

# KPI Cards
kpis = [
    ("Total AUM", "₹81L Cr", "Industry Asset Size"),
    ("SIP Inflows", "₹31K Cr", "Dec 2025 Milestone"),
    ("Active Folios", "26.12 Cr", "Retail Accounts"),
    ("Total Schemes", "1,908", "Across all AMCs")
]

for col_idx, (title, val, desc) in enumerate(kpis):
    ax = fig.add_subplot(gs[0, col_idx])
    ax.axis('off')
    # Draw simple background box
    rect = plt.Rectangle((0, 0), 1, 1, facecolor="#112233", edgecolor=ACCENT_BLUE, linewidth=1.5, transform=ax.transAxes)
    ax.add_patch(rect)
    ax.text(0.5, 0.7, title, color=TEXT_COLOR, fontsize=10, ha='center', va='center', transform=ax.transAxes)
    ax.text(0.5, 0.4, val, color=ACCENT_GOLD, fontsize=18, fontweight='bold', ha='center', va='center', transform=ax.transAxes)
    ax.text(0.5, 0.15, desc, color="#8892B0", fontsize=8, ha='center', va='center', transform=ax.transAxes)

# Line Chart: Industry AUM Trend
ax_line = fig.add_subplot(gs[1, :])
df_aum_grouped = df_aum.groupby('date')['aum_crore'].sum().reset_index()
ax_line.plot(df_aum_grouped['date'], df_aum_grouped['aum_crore'] / 100000, color=ACCENT_BLUE, linewidth=2.5, marker='o')
ax_line.set_title("Industry AUM Growth Trend (2022-2025)", color=ACCENT_BLUE, fontweight='bold')
ax_line.set_ylabel("AUM (in Lakh Crore)")
ax_line.grid(True, linestyle='--', alpha=0.3)

# Bar Chart: AUM by AMC
ax_bar = fig.add_subplot(gs[2, :])
latest_date = df_aum['date'].max()
df_latest_aum = df_aum[df_aum['date'] == latest_date].nlargest(10, 'aum_crore')
sns.barplot(data=df_latest_aum, x="fund_house", y="aum_crore", ax=ax_bar, palette="viridis", hue="fund_house", legend=False)
ax_bar.set_title(f"Top 10 Asset Management Companies by AUM (As of {latest_date.strftime('%b %Y')})", color=ACCENT_BLUE, fontweight='bold')
ax_bar.set_xlabel("Asset Management Company")
ax_bar.set_ylabel("AUM (in Crore)")
# Safe set_xticklabels by specifying positions
ax_bar.set_xticks(range(len(df_latest_aum)))
ax_bar.set_xticklabels(df_latest_aum['fund_house'], rotation=15, ha='right')

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "dashboard_page1.png"), dpi=200)
pdf_pages.savefig(fig)
plt.close()

# ----------------------------------------------------
# PAGE 2: Fund Performance
# ----------------------------------------------------
print("Generating Page 2: Fund Performance...")
fig = plt.figure(figsize=(15, 10))
fig.suptitle("BLUESTOCK MUTUAL FUND ANALYTICS - FUND PERFORMANCE", fontsize=16, color=ACCENT_BLUE, fontweight='bold')

gs = gridspec.GridSpec(2, 2, figure=fig, height_ratios=[0.5, 0.5])

# Scatter plot: Return vs Risk (Bubble Size = AUM)
ax_scatter = fig.add_subplot(gs[0, 0])
# Merge performance data with calculated volatility
df_bubble = df_perf.merge(df_vol, on='amfi_code', how='inner')
sns.scatterplot(
    data=df_bubble, 
    x="return_3yr_pct", 
    y="annual_volatility", 
    size="aum_crore", 
    sizes=(50, 1000), 
    alpha=0.7, 
    color=ACCENT_BLUE, 
    ax=ax_scatter,
    legend=False
)
ax_scatter.set_title("Return vs Volatility Risk (Bubble Size = AUM)", color=ACCENT_BLUE, fontweight='bold')
ax_scatter.set_xlabel("3-Year Annualized Return (%)")
ax_scatter.set_ylabel("Annualized Volatility (%)")

# Scorecard Table
ax_table = fig.add_subplot(gs[0, 1])
ax_table.axis('off')
ax_table.set_title("Top 10 Ranked Funds - Scorecard Summary", color=ACCENT_BLUE, fontweight='bold')
table_data = df_scorecard[['final_rank', 'scheme_name', 'score', 'sharpe_ratio', 'max_drawdown']].head(10).copy()
table_data['score'] = table_data['score'].round(1)
table_data['sharpe_ratio'] = table_data['sharpe_ratio'].round(2)
table_data['max_drawdown'] = (table_data['max_drawdown'] * 100).round(1).astype(str) + "%"
table_data['scheme_name'] = table_data['scheme_name'].str.slice(0, 30) + "..."

# Draw table
table = ax_table.table(
    cellText=table_data.values, 
    colLabels=["Rank", "Scheme Name", "Score", "Sharpe", "Max DD"], 
    loc='center',
    cellLoc='center'
)
table.auto_set_font_size(False)
table.set_fontsize(8)
table.scale(1, 1.3)
# Set colors for table
for k, cell in table.get_celld().items():
    cell.set_facecolor("#0F2042" if k[0] == 0 else BG_COLOR)
    cell.set_text_props(color=TEXT_COLOR)

# Line Chart: Top 3 Funds NAV
ax_nav = fig.add_subplot(gs[1, :])
for code in df_scorecard['amfi_code'].head(3):
    scheme_nav = df_nav[df_nav['amfi_code'] == code].sort_values('date')
    nav0 = scheme_nav.iloc[0]['nav']
    scheme_name_text = df_fund[df_fund['amfi_code'] == code].iloc[0]['scheme_name']
    ax_nav.plot(scheme_nav['date'], (scheme_nav['nav'] / nav0 - 1) * 100, label=scheme_name_text[:30])
ax_nav.set_title("Historical Performance (Relative NAV Growth %)", color=ACCENT_BLUE, fontweight='bold')
ax_nav.set_ylabel("Growth (%)")
ax_nav.legend(loc="upper left")
ax_nav.grid(True, linestyle='--', alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "dashboard_page2.png"), dpi=200)
pdf_pages.savefig(fig)
plt.close()

# ----------------------------------------------------
# PAGE 3: Investor Analytics
# ----------------------------------------------------
print("Generating Page 3: Investor Analytics...")
fig = plt.figure(figsize=(15, 10))
fig.suptitle("BLUESTOCK MUTUAL FUND ANALYTICS - INVESTOR ANALYTICS", fontsize=16, color=ACCENT_BLUE, fontweight='bold')

gs = gridspec.GridSpec(2, 2, figure=fig)

# Bar chart: transaction amount by state
ax_state = fig.add_subplot(gs[0, 0])
df_state = df_trans.groupby('state')['amount_inr'].sum().sort_values(ascending=False).reset_index().head(10)
sns.barplot(data=df_state, x="amount_inr", y="state", ax=ax_state, palette="flare_r", hue="state", legend=False)
ax_state.set_title("Top 10 States by Transaction Amount", color=ACCENT_BLUE, fontweight='bold')
ax_state.set_xlabel("Total Amount (INR)")

# Donut: Transaction type split
ax_donut = fig.add_subplot(gs[0, 1])
df_type = df_trans.groupby('transaction_type').size().reset_index(name='count')
ax_donut.pie(df_type['count'], labels=df_type['transaction_type'], autopct='%1.1f%%', startangle=90, \
             wedgeprops=dict(width=0.4), colors=['#f72585', '#7209b7', '#4361ee'])
ax_donut.set_title("Transaction Value Split (Donut)", color=ACCENT_BLUE, fontweight='bold')

# Bar: age group vs avg SIP amount
ax_age = fig.add_subplot(gs[1, 0])
df_sip_only = df_trans[df_trans['transaction_type'] == 'SIP']
df_age_avg = df_sip_only.groupby('age_group')['amount_inr'].mean().reset_index()
sns.barplot(data=df_age_avg, x="age_group", y="amount_inr", ax=ax_age, palette="crest", hue="age_group", legend=False)
ax_age.set_title("Average SIP Amount by Age Group", color=ACCENT_BLUE, fontweight='bold')
ax_age.set_xlabel("Age Group")
ax_age.set_ylabel("Average Amount (INR)")

# Monthly transaction volume line
ax_vol = fig.add_subplot(gs[1, 1])
df_trans['month'] = df_trans['transaction_date'].dt.strftime('%Y-%m')
df_vol = df_trans.groupby('month').size().reset_index(name='count')
ax_vol.plot(df_vol['month'], df_vol['count'], color=ACCENT_GOLD, linewidth=2, marker='o')
ax_vol.set_title("Monthly Transaction Volume", color=ACCENT_BLUE, fontweight='bold')
ax_vol.set_xlabel("Month")
ax_vol.set_ylabel("Volume (Counts)")
ax_vol.set_xticks(range(len(df_vol)))
ax_vol.set_xticklabels(df_vol['month'], rotation=30, ha='right')
ax_vol.grid(True, linestyle='--', alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "dashboard_page3.png"), dpi=200)
pdf_pages.savefig(fig)
plt.close()

# ----------------------------------------------------
# PAGE 4: SIP & Market Trends
# ----------------------------------------------------
print("Generating Page 4: SIP & Market Trends...")
fig = plt.figure(figsize=(15, 10))
fig.suptitle("BLUESTOCK MUTUAL FUND ANALYTICS - SIP & MARKET TRENDS", fontsize=16, color=ACCENT_BLUE, fontweight='bold')

gs = gridspec.GridSpec(2, 2, figure=fig)

# Dual-axis: SIP Inflow + Nifty 50
ax_dual = fig.add_subplot(gs[0, :])
ax_nifty = ax_dual.twinx()

# Filter benchmark for NIFTY50
df_nifty = df_bench[df_bench['index_name'] == 'NIFTY50'].groupby(df_bench['date'].dt.strftime('%Y-%m'))['close_value'].mean().reset_index()
df_nifty['month_dt'] = pd.to_datetime(df_nifty['date'] + "-01")

# Clean dates/alignments
df_sip_aligned = df_sip[df_sip['month_dt'] >= '2022-01-01'].sort_values('month_dt')
df_nifty_aligned = df_nifty[df_nifty['month_dt'] >= '2022-01-01'].sort_values('month_dt')
merged_trends = pd.merge(df_sip_aligned, df_nifty_aligned, on='month_dt', how='inner')

# Plot
ax_dual.bar(merged_trends['month_dt'], merged_trends['sip_inflow_crore'], color="#1E3D59", width=20, label="SIP Inflow")
ax_nifty.plot(merged_trends['month_dt'], merged_trends['close_value'], color=ACCENT_GOLD, linewidth=2.5, label="Nifty 50 Close")

ax_dual.set_title("SIP Monthly Inflow vs Nifty 50 Index (2022-2025)", color=ACCENT_BLUE, fontweight='bold')
ax_dual.set_xlabel("Timeline")
ax_dual.set_ylabel("SIP Inflow (in Crore)", color=TEXT_COLOR)
ax_nifty.set_ylabel("Nifty 50 Index Close", color=ACCENT_GOLD)
ax_dual.grid(True, linestyle='--', alpha=0.1)

# Category inflow heatmap
ax_heat = fig.add_subplot(gs[1, 0])
df_pivot_cat_page4 = df_cat.pivot(index='category', columns='month', values='net_inflow_crore')
sns.heatmap(df_pivot_cat_page4, cmap="YlGnBu", ax=ax_heat, cbar=False)
ax_heat.set_title("Category Net Inflows Heatmap", color=ACCENT_BLUE, fontweight='bold')

# Top 5 categories by net inflow FY25 (April 2024 - March 2025)
ax_top5 = fig.add_subplot(gs[1, 1])
df_fy25 = df_cat[(df_cat['month_dt'] >= '2024-04-01') & (df_cat['month_dt'] <= '2025-03-31')]
df_top5_cat = df_fy25.groupby('category')['net_inflow_crore'].sum().nlargest(5).reset_index()
sns.barplot(data=df_top5_cat, x="net_inflow_crore", y="category", ax=ax_top5, palette="crest", hue="category", legend=False)
ax_top5.set_title("Top 5 Categories by Net Inflow (FY25)", color=ACCENT_BLUE, fontweight='bold')
ax_top5.set_xlabel("Total Net Inflow (Crore)")

plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "dashboard_page4.png"), dpi=200)
pdf_pages.savefig(fig)
plt.close()

# Close PDF
pdf_pages.close()
print("Dashboard PDF and screenshots generated successfully!")
