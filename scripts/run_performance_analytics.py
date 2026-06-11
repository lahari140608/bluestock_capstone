import os
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use('Agg')  # Headless execution
import matplotlib.pyplot as plt
import seaborn as sns

# Setup paths
PROCESSED_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\processed"
REPORTS_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\reports"
CHARTS_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\reports\charts"
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(CHARTS_DIR, exist_ok=True)

# Set plotting styles
sns.set_theme(style="whitegrid")
plt.rcParams.update({'font.size': 11, 'figure.figsize': (10, 6)})

# Load datasets
df_nav = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_nav.csv"))
df_fund = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_fund_master.csv"))
df_bench = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_benchmark_indices.csv"))

# Parse dates
df_nav['date'] = pd.to_datetime(df_nav['date'])
df_bench['date'] = pd.to_datetime(df_bench['date'])

# ----------------------------------------------------
# 1. Compute Daily Returns & Return Distributions
# ----------------------------------------------------
print("Calculating daily returns...")
df_nav = df_nav.sort_values(by=['amfi_code', 'date']).reset_index(drop=True)
df_nav['daily_return'] = df_nav.groupby('amfi_code')['nav'].pct_change()

# Plot return distribution for a subset of funds to validate normality
plt.figure(figsize=(10, 6))
sample_codes = df_nav['amfi_code'].unique()[:3]
for code in sample_codes:
    returns = df_nav[df_nav['amfi_code'] == code]['daily_return'].dropna()
    sns.kdeplot(returns, fill=True, label=f"Scheme {code}", alpha=0.3)
plt.xlim(-0.04, 0.04)
plt.title("Daily Returns Distribution (Normality Validation)")
plt.xlabel("Daily Return")
plt.ylabel("Density")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "returns_normality_validation.png"), dpi=200)
plt.close()

# ----------------------------------------------------
# 2. Compute CAGR (1yr, 3yr, 5yr / Max Available)
# ----------------------------------------------------
print("Calculating CAGR...")
cagr_records = []
latest_date = df_nav['date'].max()

for code in df_nav['amfi_code'].unique():
    scheme_df = df_nav[df_nav['amfi_code'] == code].sort_values('date')
    if len(scheme_df) < 2:
        continue
        
    nav_latest = scheme_df.iloc[-1]['nav']
    date_latest = scheme_df.iloc[-1]['date']
    
    # 1-Year CAGR
    date_1yr_ago = date_latest - pd.DateOffset(years=1)
    df_1yr = scheme_df[scheme_df['date'] >= date_1yr_ago]
    cagr_1yr = np.nan
    if not df_1yr.empty:
        nav_start_1yr = df_1yr.iloc[0]['nav']
        cagr_1yr = (nav_latest / nav_start_1yr) ** 1.0 - 1.0
        
    # 3-Year CAGR
    date_3yr_ago = date_latest - pd.DateOffset(years=3)
    df_3yr = scheme_df[scheme_df['date'] >= date_3yr_ago]
    cagr_3yr = np.nan
    if len(df_3yr) > 10:
        nav_start_3yr = df_3yr.iloc[0]['nav']
        cagr_3yr = (nav_latest / nav_start_3yr) ** (1.0 / 3.0) - 1.0
        
    # Max Available CAGR (proxy for 5yr since dataset span is ~4.4 years)
    nav_start_max = scheme_df.iloc[0]['nav']
    date_start_max = scheme_df.iloc[0]['date']
    years_diff = (date_latest - date_start_max).days / 365.25
    cagr_max = (nav_latest / nav_start_max) ** (1.0 / years_diff) - 1.0
    
    cagr_records.append({
        'amfi_code': code,
        'cagr_1yr': cagr_1yr,
        'cagr_3yr': cagr_3yr,
        'cagr_max_available': cagr_max,
        'data_span_years': years_diff
    })
    
df_cagr = pd.DataFrame(cagr_records)

# ----------------------------------------------------
# 3. Sharpe and Sortino Ratios
# ----------------------------------------------------
print("Calculating Sharpe and Sortino Ratios...")
ratio_records = []
rf_annual = 0.065  # 6.5% RBI repo rate proxy

for code in df_nav['amfi_code'].unique():
    scheme_df = df_nav[df_nav['amfi_code'] == code].dropna(subset=['daily_return'])
    if scheme_df.empty:
        continue
        
    returns = scheme_df['daily_return']
    mean_return_daily = returns.mean()
    std_return_daily = returns.std()
    
    # Annualize
    rp_annual = mean_return_daily * 252
    std_annual = std_return_daily * np.sqrt(252)
    
    # Sharpe Ratio
    sharpe = np.nan
    if std_annual > 0:
        sharpe = (rp_annual - rf_annual) / std_annual
        
    # Sortino Ratio
    downside_returns = returns[returns < 0]
    sortino = np.nan
    if not downside_returns.empty:
        downside_std_daily = downside_returns.std()
        downside_std_annual = downside_std_daily * np.sqrt(252)
        if downside_std_annual > 0:
            sortino = (rp_annual - rf_annual) / downside_std_annual
            
    ratio_records.append({
        'amfi_code': code,
        'annual_return': rp_annual,
        'annual_volatility': std_annual,
        'sharpe_ratio': sharpe,
        'sortino_ratio': sortino
    })
    
df_ratios = pd.DataFrame(ratio_records)

# ----------------------------------------------------
# 4. Alpha and Beta (Regression against NIFTY100)
# ----------------------------------------------------
print("Calculating Alpha and Beta...")
# Pivot benchmark data to calculate NIFTY100 daily returns
df_bench_pivot = df_bench.pivot(index='date', columns='index_name', values='close_value')
df_bench_returns = df_bench_pivot.pct_change().dropna()

regression_records = []

for code in df_nav['amfi_code'].unique():
    scheme_df = df_nav[df_nav['amfi_code'] == code].dropna(subset=['daily_return'])
    if scheme_df.empty:
        continue
        
    # Merge fund and benchmark returns on date
    df_merged = pd.merge(
        scheme_df[['date', 'daily_return']], 
        df_bench_returns['NIFTY100'].reset_index(), 
        on='date', 
        how='inner'
    ).dropna()
    
    if len(df_merged) < 30:
        continue
        
    y = df_merged['daily_return']
    x = df_merged['NIFTY100']
    
    # scipy.stats.linregress
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
    
    # Annualize Alpha
    alpha_annual = intercept * 252
    beta = slope
    r_squared = r_value ** 2
    
    regression_records.append({
        'amfi_code': code,
        'alpha': alpha_annual,
        'beta': beta,
        'r_squared': r_squared,
        'p_value': p_value,
        'std_err': std_err
    })
    
df_regression = pd.DataFrame(regression_records)
df_regression.to_csv(os.path.join(REPORTS_DIR, "alpha_beta.csv"), index=False)
print("Saved alpha_beta.csv.")

# ----------------------------------------------------
# 5. Maximum Drawdown
# ----------------------------------------------------
print("Calculating Maximum Drawdown...")
drawdown_records = []

for code in df_nav['amfi_code'].unique():
    scheme_df = df_nav[df_nav['amfi_code'] == code].sort_values('date').copy()
    if scheme_df.empty:
        continue
        
    scheme_df['running_max'] = scheme_df['nav'].cummax()
    scheme_df['drawdown'] = (scheme_df['nav'] / scheme_df['running_max']) - 1.0
    
    max_dd = scheme_df['drawdown'].min()
    
    # Find dates
    trough_idx = scheme_df['drawdown'].idxmin()
    trough_date = scheme_df.loc[trough_idx, 'date']
    
    # Find peak before trough
    peak_df = scheme_df.loc[:trough_idx]
    peak_idx = peak_df['nav'].idxmax()
    peak_date = scheme_df.loc[peak_idx, 'date']
    
    drawdown_records.append({
        'amfi_code': code,
        'max_drawdown': max_dd,
        'drawdown_peak_date': peak_date.strftime('%Y-%m-%d'),
        'drawdown_trough_date': trough_date.strftime('%Y-%m-%d')
    })
    
df_drawdowns = pd.DataFrame(drawdown_records)

# ----------------------------------------------------
# 6. Fund Scorecard (0–100)
# ----------------------------------------------------
print("Building Fund Scorecard...")
# Merge all analytics metrics
df_metrics = df_fund[['amfi_code', 'scheme_name', 'fund_house', 'expense_ratio_pct']].copy()
df_metrics = df_metrics.merge(df_cagr[['amfi_code', 'cagr_3yr', 'cagr_max_available']], on='amfi_code', how='left')
df_metrics = df_metrics.merge(df_ratios[['amfi_code', 'sharpe_ratio', 'sortino_ratio']], on='amfi_code', how='left')
df_metrics = df_metrics.merge(df_regression[['amfi_code', 'alpha', 'beta']], on='amfi_code', how='left')
df_metrics = df_metrics.merge(df_drawdowns, on='amfi_code', how='left')

# Drop funds without 3yr return (since 3yr return is required for scorecard)
df_metrics = df_metrics.dropna(subset=['cagr_3yr', 'sharpe_ratio', 'alpha', 'max_drawdown']).reset_index(drop=True)

# Percentile ranks (0-100)
# Note: Max Drawdown is negative, so higher (closer to 0) is better.
# Percentile rank naturally ranks higher values with higher scores, so standard works!
df_metrics['rank_return'] = df_metrics['cagr_3yr'].rank(pct=True) * 100
df_metrics['rank_sharpe'] = df_metrics['sharpe_ratio'].rank(pct=True) * 100
df_metrics['rank_alpha'] = df_metrics['alpha'].rank(pct=True) * 100
# Expense: lower is better, so rank in descending order
df_metrics['rank_expense'] = df_metrics['expense_ratio_pct'].rank(ascending=False, pct=True) * 100
# Max DD: higher (less negative) is better, so standard works
df_metrics['rank_drawdown'] = df_metrics['max_drawdown'].rank(pct=True) * 100

# Compute composite scorecard
df_metrics['score'] = (
    0.30 * df_metrics['rank_return'] +
    0.25 * df_metrics['rank_sharpe'] +
    0.20 * df_metrics['rank_alpha'] +
    0.15 * df_metrics['rank_expense'] +
    0.10 * df_metrics['rank_drawdown']
)

# Sort by score and assign final rank
df_scorecard = df_metrics.sort_values(by='score', ascending=False).reset_index(drop=True)
df_scorecard['final_rank'] = df_scorecard.index + 1

# Select core columns to save
cols_to_save = [
    'final_rank', 'amfi_code', 'scheme_name', 'fund_house', 'score',
    'cagr_3yr', 'sharpe_ratio', 'sortino_ratio', 'alpha', 'beta',
    'max_drawdown', 'expense_ratio_pct', 'drawdown_peak_date', 'drawdown_trough_date'
]
df_scorecard_final = df_scorecard[cols_to_save]
df_scorecard_final.to_csv(os.path.join(REPORTS_DIR, "fund_scorecard.csv"), index=False)
print("Saved fund_scorecard.csv.")

# ----------------------------------------------------
# 7. Benchmark Comparison Chart (Top 5 Funds vs Benchmarks)
# ----------------------------------------------------
print("Generating benchmark comparison chart...")
top_5_funds = df_scorecard_final.head(5)

# Date filter: last 3 years (June 1, 2023 - May 29, 2026)
start_date = pd.to_datetime('2023-06-01')
end_date = pd.to_datetime('2026-05-29')

plt.figure(figsize=(14, 8))

# 1. Plot Top 5 Funds cumulative returns
tracking_error_records = []

for idx, row in top_5_funds.iterrows():
    code = row['amfi_code']
    name = row['scheme_name']
    
    scheme_nav = df_nav[(df_nav['amfi_code'] == code) & (df_nav['date'] >= start_date) & (df_nav['date'] <= end_date)].sort_values('date')
    if scheme_nav.empty:
        continue
        
    # Compute cumulative returns
    nav0 = scheme_nav.iloc[0]['nav']
    scheme_nav['cum_return'] = (scheme_nav['nav'] / nav0) - 1.0
    
    plt.plot(scheme_nav['date'], scheme_nav['cum_return'] * 100, label=name, alpha=0.8)
    
    # Merge returns with benchmarks to compute Tracking Error
    fund_ret = scheme_nav.set_index('date')['daily_return']
    
    # NIFTY50
    m_nifty50 = pd.merge(fund_ret, df_bench_returns['NIFTY50'], left_index=True, right_index=True, how='inner')
    te_nifty50 = (m_nifty50['daily_return'] - m_nifty50['NIFTY50']).std() * np.sqrt(252)
    
    # NIFTY100
    m_nifty100 = pd.merge(fund_ret, df_bench_returns['NIFTY100'], left_index=True, right_index=True, how='inner')
    te_nifty100 = (m_nifty100['daily_return'] - m_nifty100['NIFTY100']).std() * np.sqrt(252)
    
    tracking_error_records.append({
        'amfi_code': code,
        'scheme_name': name,
        'tracking_error_nifty50_pct': te_nifty50 * 100,
        'tracking_error_nifty100_pct': te_nifty100 * 100
    })

# 2. Plot NIFTY50 and NIFTY100 cumulative returns
for bench in ['NIFTY50', 'NIFTY100']:
    bench_df = df_bench[(df_bench['index_name'] == bench) & (df_bench['date'] >= start_date) & (df_bench['date'] <= end_date)].sort_values('date')
    if not bench_df.empty:
        p0 = bench_df.iloc[0]['close_value']
        bench_df['cum_return'] = (bench_df['close_value'] / p0) - 1.0
        plt.plot(bench_df['date'], bench_df['cum_return'] * 100, label=bench, linewidth=2.5, linestyle='--')

plt.title("3-Year Cumulative Returns: Top 5 Funds vs Nifty Benchmarks (2023-2026)")
plt.xlabel("Timeline")
plt.ylabel("Cumulative Return (%)")
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "benchmark_comparison.png"), dpi=200)
plt.close()

# Save Tracking Error table
df_te = pd.DataFrame(tracking_error_records)
df_te.to_csv(os.path.join(REPORTS_DIR, "tracking_error.csv"), index=False)
print("Saved tracking_error.csv and benchmark_comparison.png.")
print("Performance analytics processing completed successfully!")
