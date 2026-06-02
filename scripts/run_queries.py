import sqlite3
import pandas as pd
import os

DB_PATH = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\bluestock_mf.db"
OUTPUT_PATH = r"c:\Users\akhil\OneDrive\Desktop\Workshop\Lahari\bluestock_mf_capstone\sql\queries.sql"

# List of queries with descriptions
QUERIES = [
    {
        "id": 1,
        "title": "Top 5 funds by AUM (Individual Schemes)",
        "sql": """
SELECT 
    amfi_code, 
    scheme_name, 
    fund_house, 
    aum_crore 
FROM fact_performance 
ORDER BY aum_crore DESC 
LIMIT 5;
"""
    },
    {
        "id": 2,
        "title": "Average NAV per month for the first 3 schemes",
        "sql": """
SELECT 
    amfi_code, 
    strftime('%Y-%m', nav_date) AS month, 
    ROUND(AVG(nav), 4) AS avg_nav 
FROM fact_nav 
WHERE amfi_code IN (119551, 119552, 119598)
GROUP BY amfi_code, month 
ORDER BY amfi_code, month
LIMIT 15; -- Limit output size for readability
"""
    },
    {
        "id": 3,
        "title": "SIP Inflow YoY Growth Analysis",
        "sql": """
SELECT 
    t1.month AS current_month,
    t1.sip_inflow_crore AS current_inflow_cr,
    t2.month AS prev_year_month,
    t2.sip_inflow_crore AS prev_inflow_cr,
    ROUND(((t1.sip_inflow_crore - t2.sip_inflow_crore) * 100.0 / t2.sip_inflow_crore), 2) AS calculated_yoy_growth_pct,
    t1.yoy_growth_pct AS recorded_yoy_growth_pct
FROM fact_sip_inflows t1
LEFT JOIN fact_sip_inflows t2 ON t2.month = strftime('%Y-%m', date(t1.month || '-01', '-1 year'))
ORDER BY t1.month;
"""
    },
    {
        "id": 4,
        "title": "Total Transaction Volume and Value by State",
        "sql": """
SELECT 
    state, 
    COUNT(*) AS transaction_count, 
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS avg_amount_inr
FROM fact_transactions 
GROUP BY state 
ORDER BY total_amount_inr DESC;
"""
    },
    {
        "id": 5,
        "title": "Funds with Expense Ratio < 1%",
        "sql": """
SELECT 
    amfi_code, 
    scheme_name, 
    fund_house, 
    expense_ratio_pct 
FROM dim_fund 
WHERE expense_ratio_pct < 1.0 
ORDER BY expense_ratio_pct ASC;
"""
    },
    {
        "id": 6,
        "title": "Distribution of Transactions by Transaction Type (SIP/Lumpsum/Redemption)",
        "sql": """
SELECT 
    transaction_type, 
    COUNT(*) AS transaction_count, 
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM fact_transactions), 2) AS transaction_share_pct,
    SUM(amount_inr) AS total_amount_inr, 
    ROUND(AVG(amount_inr), 2) AS avg_amount_inr 
FROM fact_transactions 
GROUP BY transaction_type;
"""
    },
    {
        "id": 7,
        "title": "Top 10 Sectors with the Highest Average Portfolio Weight",
        "sql": """
SELECT 
    sector, 
    ROUND(AVG(weight_pct), 2) AS avg_weight_pct, 
    COUNT(DISTINCT amfi_code) AS holding_funds_count,
    COUNT(*) AS total_holdings_count
FROM fact_portfolio_holdings 
GROUP BY sector 
ORDER BY avg_weight_pct DESC 
LIMIT 10;
"""
    },
    {
        "id": 8,
        "title": "Funds that Outperformed their Benchmark (3-Year Return Comparison)",
        "sql": """
SELECT 
    amfi_code, 
    scheme_name, 
    return_3yr_pct, 
    benchmark_3yr_pct, 
    ROUND((return_3yr_pct - benchmark_3yr_pct), 2) AS outperformance_pct 
FROM fact_performance 
WHERE return_3yr_pct > benchmark_3yr_pct 
ORDER BY outperformance_pct DESC;
"""
    },
    {
        "id": 9,
        "title": "Average Transaction Size by Customer Age Group and Gender",
        "sql": """
SELECT 
    age_group, 
    gender, 
    COUNT(*) AS transaction_count, 
    ROUND(AVG(amount_inr), 2) AS avg_transaction_amount_inr 
FROM fact_transactions 
GROUP BY age_group, gender 
ORDER BY age_group, gender;
"""
    },
    {
        "id": 10,
        "title": "Fund Count and Average Expense Ratio by Risk Category",
        "sql": """
SELECT 
    risk_category, 
    COUNT(*) AS fund_count, 
    ROUND(AVG(expense_ratio_pct), 4) AS avg_expense_ratio_pct
FROM dim_fund 
GROUP BY risk_category 
ORDER BY fund_count DESC;
"""
    }
]

def run_analytical_queries():
    print("="*60)
    print("RUNNING ANALYTICAL QUERIES")
    print("="*60)
    
    conn = sqlite3.connect(DB_PATH)
    
    output_content = []
    output_content.append("-- ===========================================================")
    output_content.append("-- SQL Analytical Queries and Results (Day 2 - Task 6)")
    output_content.append("-- Generated programmatically against bluestock_mf.db")
    output_content.append("-- ===========================================================\n")
    
    for q in QUERIES:
        qid = q["id"]
        title = q["title"]
        sql = q["sql"].strip()
        
        print(f"Running Query {qid}: {title}...")
        
        # Execute query
        try:
            df = pd.read_sql_query(sql, conn)
            
            output_content.append(f"-- Query {qid}: {title}")
            output_content.append(f"-- SQL Statement:")
            output_content.append(sql)
            output_content.append("\n-- Results:")
            
            # Format DataFrame as tabular string output
            df_str = df.to_string(index=False)
            # Add comments prefixes to dataframe rows so the file remains valid SQL
            df_commented = "\n".join([f"-- {line}" for line in df_str.split("\n")])
            output_content.append(df_commented)
            output_content.append("\n" + "-"*80 + "\n")
            
        except Exception as e:
            print(f"Error running query {qid}: {e}")
            output_content.append(f"-- Error running query {qid}: {e}")
            output_content.append("\n" + "-"*80 + "\n")
            
    conn.close()
    
    # Save output to queries.sql
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        f.write("\n".join(output_content))
        
    print(f"\nSaved all queries and outputs to {OUTPUT_PATH}")

if __name__ == "__main__":
    run_analytical_queries()
