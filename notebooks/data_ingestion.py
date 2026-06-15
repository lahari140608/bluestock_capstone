import os
import pandas as pd

# Define raw data directory
RAW_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\raw"

# List of files in data/raw/
FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv"
]

def ingest_data():
    print("="*60)
    print("STARTING DATA INGESTION (DAY 1 - TASK 3)")
    print("="*60)
    
    for filename in FILES:
        file_path = os.path.join(RAW_DIR, filename)
        
        # Check if file exists
        if not os.path.exists(file_path):
            print(f"Warning: File {file_path} does not exist!")
            continue
            
        print(f"\nProcessing: {filename}")
        
        # Load using pandas
        try:
            df = pd.read_csv(file_path)
            
            # Print details
            print("-" * 40)
            print(f"Dataset: {filename}")
            print(f"Shape: {df.shape} (Rows: {df.shape[0]}, Columns: {df.shape[1]})")
            print("\nData Types:")
            print(df.dtypes)
            print("\nHead (First 5 Rows):")
            print(df.head(5))
            print("-" * 40)
            
        except Exception as e:
            print(f"Error loading {filename}: {e}")
            
    print("\n" + "="*60)
    print("DATA INGESTION COMPLETE")
    print("="*60)

if __name__ == "__main__":
    ingest_data()

