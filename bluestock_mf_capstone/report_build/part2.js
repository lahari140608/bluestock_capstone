const H = require('./helpers');
const { NAVY, TEAL, GOLD, MUTED, h1, h2, h3, body, bullet, caption, pageBreak, imagePara, dataTable } = H;

// 2. DATA SOURCES
const dataSources = [
  h1("2. Data Sources & Datasets"),
  body("All datasets used in this project are derived from publicly accessible sources - no proprietary or confidential data is used. NAV values are anchored to real historical figures from mfapi.in and AMFI quarterly/monthly publications, then extended with realistic return and volatility parameters consistent with actual Indian market behaviour."),
  h2("2.1 Primary Sources"),
  dataTable(
    ["Source", "Data Type", "Update Frequency"],
    [
      ["AMFI India (amfiindia.com)", "NAV, AUM, Folio, SIP data", "Daily / Monthly"],
      ["mfapi.in (api.mfapi.in/mf/{code})", "Historical NAV (JSON)", "Daily"],
      ["mfdata.in", "NAV + Expense Ratio", "Daily"],
      ["NSE India (nseindia.com/reports)", "Benchmark Index Prices", "Daily"],
      ["BSE India (bseindia.com)", "BSE SmallCap Index", "Daily"],
      ["AMFI Monthly Notes", "Industry SIP & Flow Data", "Monthly"],
    ],
    [4200, 3160, 2000]
  ),
  h2("2.2 Dataset Inventory"),
  dataTable(
    ["Dataset", "Rows", "Description"],
    [
      ["01_fund_master.csv", "40", "AMFI codes, fund house, category, expense ratio, risk grade"],
      ["02_nav_history.csv", "~46,000", "Daily NAV for all 40 schemes, Jan 2022 - May 2026"],
      ["03_aum_by_fund_house.csv", "~90", "Quarterly AUM (Rs crore) for 10 fund houses, 2022-2025"],
      ["04_monthly_sip_inflows.csv", "48", "Monthly SIP inflow, active accounts, registrations"],
      ["05_category_inflows.csv", "~144", "Net inflows by fund category, FY 2024-25"],
      ["06_industry_folio_count.csv", "21", "Total MF folios by Equity/Debt/Hybrid"],
      ["07_scheme_performance.csv", "40", "Returns, Sharpe, Sortino, Alpha, Beta, Max DD"],
      ["08_investor_transactions.csv", "~47,000", "SIP/Lumpsum/Redemption for 5,000 investors"],
      ["09_portfolio_holdings.csv", "~280", "Top equity holdings (stock, weight %, sector)"],
      ["10_benchmark_indices.csv", "~8,000", "Daily closes for Nifty 50/100, Midcap 150, SmallCap, etc."],
    ],
    [3000, 1200, 5160]
  ),
  h2("2.3 Key Real-World Data Points Embedded"),
  dataTable(
    ["Metric", "Value", "Source"],
    [
      ["SBI MF AUM (Dec 2025)", "Rs 12.50 lakh crore (largest AMC)", "AMFI Quarterly"],
      ["ICICI Pru MF AUM (Dec 2025)", "Rs 10.74 lakh crore", "AMFI Quarterly"],
      ["HDFC MF AUM (Dec 2025)", "Rs 9.30 lakh crore", "AMFI Quarterly"],
      ["SIP Inflow (Dec 2025)", "Rs 31,002 crore (all-time high)", "AMFI Monthly Note"],
      ["Active SIP Accounts (Dec 2025)", "9.35 crore accounts", "AMFI Monthly Note"],
      ["Total MF Folios (Dec 2025)", "26.12 crore", "AMFI / Business Standard"],
      ["Industry AUM (Dec 2025)", "Rs 81 lakh crore", "AMFI"],
    ],
    [3400, 3400, 2560]
  ),
  pageBreak(),
];

// 3. ETL DESIGN
const etlDesign = [
  h1("3. ETL Pipeline & System Architecture"),
  body("The platform follows a classic five-layer data engineering architecture - Extract, Transform, Load, Analyse, Visualise - mirroring pipelines used at real-world fintech companies such as Zerodha, Groww, and Paytm Money."),
  h2("3.1 Layer-by-Layer Design"),
  h3("Layer 1 - Data Sources (Extract)"),
  bullet("AMFI Daily NAV TXT feed (amfiindia.com/spages/NAVAll.txt)"),
  bullet("mfapi.in REST API (GET /mf/{scheme_code} - JSON, no authentication required)"),
  bullet("AMFI Monthly Notes (PDF) for industry SIP and flow statistics"),
  bullet("NSE/BSE Bhavcopy CSVs for benchmark index prices"),
  bullet("Pre-packaged CSV datasets provided as the project's starting data"),
  h3("Layer 2 - Data Processing (Transform)"),
  bullet("Python (Pandas) used to parse, clean, reshape and merge all 10 datasets"),
  bullet("Missing NAV values on weekends/holidays handled via forward-fill (ffill) after reindexing to a full business-day calendar"),
  bullet("Derived fields computed: daily returns, rolling averages, CAGR (using trading-day annualisation, 252/n)"),
  bullet("AMFI scheme names normalised to remove naming inconsistencies across sources"),
  bullet("All AMFI codes validated against the fund_master reference list before joins"),
  bullet("Investor transactions enriched with fund metadata via join on amfi_code"),
  h3("Layer 3 - Data Storage (Load)"),
  bullet("SQLite database (bluestock_mf.db) used for development; schema is portable to PostgreSQL for production"),
  bullet("5-table star schema: dim_fund, dim_date, fact_nav, fact_transactions, fact_performance - plus supporting fact tables fact_portfolio, fact_aum, fact_sip_industry"),
  bullet("Indexes created on amfi_code and date columns for fast filtering and joins"),
  bullet("CSV flat-file backups maintained in data/processed/ for direct Power BI / Tableau import"),
  h3("Layer 4 - Analytics (Analyse)"),
  bullet("Jupyter notebooks for EDA using Matplotlib, Seaborn and Plotly"),
  bullet("Risk metrics computed: Sharpe, Sortino, Alpha, Beta, Maximum Drawdown, Historical VaR and CVaR"),
  bullet("Benchmark comparison: 3-year indexed performance vs Nifty 50 and Nifty 100, with tracking error"),
  bullet("Cohort analysis: investors grouped by first-transaction year to study tenure vs investment behaviour"),
  bullet("Geographic analysis: T30 vs B30 city contribution to total transaction value"),
  h3("Layer 5 - Visualisation (Dashboard)"),
  bullet("4-page interactive dashboard: Industry Overview, Fund Performance, Investor Analytics, SIP & Market Trends"),
  bullet("Slicers on every page: Fund House, Category, Date Range, State, Age Group, City Tier"),
  bullet("KPI cards surface headline figures: Total AUM, SIP Inflows, Folio Count, Top Performer"),
  bullet("Export to PDF/PNG for stakeholder distribution"),
  h2("3.2 Database Schema (Star Schema)"),
  dataTable(
    ["Table", "Type", "Key Columns", "Approx. Rows"],
    [
      ["dim_fund", "Dimension", "amfi_code (PK), fund_house, category, expense_ratio", "40"],
      ["dim_date", "Dimension", "date_id (PK), date, year, month, quarter, is_weekday", "1,500"],
      ["fact_nav", "Fact", "amfi_code (FK), date (FK), nav, daily_return_pct", "46,000"],
      ["fact_transactions", "Fact", "tx_id (PK), investor_id, amfi_code (FK), date, amount, type", "47,000+"],
      ["fact_performance", "Fact", "amfi_code (FK), as_of_date, return_1yr, sharpe, alpha, max_dd", "40"],
      ["fact_portfolio", "Fact", "amfi_code (FK), stock_symbol, weight_pct, sector, date", "280"],
      ["fact_aum", "Fact", "fund_house, date, aum_crore, num_schemes", "90"],
      ["fact_sip_industry", "Fact", "month, sip_inflow_crore, sip_accounts_crore", "48"],
    ],
    [2000, 1300, 4400, 1660]
  ),
  h2("3.3 ETL Pipeline Code Structure"),
  body("The ETL pipeline is organised as a master run script (run_pipeline.py) that orchestrates four sub-modules, executed in sequence:"),
  bullet("data_ingestion.py - loads all raw CSVs and the live mfapi.in feed, validates shapes and AMFI codes"),
  bullet("data_cleaning.py - parses dates, forward-fills NAV gaps, removes duplicates, validates value ranges"),
  bullet("load_to_db.py - creates the SQLite schema and loads cleaned DataFrames via SQLAlchemy"),
  bullet("compute_metrics.py - computes CAGR, Sharpe, Sortino, Alpha/Beta (OLS regression vs Nifty 100), Max Drawdown, VaR/CVaR and the composite fund scorecard"),
  body("Each module is independently testable and logs row counts and validation results to the console, making the pipeline auditable and safe to re-run."),
  pageBreak(),
];

module.exports = { dataSources, etlDesign };
