-- ===========================================================
-- SQL Analytical Queries and Results (Day 2 - Task 6)
-- Generated programmatically against bluestock_mf.db
-- ===========================================================

-- Query 1: Top 5 funds by AUM (Individual Schemes)
-- SQL Statement:
SELECT 
    amfi_code, 
    scheme_name, 
    fund_house, 
    aum_crore 
FROM fact_performance 
ORDER BY aum_crore DESC 
LIMIT 5;

-- Results:
--  amfi_code                                           scheme_name        fund_house  aum_crore
--     148568 Mirae Asset Emerging Bluechip Fund - Regular - Growth    Mirae Asset MF    49046.0
--     120842         Kotak Emerging Equity Fund - Regular - Growth Kotak Mahindra MF    47469.0
--     118634        Nippon India Small Cap Fund - Regular - Growth   Nippon India MF    43630.0
--     149322            DSP Top 100 Equity Fund - Regular - Growth   DSP Mutual Fund    41828.0
--     102886                   UTI Mid Cap Fund - Regular - Growth   UTI Mutual Fund    41728.0

--------------------------------------------------------------------------------

-- Query 2: Average NAV per month for the first 3 schemes
-- SQL Statement:
SELECT 
    amfi_code, 
    strftime('%Y-%m', nav_date) AS month, 
    ROUND(AVG(nav), 4) AS avg_nav 
FROM fact_nav 
WHERE amfi_code IN (119551, 119552, 119598)
GROUP BY amfi_code, month 
ORDER BY amfi_code, month
LIMIT 15; -- Limit output size for readability

-- Results:
--  amfi_code   month  avg_nav
--     119551 2022-01  55.0884
--     119551 2022-02  52.4818
--     119551 2022-03  50.8359
--     119551 2022-04  52.0363
--     119551 2022-05  51.8883
--     119551 2022-06  52.6814
--     119551 2022-07  52.6937
--     119551 2022-08  53.7734
--     119551 2022-09  56.5458
--     119551 2022-10  57.8837
--     119551 2022-11  60.8502
--     119551 2022-12  61.3497
--     119551 2023-01  60.2697
--     119551 2023-02  61.1346
--     119551 2023-03  64.5890

--------------------------------------------------------------------------------

-- Query 3: SIP Inflow YoY Growth Analysis
-- SQL Statement:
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

-- Results:
-- current_month  current_inflow_cr prev_year_month  prev_inflow_cr  calculated_yoy_growth_pct  recorded_yoy_growth_pct
--       2022-01            11517.0            None             NaN                        NaN                      NaN
--       2022-02            11438.0            None             NaN                        NaN                      NaN
--       2022-03            12328.0            None             NaN                        NaN                      NaN
--       2022-04            11863.0            None             NaN                        NaN                      NaN
--       2022-05            12286.0            None             NaN                        NaN                      NaN
--       2022-06            12276.0            None             NaN                        NaN                      NaN
--       2022-07            12140.0            None             NaN                        NaN                      NaN
--       2022-08            12694.0            None             NaN                        NaN                      NaN
--       2022-09            12976.0            None             NaN                        NaN                      NaN
--       2022-10            13040.0            None             NaN                        NaN                      NaN
--       2022-11            13306.0            None             NaN                        NaN                      NaN
--       2022-12            13573.0            None             NaN                        NaN                      NaN
--       2023-01            13856.0         2022-01         11517.0                      20.31                    20.31
--       2023-02            13687.0         2022-02         11438.0                      19.66                    19.66
--       2023-03            14276.0         2022-03         12328.0                      15.80                    15.80
--       2023-04            14749.0         2022-04         11863.0                      24.33                    24.33
--       2023-05            14749.0         2022-05         12286.0                      20.05                    20.05
--       2023-06            14734.0         2022-06         12276.0                      20.02                    20.02
--       2023-07            15245.0         2022-07         12140.0                      25.58                    25.58
--       2023-08            15814.0         2022-08         12694.0                      24.58                    24.58
--       2023-09            16042.0         2022-09         12976.0                      23.63                    23.63
--       2023-10            16928.0         2022-10         13040.0                      29.82                    29.82
--       2023-11            17073.0         2022-11         13306.0                      28.31                    28.31
--       2023-12            17610.0         2022-12         13573.0                      29.74                    29.74
--       2024-01            18838.0         2023-01         13856.0                      35.96                    35.96
--       2024-02            19187.0         2023-02         13687.0                      40.18                    40.18
--       2024-03            20371.0         2023-03         14276.0                      42.69                    42.69
--       2024-04            20371.0         2023-04         14749.0                      38.12                    38.12
--       2024-05            21262.0         2023-05         14749.0                      44.16                    44.16
--       2024-06            21262.0         2023-06         14734.0                      44.31                    44.31
--       2024-07            23332.0         2023-07         15245.0                      53.05                    53.05
--       2024-08            23547.0         2023-08         15814.0                      48.90                    48.90
--       2024-09            24509.0         2023-09         16042.0                      52.78                    52.78
--       2024-10            25323.0         2023-10         16928.0                      49.59                    49.59
--       2024-11            25320.0         2023-11         17073.0                      48.30                    48.30
--       2024-12            26459.0         2023-12         17610.0                      50.25                    50.25
--       2025-01            26400.0         2024-01         18838.0                      40.14                    40.14
--       2025-02            25999.0         2024-02         19187.0                      35.50                    35.50
--       2025-03            25926.0         2024-03         20371.0                      27.27                    27.27
--       2025-04            26632.0         2024-04         20371.0                      30.73                    30.73
--       2025-05            26688.0         2024-05         21262.0                      25.52                    25.52
--       2025-06            27274.0         2024-06         21262.0                      28.28                    28.28
--       2025-07            28464.0         2024-07         23332.0                      22.00                    22.00
--       2025-08            28265.0         2024-08         23547.0                      20.04                    20.04
--       2025-09            29361.0         2024-09         24509.0                      19.80                    19.80
--       2025-10            29529.0         2024-10         25323.0                      16.61                    16.61
--       2025-11            30200.0         2024-11         25320.0                      19.27                    19.27
--       2025-12            31002.0         2024-12         26459.0                      17.17                    17.17

--------------------------------------------------------------------------------

-- Query 4: Total Transaction Volume and Value by State
-- SQL Statement:
SELECT 
    state, 
    COUNT(*) AS transaction_count, 
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS avg_amount_inr
FROM fact_transactions 
GROUP BY state 
ORDER BY total_amount_inr DESC;

-- Results:
--          state  transaction_count  total_amount_inr  avg_amount_inr
--         Punjab               2965       315780459.0       106502.68
--     Tamil Nadu               2806       315177237.0       112322.61
-- Madhya Pradesh               2931       308312493.0       105190.21
--      Rajasthan               2577       298645822.0       115888.95
--        Gujarat               2780       298358940.0       107323.36
--    West Bengal               2748       297182514.0       108145.02
--      Telangana               2718       290219284.0       106776.78
--          Delhi               2677       289633404.0       108193.28
--  Uttar Pradesh               2695       285368873.0       105888.26
--        Haryana               2736       279634354.0       102205.54
--      Karnataka               2621       273753570.0       104446.23
--    Maharashtra               2524       269513480.0       106780.30

--------------------------------------------------------------------------------

-- Query 5: Funds with Expense Ratio < 1%
-- SQL Statement:
SELECT 
    amfi_code, 
    scheme_name, 
    fund_house, 
    expense_ratio_pct 
FROM dim_fund 
WHERE expense_ratio_pct < 1.0 
ORDER BY expense_ratio_pct ASC;

-- Results:
--  amfi_code                                          scheme_name               fund_house  expense_ratio_pct
--     118636 Nippon India Gilt Securities Fund - Regular - Growth          Nippon India MF               0.55
--     100025         HDFC Short Term Debt Fund - Regular - Growth         HDFC Mutual Fund               0.56
--     120844                 Kotak Liquid Fund - Regular - Growth        Kotak Mahindra MF               0.60
--     119552             SBI Bluechip Fund - Direct Plan - Growth          SBI Mutual Fund               0.66
--     118633        Nippon India Large Cap Fund - Direct - Growth          Nippon India MF               0.72
--     119599            SBI Small Cap Fund - Direct Plan - Growth          SBI Mutual Fund               0.72
--     120507             ICICI Pru Liquid Fund - Regular - Growth      ICICI Prudential MF               0.74
--     119093                 Axis Bluechip Fund - Direct - Growth         Axis Mutual Fund               0.75
--     119120         SBI Magnum Gilt Fund - Regular Plan - Growth          SBI Mutual Fund               0.77
--     125498    HDFC Mid-Cap Opportunities Fund - Direct - Growth         HDFC Mutual Fund               0.78
--     101208                  ABSL Liquid Fund - Regular - Growth Aditya Birla Sun Life MF               0.79
--     120504            ICICI Pru Bluechip Fund - Direct - Growth      ICICI Prudential MF               0.80
--     118635                       Nippon India ETF Nifty 50 BeES          Nippon India MF               0.89
--     125497             HDFC Top 100 Fund - Direct Plan - Growth         HDFC Mutual Fund               0.92

--------------------------------------------------------------------------------

-- Query 6: Distribution of Transactions by Transaction Type (SIP/Lumpsum/Redemption)
-- SQL Statement:
SELECT 
    transaction_type, 
    COUNT(*) AS transaction_count, 
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM fact_transactions), 2) AS transaction_share_pct,
    SUM(amount_inr) AS total_amount_inr, 
    ROUND(AVG(amount_inr), 2) AS avg_amount_inr 
FROM fact_transactions 
GROUP BY transaction_type;

-- Results:
-- transaction_type  transaction_count  transaction_share_pct  total_amount_inr  avg_amount_inr
--          Lumpsum               8095                  24.70      2059821448.0       254456.02
--       Redemption               4967                  15.15      1244525491.0       250558.79
--              SIP              19716                  60.15       217233491.0        11018.13

--------------------------------------------------------------------------------

-- Query 7: Top 10 Sectors with the Highest Average Portfolio Weight
-- SQL Statement:
SELECT 
    sector, 
    ROUND(AVG(weight_pct), 2) AS avg_weight_pct, 
    COUNT(DISTINCT amfi_code) AS holding_funds_count,
    COUNT(*) AS total_holdings_count
FROM fact_portfolio_holdings 
GROUP BY sector 
ORDER BY avg_weight_pct DESC 
LIMIT 10;

-- Results:
--         sector  avg_weight_pct  holding_funds_count  total_holdings_count
-- Consumer Goods           14.18                    9                     9
--    Diversified           12.09                   14                    14
--             IT           11.39                   27                    40
--      Utilities           11.06                   19                    24
--           FMCG           10.91                   19                    21
--        Banking           10.87                   30                    60
--           NBFC           10.83                   11                    11
--         Pharma           10.72                   22                    38
--     Automobile            9.81                   26                    33
--        Telecom            9.71                   15                    15

--------------------------------------------------------------------------------

-- Query 8: Funds that Outperformed their Benchmark (3-Year Return Comparison)
-- SQL Statement:
SELECT 
    amfi_code, 
    scheme_name, 
    return_3yr_pct, 
    benchmark_3yr_pct, 
    ROUND((return_3yr_pct - benchmark_3yr_pct), 2) AS outperformance_pct 
FROM fact_performance 
WHERE return_3yr_pct > benchmark_3yr_pct 
ORDER BY outperformance_pct DESC;

-- Results:
--  amfi_code                                           scheme_name  return_3yr_pct  benchmark_3yr_pct  outperformance_pct
--     100025          HDFC Short Term Debt Fund - Regular - Growth            7.37               5.39                1.98
--     120842         Kotak Emerging Equity Fund - Regular - Growth           18.23              16.32                1.91
--     120507              ICICI Pru Liquid Fund - Regular - Growth            7.68               5.83                1.85
--     120843                Kotak Flexicap Fund - Regular - Growth           15.65              13.80                1.85
--     101207                ABSL Small Cap Fund - Regular - Growth           22.38              20.54                1.84
--     149322            DSP Top 100 Equity Fund - Regular - Growth           12.82              11.00                1.82
--     118635                        Nippon India ETF Nifty 50 BeES           11.77               9.97                1.80
--     102887                 UTI Flexi Cap Fund - Regular - Growth           15.34              13.55                1.79
--     119552              SBI Bluechip Fund - Direct Plan - Growth           11.30               9.52                1.78
--     118633         Nippon India Large Cap Fund - Direct - Growth           12.33              10.63                1.70
--     148568 Mirae Asset Emerging Bluechip Fund - Regular - Growth           14.56              12.86                1.70
--     148567         Mirae Asset Large Cap Fund - Regular - Growth           14.81              13.19                1.62
--     119120          SBI Magnum Gilt Fund - Regular Plan - Growth            6.07               4.47                1.60
--     120844                  Kotak Liquid Fund - Regular - Growth            6.18               4.66                1.52
--     119093                  Axis Bluechip Fund - Direct - Growth           12.14              10.71                1.43
--     119094                   Axis Midcap Fund - Regular - Growth           15.18              13.76                1.42
--     119092                 Axis Bluechip Fund - Regular - Growth           11.84              10.43                1.41
--     101206         ABSL Frontline Equity Fund - Regular - Growth           13.78              12.44                1.34
--     120841                Kotak Bluechip Fund - Regular - Growth           12.25              10.98                1.27
--     119598            SBI Small Cap Fund - Regular Plan - Growth           23.39              22.16                1.23
--     101208                   ABSL Liquid Fund - Regular - Growth            5.14               3.96                1.18
--     119599             SBI Small Cap Fund - Direct Plan - Growth           23.14              22.01                1.13
--     125497              HDFC Top 100 Fund - Direct Plan - Growth           13.38              12.25                1.13
--     102886                   UTI Mid Cap Fund - Regular - Growth           15.61              14.49                1.12
--     149323                    DSP Midcap Fund - Regular - Growth           17.16              16.14                1.02
--     100033    HDFC Mid-Cap Opportunities Fund - Regular - Growth           16.58              15.63                0.95
--     102885            UTI Nifty 50 Index Fund - Regular - Growth           12.10              11.17                0.93
--     125498     HDFC Mid-Cap Opportunities Fund - Direct - Growth           15.29              14.39                0.90
--     118636  Nippon India Gilt Securities Fund - Regular - Growth            5.31               4.42                0.89
--     120505              ICICI Pru Midcap Fund - Regular - Growth           18.08              17.19                0.89
--     120504             ICICI Pru Bluechip Fund - Direct - Growth           14.41              13.53                0.88
--     119551             SBI Bluechip Fund - Regular Plan - Growth           12.36              11.49                0.87
--     118632        Nippon India Large Cap Fund - Regular - Growth           14.00              13.14                0.86
--     118634        Nippon India Small Cap Fund - Regular - Growth           20.15              19.35                0.80
--     100016             HDFC Top 100 Fund - Regular Plan - Growth           14.84              14.06                0.78
--     149324                 DSP Small Cap Fund - Regular - Growth           20.08              19.39                0.69
--     120503            ICICI Pru Bluechip Fund - Regular - Growth           11.54              10.88                0.66
--     120506     ICICI Pru Value Discovery Fund - Regular - Growth           14.76              14.21                0.55
--     148569         Mirae Asset Tax Saver Fund - Regular - Growth           13.58              13.04                0.54
--     119095                Axis Small Cap Fund - Regular - Growth           20.98              20.47                0.51

--------------------------------------------------------------------------------

-- Query 9: Average Transaction Size by Customer Age Group and Gender
-- SQL Statement:
SELECT 
    age_group, 
    gender, 
    COUNT(*) AS transaction_count, 
    ROUND(AVG(amount_inr), 2) AS avg_transaction_amount_inr 
FROM fact_transactions 
GROUP BY age_group, gender 
ORDER BY age_group, gender;

-- Results:
-- age_group gender  transaction_count  avg_transaction_amount_inr
--     18-25 Female               1722                   108401.25
--     18-25   Male               3194                   108006.40
--     26-35 Female               4379                   106225.27
--     26-35   Male               9084                   108590.90
--     36-45 Female               2705                   108462.86
--     36-45   Male               5441                   106277.43
--     46-55 Female               1270                   110484.16
--     46-55   Male               2509                   105656.27
--       56+ Female                893                   101693.58
--       56+   Male               1581                   107826.98

--------------------------------------------------------------------------------

-- Query 10: Fund Count and Average Expense Ratio by Risk Category
-- SQL Statement:
SELECT 
    risk_category, 
    COUNT(*) AS fund_count, 
    ROUND(AVG(expense_ratio_pct), 4) AS avg_expense_ratio_pct
FROM dim_fund 
GROUP BY risk_category 
ORDER BY fund_count DESC;

-- Results:
--   risk_category  fund_count  avg_expense_ratio_pct
--        Moderate          16                 1.2600
--            High           8                 1.3975
--       Very High           6                 1.3517
--             Low           6                 0.6683
-- Moderately High           4                 1.5050

--------------------------------------------------------------------------------
