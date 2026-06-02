import os
import requests
import pandas as pd

# Define API URL template
API_URL = "https://api.mfapi.in/mf/{}"
DEST_DIR = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\data\raw"

# Schemes to fetch
SCHEMES = {
    "125497": "hdfc_top_100",
    "119551": "sbi_bluechip",
    "120503": "icici_bluechip",
    "118632": "nippon_large_cap",
    "119092": "axis_bluechip",
    "120841": "kotak_bluechip"
}

def fetch_and_save_nav():
    print("="*60)
    print("FETCHING LIVE NAV FROM API (DAY 1 - TASKS 4 & 5)")
    print("="*60)
    
    os.makedirs(DEST_DIR, exist_ok=True)
    
    for code, name in SCHEMES.items():
        url = API_URL.format(code)
        print(f"\nFetching live NAV for {name.replace('_', ' ').title()} (Code: {code})...")
        print(f"GET {url}")
        
        try:
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            # Check if data contains expected keys
            if "data" not in data or "meta" not in data:
                print(f"Error: Unexpected response format for scheme {code}")
                continue
            
            # Extract meta information
            meta = data["meta"]
            nav_data = data["data"]
            
            print(f"Scheme Name: {meta.get('scheme_name')}")
            print(f"Fund House: {meta.get('fund_house')}")
            print(f"Total NAV records: {len(nav_data)}")
            
            # Convert NAV records to DataFrame
            df = pd.DataFrame(nav_data)
            
            # Add metadata columns to the CSV for context
            df["amfi_code"] = code
            df["scheme_name"] = meta.get("scheme_name")
            
            # Save to CSV
            output_file = os.path.join(DEST_DIR, f"{name}_{code}.csv")
            df.to_csv(output_file, index=False)
            print(f"Saved {len(df)} rows to: {output_file}")
            print(df.head(2))
            
        except Exception as e:
            print(f"Error fetching/saving scheme {code}: {e}")
            
    print("\n" + "="*60)
    print("LIVE NAV FETCH COMPLETE")
    print("="*60)

if __name__ == "__main__":
    fetch_and_save_nav()
