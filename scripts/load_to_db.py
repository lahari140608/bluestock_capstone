import os
import sqlite3
import pandas as pd
from sqlalchemy import create_engine

# Define paths
DB_PATH = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\bluestock_mf.db"
SCHEMA_PATH = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\sql\schema.sql"
PROCESSED_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\processed"

def initialize_database():
    print("="*60)
    print("INITIALIZING SQLITE DATABASE")
    print("="*60)
    
    # Read schema SQL
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
        
    # Connect directly to run DLL commands
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executescript(schema_sql)
    conn.commit()
    conn.close()
    print("Database tables created successfully from schema.sql.")

def load_data():
    print("\n" + "="*60)
    print("LOADING CLEANED DATA INTO DATABASE TABLES")
    print("="*60)
    
    # Create SQLAlchemy engine
    engine = create_engine(f"sqlite:///{DB_PATH}")
    
    # 1. Load dim_fund
    print("Loading dim_fund...")
    df_fund = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_fund_master.csv"))
    # Launch date formatting
    df_fund['launch_date'] = pd.to_datetime(df_fund['launch_date']).dt.strftime('%Y-%m-%d')
    df_fund.to_sql('dim_fund', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_fund)} rows into dim_fund.")
    
    # 2. Load fact_nav
    print("\nLoading fact_nav...")
    df_nav = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_nav.csv"))
    df_nav['date'] = pd.to_datetime(df_nav['date']).dt.strftime('%Y-%m-%d')
    
    # Sort and calculate daily returns
    df_nav = df_nav.sort_values(by=['amfi_code', 'date']).reset_index(drop=True)
    df_nav['daily_return'] = df_nav.groupby('amfi_code')['nav'].pct_change()
    
    # Rename columns to match schema
    df_nav = df_nav.rename(columns={'date': 'nav_date'})
    
    # Save to SQL
    df_nav.to_sql('fact_nav', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_nav)} rows into fact_nav. (Daily returns calculated)")
    
    # 3. Load fact_transactions
    print("\nLoading fact_transactions...")
    df_trans = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_transactions.csv"))
    df_trans['transaction_date'] = pd.to_datetime(df_trans['transaction_date']).dt.strftime('%Y-%m-%d')
    # Save to SQL, let SQLite auto-increment transaction_id
    df_trans.to_sql('fact_transactions', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_trans)} rows into fact_transactions.")
    
    # 4. Load fact_performance
    print("\nLoading fact_performance...")
    df_perf = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_performance.csv"))
    df_perf.to_sql('fact_performance', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_perf)} rows into fact_performance.")
    
    # 5. Load fact_aum
    print("\nLoading fact_aum...")
    df_aum = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_aum.csv"))
    df_aum = df_aum.rename(columns={'date': 'aum_date'})
    df_aum.to_sql('fact_aum', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_aum)} rows into fact_aum.")
    
    # 6. Load fact_sip_inflows
    print("\nLoading fact_sip_inflows...")
    df_sip = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_sip_inflows.csv"))
    df_sip.to_sql('fact_sip_inflows', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_sip)} rows into fact_sip_inflows.")
    
    # 7. Load fact_category_inflows
    print("\nLoading fact_category_inflows...")
    df_cat = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_category_inflows.csv"))
    df_cat.to_sql('fact_category_inflows', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_cat)} rows into fact_category_inflows.")
    
    # 8. Load fact_folio_count
    print("\nLoading fact_folio_count...")
    df_folio = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_folio_count.csv"))
    df_folio.to_sql('fact_folio_count', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_folio)} rows into fact_folio_count.")
    
    # 9. Load fact_portfolio_holdings
    print("\nLoading fact_portfolio_holdings...")
    df_hold = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_portfolio_holdings.csv"))
    df_hold['portfolio_date'] = pd.to_datetime(df_hold['portfolio_date']).dt.strftime('%Y-%m-%d')
    df_hold.to_sql('fact_portfolio_holdings', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_hold)} rows into fact_portfolio_holdings.")
    
    # 10. Load fact_benchmark_indices
    print("\nLoading fact_benchmark_indices...")
    df_bench = pd.read_csv(os.path.join(PROCESSED_DIR, "clean_benchmark_indices.csv"))
    df_bench = df_bench.rename(columns={'date': 'index_date'})
    df_bench.to_sql('fact_benchmark_indices', engine, if_exists='append', index=False)
    print(f"Loaded {len(df_bench)} rows into fact_benchmark_indices.")
    
    print("\n" + "="*60)
    print("DATABASE LOADING COMPLETE!")
    print("="*60)

if __name__ == "__main__":
    # If DB already exists, remove it first to start fresh
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Removed existing database at {DB_PATH} for a fresh start.")
    initialize_database()
    load_data()
