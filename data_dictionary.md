# Data Dictionary - Bluestock Mutual Fund Analytics Database

This document describes the schema of the SQLite database `bluestock_mf.db` generated for the capstone project.

---

## 1. Table: `dim_fund`
* **Description**: Dimension table containing mutual fund master details.
* **Source Dataset**: `01_fund_master.csv`
* **Primary Key**: `amfi_code`

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PRIMARY KEY | Association of Mutual Funds in India (AMFI) unique identifier for the scheme. |
| `fund_house` | TEXT | NOT NULL | Name of the Asset Management Company (AMC) / Fund House (e.g., SBI Mutual Fund). |
| `scheme_name` | TEXT | NOT NULL | Full name of the mutual fund scheme. |
| `category` | TEXT | - | Asset class category (e.g., Equity, Debt, Hybrid). |
| `sub_category` | TEXT | - | Detailed sub-category (e.g., Large Cap, Short Term Debt). |
| `plan` | TEXT | - | Direct Plan or Regular Plan. |
| `launch_date` | DATE | - | The date when the scheme was launched (Format: YYYY-MM-DD). |
| `benchmark` | TEXT | - | Benchmark index name (e.g., NIFTY 50 TRI). |
| `expense_ratio_pct` | REAL | - | Annual fee charged by the fund, expressed as a percentage. |
| `exit_load_pct` | REAL | - | Fee charged when exiting the fund before a specific period, in percentage. |
| `min_sip_amount` | REAL | - | Minimum investment amount required for Systematic Investment Plan (SIP). |
| `min_lumpsum_amount` | REAL | - | Minimum investment amount required for one-time lumpsum investment. |
| `fund_manager` | TEXT | - | Name of the primary portfolio manager. |
| `risk_category` | TEXT | - | Qualitative risk level (e.g., Moderate, Very High, Low). |
| `sebi_category_code` | TEXT | - | Standardized SEBI categorization code (e.g., EC01). |

---

## 2. Table: `fact_nav`
* **Description**: Fact table containing daily Net Asset Value (NAV) records and calculated daily returns.
* **Source Dataset**: `02_nav_history.csv` + Calculated fields
* **Composite Primary Key**: (`amfi_code`, `nav_date`)
* **Foreign Key**: `amfi_code` references `dim_fund(amfi_code)`

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | FOREIGN KEY, PK | AMFI code of the scheme. |
| `nav_date` | DATE | PK | The date of the NAV entry (Format: YYYY-MM-DD). |
| `nav` | REAL | NOT NULL | Net Asset Value of the scheme on that date. |
| `daily_return` | REAL | - | Calculated percentage change in NAV from the previous business day (computed using `pct_change`). |

---

## 3. Table: `fact_transactions`
* **Description**: Fact table documenting investor transaction details.
* **Source Dataset**: `08_investor_transactions.csv`
* **Primary Key**: `transaction_id` (Auto-incremented)
* **Foreign Key**: `amfi_code` references `dim_fund(amfi_code)`

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `transaction_id` | INTEGER | PRIMARY KEY | Auto-incrementing unique identifier for each transaction. |
| `investor_id` | TEXT | NOT NULL | Unique identifier for the investor. |
| `transaction_date` | DATE | NOT NULL | Date of the transaction (Format: YYYY-MM-DD). |
| `amfi_code` | INTEGER | FOREIGN KEY | AMFI code of the mutual fund scheme. |
| `transaction_type` | TEXT | CHECK (SIP, Lumpsum, Redemption) | Transaction category. |
| `amount_inr` | REAL | CHECK (> 0) | Amount invested or redeemed in INR. |
| `state` | TEXT | - | Indian state of the investor. |
| `city` | TEXT | - | City of the investor. |
| `city_tier` | TEXT | - | Classification tier of the city (e.g., Tier 1, Tier 2). |
| `age_group` | TEXT | - | Age bracket of the investor (e.g., 18-25, 26-35). |
| `gender` | TEXT | - | Gender of the investor. |
| `annual_income_lakh` | REAL | - | Annual income of the investor in Lakh INR. |
| `payment_mode` | TEXT | - | Mode of payment used (e.g., UPI, Net Banking, Mandate, Cheque). |
| `kyc_status` | TEXT | CHECK (Verified, Pending) | KYC compliance status of the investor. |

---

## 4. Table: `fact_performance`
* **Description**: Fact table containing scheme returns, risk metrics, and AUM size.
* **Source Dataset**: `07_scheme_performance.csv`
* **Primary Key**: `amfi_code`
* **Foreign Key**: `amfi_code` references `dim_fund(amfi_code)`

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PRIMARY KEY, FOREIGN KEY | AMFI code of the scheme. |
| `scheme_name` | TEXT | - | Name of the mutual fund scheme. |
| `fund_house` | TEXT | - | Name of the Fund House. |
| `category` | TEXT | - | Category classification. |
| `plan` | TEXT | - | Investment plan option (Direct/Regular). |
| `return_1yr_pct` | REAL | - | Annualized 1-year historical return of the fund in percentage. |
| `return_3yr_pct` | REAL | - | Annualized 3-year historical return of the fund in percentage. |
| `return_5yr_pct` | REAL | - | Annualized 5-year historical return of the fund in percentage. |
| `benchmark_3yr_pct` | REAL | - | Annualized 3-year benchmark index return in percentage. |
| `alpha` | REAL | - | Measure of the fund's excess return relative to the benchmark index. |
| `beta` | REAL | - | Volatility of the fund relative to the market/benchmark index. |
| `sharpe_ratio` | REAL | - | Volatility-adjusted return metric (Return per unit of Risk). |
| `sortino_ratio` | REAL | - | Downside risk-adjusted return metric. |
| `std_dev_ann_pct` | REAL | - | Annualized standard deviation of returns (measure of risk). |
| `max_drawdown_pct` | REAL | - | Maximum observed loss from peak to trough, in percentage. |
| `aum_crore` | REAL | - | Asset Under Management size in Crore INR. |
| `expense_ratio_pct` | REAL | - | Annualized expense ratio in percentage. |
| `morningstar_rating`| INTEGER | - | Morningstar star rating (1 to 5). |
| `risk_grade` | TEXT | - | Qualitative risk classification. |
| `is_sharpe_negative`| INTEGER | - | Flag indicating negative Sharpe ratio (1 for Yes, 0 for No). |

---

## 5. Table: `fact_aum`
* **Description**: Fact table documenting total Asset Under Management (AUM) by Fund House.
* **Source Dataset**: `03_aum_by_fund_house.csv`
* **Primary Key**: `aum_id` (Auto-incremented)

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `aum_id` | INTEGER | PRIMARY KEY | Unique ID of the row. |
| `aum_date` | DATE | NOT NULL | Date of the AUM record. |
| `fund_house` | TEXT | NOT NULL | Name of the fund house. |
| `aum_lakh_crore` | REAL | - | Total AUM in Lakh Crore INR. |
| `aum_crore` | REAL | - | Total AUM in Crore INR. |
| `num_schemes` | INTEGER | - | Number of active schemes under the AMC. |

---

## 6. Table: `fact_sip_inflows`
* **Description**: Fact table documenting industry-wide monthly SIP inflows and growth.
* **Source Dataset**: `04_monthly_sip_inflows.csv`
* **Primary Key**: `inflow_id` (Auto-incremented)

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `inflow_id` | INTEGER | PRIMARY KEY | Unique ID. |
| `month` | TEXT | NOT NULL | Calendar month (Format: YYYY-MM). |
| `sip_inflow_crore` | REAL | - | Total monthly SIP inflow in Crore INR. |
| `active_sip_accounts_crore` | REAL | - | Number of active SIP accounts in Crore. |
| `new_sip_accounts_lakh` | REAL | - | Number of new SIP accounts registered in Lakh. |
| `sip_aum_lakh_crore` | REAL | - | Total SIP AUM in Lakh Crore INR. |
| `yoy_growth_pct` | REAL | - | YoY growth of SIP inflows in percentage. |

---

## 7. Table: `fact_category_inflows`
* **Description**: Fact table representing net inflows into different fund categories.
* **Source Dataset**: `05_category_inflows.csv`
* **Primary Key**: `inflow_cat_id` (Auto-incremented)

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `inflow_cat_id` | INTEGER | PRIMARY KEY | Unique ID. |
| `month` | TEXT | NOT NULL | Calendar month (Format: YYYY-MM). |
| `category` | TEXT | NOT NULL | Fund category name (e.g., Small Cap, Large Cap). |
| `net_inflow_crore` | REAL | - | Net inflow in Crore INR (Inflows minus Outflows). |

---

## 8. Table: `fact_folio_count`
* **Description**: Fact table representing month-wise investor account (folio) counts in different categories.
* **Source Dataset**: `06_industry_folio_count.csv`
* **Primary Key**: `folio_id` (Auto-incremented)

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `folio_id` | INTEGER | PRIMARY KEY | Unique ID. |
| `month` | TEXT | NOT NULL | Calendar month (Format: YYYY-MM). |
| `total_folios_crore` | REAL | - | Total mutual fund accounts in Crore. |
| `equity_folios_crore` | REAL | - | Equity fund accounts in Crore. |
| `debt_folios_crore` | REAL | - | Debt fund accounts in Crore. |
| `hybrid_folios_crore` | REAL | - | Hybrid fund accounts in Crore. |
| `others_folios_crore` | REAL | - | Other fund accounts in Crore. |

---

## 9. Table: `fact_portfolio_holdings`
* **Description**: Fact table containing stock holdings for various funds.
* **Source Dataset**: `09_portfolio_holdings.csv`
* **Primary Key**: `holding_id` (Auto-incremented)
* **Foreign Key**: `amfi_code` references `dim_fund(amfi_code)`

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `holding_id` | INTEGER | PRIMARY KEY | Unique holding ID. |
| `amfi_code` | INTEGER | FOREIGN KEY | AMFI code of the fund holding the stock. |
| `stock_symbol` | TEXT | - | Stock trading ticker symbol. |
| `stock_name` | TEXT | - | Company name of the stock. |
| `sector` | TEXT | - | Economic sector of the stock (e.g., IT, Banking). |
| `weight_pct` | REAL | - | Portfolio allocation weight in percentage. |
| `market_value_cr` | REAL | - | Market value of the holding in Crore INR. |
| `current_price_inr` | REAL | - | Current price of the stock in INR. |
| `portfolio_date` | DATE | - | Reporting date of the portfolio (Format: YYYY-MM-DD). |

---

## 10. Table: `fact_benchmark_indices`
* **Description**: Fact table displaying benchmark index historical closing values.
* **Source Dataset**: `10_benchmark_indices.csv`
* **Primary Key**: `index_id` (Auto-incremented)
* **Constraints**: UNIQUE (`index_date`, `index_name`)

| Column Name | Data Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `index_id` | INTEGER | PRIMARY KEY | Unique index entry ID. |
| `index_date` | DATE | NOT NULL, UNIQUE KEY | The date of the closing value. |
| `index_name` | TEXT | NOT NULL, UNIQUE KEY | The name of the benchmark index (e.g., NIFTY50). |
| `close_value` | REAL | - | The closing value of the index on that date. |
