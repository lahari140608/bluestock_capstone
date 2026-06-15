const H = require('./helpers');
const { NAVY, TEAL, GOLD, MUTED, h1, h2, h3, body, bullet, caption, pageBreak, imagePara, dataTable } = H;

const edaFindings = [
  h1("4. Exploratory Data Analysis (EDA) Findings"),
  body("Exploratory analysis was performed across NAV, AUM, SIP, demographic and portfolio datasets to surface trends, anomalies and structural patterns ahead of formal performance and risk computation."),

  h2("4.1 NAV Trends (2022-2026)"),
  body("Daily NAV trajectories for a representative sample of schemes show the broad market cycle over the analysis window: a steady recovery phase through 2022-2023, a strong rally through 2023-2024, and a corrective phase visible in several Hybrid and Large Cap schemes during 2024-2025."),
  imagePara("eda_nav_trends.png", 6.5, 3.6),
  caption("Figure 4.1 - NAV trend lines for a sample of 8 schemes, Jan 2022 - May 2026"),

  h2("4.2 AUM Growth by Fund House"),
  body("SBI Mutual Fund leads the AUM rankings consistent with its real-world position as India's largest AMC (Rs 12.50 lakh crore as of Dec 2025), followed by ICICI Prudential and HDFC Mutual Fund. Yearly average AUM across the ten fund houses shows compounding growth consistent with the industry's expansion from roughly Rs 44 lakh crore in 2022 to Rs 81 lakh crore by Dec 2025."),
  imagePara("eda_aum_growth.png", 6.5, 3.6),
  caption("Figure 4.2 - AUM growth by fund house, yearly average (Rs Crore)"),
  pageBreak(),

  h2("4.3 SIP Inflow Trend"),
  body("Monthly SIP inflows show a consistent upward trajectory across the analysis window, culminating in the real all-time-high of Rs 31,002 crore recorded in December 2025 - the chart marks this milestone explicitly."),
  imagePara("eda_sip_trend.png", 6.5, 3.0),
  caption("Figure 4.3 - Monthly SIP inflow trend, Jan 2022 - Dec 2025"),

  h2("4.4 Category-wise Inflow Heatmap"),
  body("The FY 2024-25 heatmap of net category inflows shows Large Cap and Flexi Cap categories consistently attracting the largest net inflows, while smaller categories show more month-to-month volatility, including occasional net outflow months."),
  imagePara("eda_category_heatmap.png", 6.5, 2.9),
  caption("Figure 4.4 - Category-wise net inflows, FY 2024-25 (Rs Crore)"),
  pageBreak(),

  h2("4.5 Investor Demographics"),
  body("Investors are fairly evenly distributed across the five age bands, with the 26-45 age group representing the largest share of the investor base - consistent with India's working-age demographic profile. The SIP amount distribution by age group shows broadly similar median contribution levels across age bands, with wider variance (more high-value outliers) in the 36-55 range."),
  imagePara("eda_demographics.png", 6.5, 2.8),
  caption("Figure 4.5 - Age group distribution (left) and SIP amount distribution by age group (right)"),

  h2("4.6 Geographic Distribution"),
  body("Transaction value is broadly distributed across the 12 states covered, led by Maharashtra, Karnataka, Delhi and Tamil Nadu - India's major financial and metro hubs. The T30/B30 split shows that approximately 60% of investors are based in Top-30 cities, with the remaining 40% from Beyond-30 cities, reflecting AMFI's documented trend of growing B30 participation in mutual fund investing."),
  imagePara("eda_geo_distribution.png", 6.5, 2.6),
  caption("Figure 4.6 - Transaction amount by state (left) and T30 vs B30 investor split (right)"),
  pageBreak(),

  h2("4.7 Folio Count Growth"),
  body("Total mutual fund folios across the industry grew from 13.26 crore in 2022 to 26.12 crore by December 2025 - effectively doubling over four years. This chart traces that growth trajectory using the real AMFI-published milestone values."),
  imagePara("eda_folio_growth.png", 6.0, 3.0),
  caption("Figure 4.7 - Industry folio count growth, 2022-2025"),

  h2("4.8 Correlation Matrix of Fund Returns"),
  body("Pairwise correlation of daily returns across 10 sampled schemes shows that funds within the same category (e.g., two Large Cap funds) tend to be moderately to highly correlated (0.4-0.7), while Liquid and Index funds show distinctly lower correlation with equity-oriented schemes - useful information for portfolio diversification."),
  imagePara("eda_correlation_matrix.png", 5.2, 4.0),
  caption("Figure 4.8 - Correlation matrix of daily returns, 10 sampled funds"),
  pageBreak(),

  h2("4.9 Sector Allocation"),
  body("Aggregating top equity holdings across all equity schemes shows Financials and IT as the dominant sectors by portfolio weight, followed by Energy, FMCG and Auto - broadly consistent with the sector composition of Nifty 50 and Nifty 100 benchmark indices."),
  imagePara("eda_sector_allocation.png", 4.5, 4.5),
  caption("Figure 4.9 - Sector allocation across all equity fund portfolios"),

  h2("4.10 Summary of Key EDA Findings"),
  bullet("NAV trajectories across the 40 schemes broadly track the documented 2022-2026 market cycle: recovery, rally, and a 2024-2025 correction visible mainly in Hybrid and certain Large/Flexi Cap schemes."),
  bullet("AUM growth by fund house mirrors real AMFI rankings, with SBI MF, ICICI Pru MF and HDFC MF occupying the top three positions."),
  bullet("SIP inflows show sustained month-on-month growth, peaking at the real Dec-2025 milestone of Rs 31,002 crore."),
  bullet("Large Cap and Flexi Cap categories dominate net category inflows in FY 2024-25; smaller categories show higher volatility."),
  bullet("Investor age distribution is broadly even, with 26-45 age groups forming the largest cohort and showing the widest SIP amount variance."),
  bullet("Approximately 60% of transaction value originates from T30 cities, with B30 cities contributing a meaningful 40% - in line with AMFI's reported B30 growth trend."),
  bullet("Total industry folios doubled from 13.26 crore (2022) to 26.12 crore (2025), reflecting deepening retail participation."),
  bullet("Same-category funds show moderate-to-high return correlation (0.4-0.7); Liquid/Index funds are notably less correlated with equity schemes."),
  bullet("Financials and IT dominate equity portfolio sector allocation, consistent with benchmark index composition."),
  bullet("No major data quality anomalies were found after cleaning; all 40 AMFI codes validated successfully against fund_master."),
  pageBreak(),
];

module.exports = { edaFindings };
