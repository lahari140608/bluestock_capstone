import os
import pandas as pd
import numpy as np

# Define directories
RAW_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\raw"
PROCESSED_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\processed"

# Ensure processed directory exists
os.makedirs(PROCESSED_DIR, exist_ok=True)

def clean_nav_history():
    print("\n--- Cleaning nav_history.csv ---")
    file_path = os.path.join(RAW_DIR, "02_nav_history.csv")
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
        
    df = pd.read_csv(file_path)
    
    # 1. Parse dates to datetime
    df['date'] = pd.to_datetime(df['date'])
    
    # 2. Sort by amfi_code and date
    df = df.sort_values(by=['amfi_code', 'date']).reset_index(drop=True)
    
    # 3. Remove duplicates
    original_len = len(df)
    df = df.drop_duplicates(subset=['amfi_code', 'date'])
    print(f"Removed {original_len - len(df)} duplicate rows.")
    
    # 4. Validate NAV > 0
    invalid_nav = df[df['nav'] <= 0]
    if not invalid_nav.empty:
        print(f"Warning: Found {len(invalid_nav)} rows with NAV <= 0. Dropping them.")
        df = df[df['nav'] > 0]
        
    # 5. Forward fill missing NAV (holidays) group by amfi_code
    # Reindex to all unique dates across the dataset to make sure every scheme has a entry
    all_dates = df['date'].unique()
    all_codes = df['amfi_code'].unique()
    
    # Create complete multi-index
    mux = pd.MultiIndex.from_product([all_codes, all_dates], names=['amfi_code', 'date'])
    df = df.set_index(['amfi_code', 'date']).reindex(mux).reset_index()
    
    # Sort and forward-fill NAV group by amfi_code
    df = df.sort_values(by=['amfi_code', 'date']).reset_index(drop=True)
    df['nav'] = df.groupby('amfi_code')['nav'].ffill()
    
    # Validate final shape
    print(f"Cleaned NAV Shape: {df.shape} (Rows: {df.shape[0]}, Columns: {df.shape[1]})")
    
    # Save output
    output_path = os.path.join(PROCESSED_DIR, "clean_nav.csv")
    df.to_csv(output_path, index=False)
    print(f"Saved cleaned NAV to {output_path}")

def clean_investor_transactions():
    print("\n--- Cleaning investor_transactions.csv ---")
    file_path = os.path.join(RAW_DIR, "08_investor_transactions.csv")
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
        
    df = pd.read_csv(file_path)
    
    # 1. Standardise transaction_type
    df['transaction_type'] = df['transaction_type'].str.strip().str.title()
    # Ensure they map to SIP/Lumpsum/Redemption
    type_map = {
        'Sip': 'SIP',
        'Lumpsum': 'Lumpsum',
        'Redemption': 'Redemption'
    }
    df['transaction_type'] = df['transaction_type'].map(type_map).fillna(df['transaction_type'])
    
    # 2. Validate amount_inr > 0
    invalid_amount = df[df['amount_inr'] <= 0]
    if not invalid_amount.empty:
        print(f"Warning: Found {len(invalid_amount)} rows with amount <= 0. Dropping them.")
        df = df[df['amount_inr'] > 0]
        
    # 3. Check KYC status values (Verified/Pending)
    df['kyc_status'] = df['kyc_status'].str.strip().str.title()
    # If anything else, make it "Pending" or validate
    valid_kyc = ['Verified', 'Pending']
    invalid_kyc = df[~df['kyc_status'].isin(valid_kyc)]
    if not invalid_kyc.empty:
        print(f"Warning: Found {len(invalid_kyc)} rows with invalid KYC status. Setting to Pending.")
        df.loc[~df['kyc_status'].isin(valid_kyc), 'kyc_status'] = 'Pending'
        
    # 4. Fix date formats
    df['transaction_date'] = pd.to_datetime(df['transaction_date']).dt.strftime('%Y-%m-%d')
    
    # Save output
    output_path = os.path.join(PROCESSED_DIR, "clean_transactions.csv")
    df.to_csv(output_path, index=False)
    print(f"Saved cleaned transactions to {output_path}")

def clean_scheme_performance():
    print("\n--- Cleaning scheme_performance.csv ---")
    file_path = os.path.join(RAW_DIR, "07_scheme_performance.csv")
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
        
    df = pd.read_csv(file_path)
    
    # 1. Validate return values are numeric
    for col in ['return_1yr_pct', 'return_3yr_pct', 'return_5yr_pct']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        
    # 2. Flag negative Sharpe ratios
    df['is_sharpe_negative'] = (df['sharpe_ratio'] < 0).astype(int)
    
    # 3. Check expense_ratio range (0.1% – 2.5%)
    # Out of range values can be capped or logged
    out_of_range = df[(df['expense_ratio_pct'] < 0.1) | (df['expense_ratio_pct'] > 2.5)]
    if not out_of_range.empty:
        print(f"Warning: Found {len(out_of_range)} rows with expense ratio outside [0.1%, 2.5%]. Capping values.")
        df['expense_ratio_pct'] = df['expense_ratio_pct'].clip(0.1, 2.5)
        
    # Save output
    output_path = os.path.join(PROCESSED_DIR, "clean_performance.csv")
    df.to_csv(output_path, index=False)
    print(f"Saved cleaned performance to {output_path}")

def clean_remaining_files():
    print("\n--- Processing remaining files ---")
    remaining = {
        "01_fund_master.csv": "clean_fund_master.csv",
        "03_aum_by_fund_house.csv": "clean_aum.csv",
        "04_monthly_sip_inflows.csv": "clean_sip_inflows.csv",
        "05_category_inflows.csv": "clean_category_inflows.csv",
        "06_industry_folio_count.csv": "clean_folio_count.csv",
        "09_portfolio_holdings.csv": "clean_portfolio_holdings.csv",
        "10_benchmark_indices.csv": "clean_benchmark_indices.csv"
    }
    
    for src, dest in remaining.items():
        src_path = os.path.join(RAW_DIR, src)
        dest_path = os.path.join(PROCESSED_DIR, dest)
        if not os.path.exists(src_path):
            print(f"Warning: Source file {src} not found.")
            continue
            
        df = pd.read_csv(src_path)
        
        # Apply minor standard clean (strip string columns, remove duplicate rows, format dates if present)
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.strip()
                
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
        elif 'month' in df.columns:
            # Enforce format YYYY-MM
            df['month'] = pd.to_datetime(df['month']).dt.strftime('%Y-%m')
        elif 'portfolio_date' in df.columns:
            df['portfolio_date'] = pd.to_datetime(df['portfolio_date']).dt.strftime('%Y-%m-%d')
            
        df.to_csv(dest_path, index=False)
        print(f"Saved {dest} successfully.")

def run_pipeline():
    clean_nav_history()
    clean_investor_transactions()
    clean_scheme_performance()
    clean_remaining_files()
    print("\n" + "="*60)
    print("ALL DATASETS CLEANED AND SAVED TO DATA/PROCESSED/")
    print("="*60)

if __name__ == "__main__":
    run_pipeline()
