import nbformat as nbf
import os
import subprocess

def create_and_run_notebook():
    print("="*60)
    print("CREATING AND EXECUTING JUPYTER NOTEBOOK")
    print("="*60)
    
    nb = nbf.v4.new_notebook()
    
    # Cells content list
    cells = []
    
    # Cell 1: Markdown Title
    cells.append(nbf.v4.new_markdown_cell(
        "# Mutual Fund Analytics - Fund Master EDA & Data Quality Report\n"
        "This notebook covers the exploratory data analysis (EDA) of the Fund Master dataset and performs AMFI code validation against the NAV History dataset (Day 1, Tasks 6 & 7)."
    ))
    
    # Cell 2: Code Import and Loading
    cells.append(nbf.v4.new_code_cell(
        "import pandas as pd\n"
        "import numpy as np\n"
        "\n"
        "# Define file paths\n"
        "master_path = '../data/raw/01_fund_master.csv'\n"
        "nav_path = '../data/raw/02_nav_history.csv'\n"
        "\n"
        "# Load data\n"
        "fund_master = pd.read_csv(master_path)\n"
        "nav_history = pd.read_csv(nav_path)\n"
        "\n"
        "print(f'Fund Master Shape: {fund_master.shape}')\n"
        "print(f'NAV History Shape: {nav_history.shape}')"
    ))
    
    # Cell 3: Markdown Section header
    cells.append(nbf.v4.new_markdown_cell(
        "## Part 1: Understand Fund Master (Unique Houses, Categories, Risk Grades)"
    ))
    
    # Cell 4: Code Unique values
    cells.append(nbf.v4.new_code_cell(
        "print('=== Unique Fund Houses ===')\n"
        "print(fund_master['fund_house'].unique())\n"
        "print(f'Total Fund Houses: {fund_master[\"fund_house\"].nunique()}')\n"
        "\n"
        "print('\\n=== Unique Categories ===')\n"
        "print(fund_master['category'].unique())\n"
        "print(f'Total Categories: {fund_master[\"category\"].nunique()}')\n"
        "\n"
        "print('\\n=== Unique Sub-Categories ===')\n"
        "print(fund_master['sub_category'].unique())\n"
        "print(f'Total Sub-Categories: {fund_master[\"sub_category\"].nunique()}')\n"
        "\n"
        "print('\\n=== Unique Risk Categories ===')\n"
        "print(fund_master['risk_category'].unique())\n"
        "print(f'Total Risk Categories: {fund_master[\"risk_category\"].nunique()}')"
    ))
    
    # Cell 5: Markdown Section header
    cells.append(nbf.v4.new_markdown_cell(
        "## Part 2: Validate AMFI Codes"
    ))
    
    # Cell 6: Code Validation
    cells.append(nbf.v4.new_code_cell(
        "master_codes = set(fund_master['amfi_code'].unique())\n"
        "nav_codes = set(nav_history['amfi_code'].unique())\n"
        "\n"
        "print(f'Number of unique AMFI codes in Fund Master: {len(master_codes)}')\n"
        "print(f'Number of unique AMFI codes in NAV History: {len(nav_codes)}')\n"
        "\n"
        "# Perform checks\n"
        "codes_only_in_master = master_codes - nav_codes\n"
        "codes_only_in_nav = nav_codes - master_codes\n"
        "intersection_codes = master_codes.intersection(nav_codes)\n"
        "\n"
        "print(f'\\nCodes in Fund Master but missing in NAV History: {codes_only_in_master}')\n"
        "print(f'Codes in NAV History but missing in Fund Master: {codes_only_in_nav}')\n"
        "print(f'Codes matching in both datasets: {len(intersection_codes)}')\n"
        "\n"
        "# Data Quality summary\n"
        "if len(codes_only_in_master) == 0 and len(codes_only_in_nav) == 0:\n"
        "    print('\\n[DATA QUALITY REPORT]: PASS. All AMFI codes match 100% between both datasets.')\n"
        "else:\n"
        "    print('\\n[DATA QUALITY REPORT]: FAIL. Mismatches detected. Recheck ingestion pipelines.')"
    ))
    
    nb['cells'] = cells
    
    # Write to notebooks/
    notebook_dir = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\notebooks"
    os.makedirs(notebook_dir, exist_ok=True)
    notebook_path = os.path.join(notebook_dir, "eda_fund_master.ipynb")
    
    with open(notebook_path, 'w', encoding='utf-8') as f:
        nbf.write(nb, f)
        
    print(f"Created notebook draft at {notebook_path}")
    
    # Execute the notebook
    print("Executing notebook to capture cell outputs...")
    try:
        cmd = ["jupyter", "nbconvert", "--to", "notebook", "--execute", notebook_path, "--inplace"]
        subprocess.run(cmd, check=True)
        print("Notebook executed successfully and cell outputs saved!")
    except Exception as e:
        print(f"Error executing notebook: {e}")

if __name__ == "__main__":
    create_and_run_notebook()
