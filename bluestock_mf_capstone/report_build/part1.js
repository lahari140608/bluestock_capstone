const H = require('./helpers');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, LevelFormat, HeadingLevel, BorderStyle,
  WidthType, ShadingType, VerticalAlign, PageNumber, TableOfContents,
  NAVY, TEAL, GOLD, MUTED, h1, h2, h3, body, bullet, caption, pageBreak, imagePara, dataTable
} = H;

// ════════════════════════════════════════════════════════════════════════════
// COVER PAGE
// ════════════════════════════════════════════════════════════════════════════
const coverPage = [
  new Paragraph({ spacing: { before: 2400 }, children: [] }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ text: "BLUESTOCK FINTECH", bold: true, size: 30, color: NAVY, characterSpacing: 40 })]
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: 200 },
    children: [new TextRun({ text: "Mutual Fund Analytics Platform", bold: true, size: 56, color: NAVY })]
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: 120, after: 600 },
    children: [new TextRun({ text: "Final Capstone Report", size: 32, color: TEAL, italics: true })]
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: 1200 },
    children: [new TextRun({ text: "End-to-End Data Engineering, ETL Pipeline,", size: 24, color: "444444" })]
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { after: 1200 },
    children: [new TextRun({ text: "Risk Analytics & Interactive Dashboard for Indian Mutual Funds", size: 24, color: "444444" })]
  }),
  new Paragraph({ spacing: { before: 1600 }, children: [] }),
  dataTable(
    ["Field", "Detail"],
    [
      ["Company", "Bluestock Fintech Pvt. Ltd."],
      ["Domain", "Mutual Fund / Fintech Analytics"],
      ["Project Type", "Individual Capstone (7-Day Sprint)"],
      ["Technologies", "Python, Pandas, NumPy, SciPy, SQLite, Matplotlib/Seaborn, Power BI / Tableau"],
      ["Data Sources", "AMFI India, mfapi.in, NSE/BSE Public Data"],
      ["Report Date", "June 2026"],
      ["Prepared By", "Intern / Data Analyst — Bluestock Fintech"],
    ],
    [2400, 6960]
  ),
  new Paragraph({ spacing: { before: 800 }, children: [] }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ text: "All data is sourced from publicly available AMFI India, mfapi.in and NSE/BSE information.", italics: true, size: 18, color: MUTED })]
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { after: 200 },
    children: [new TextRun({ text: "This report is for educational purposes only and does not constitute financial advice.", italics: true, size: 18, color: MUTED })]
  }),
  pageBreak(),
];

// ════════════════════════════════════════════════════════════════════════════
// TABLE OF CONTENTS
// ════════════════════════════════════════════════════════════════════════════
const tocPage = [
  h1("Table of Contents"),
  new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-2" }),
  pageBreak(),
];

// ════════════════════════════════════════════════════════════════════════════
// 1. EXECUTIVE SUMMARY
// ════════════════════════════════════════════════════════════════════════════
const execSummary = [
  h1("1. Executive Summary"),
  body("Bluestock Fintech commissioned this capstone project to build an end-to-end Mutual Fund Analytics Platform that consolidates fragmented AMFI data into a single, queryable database and surfaces it through an interactive dashboard. Over a seven-day sprint, the project covers the full data lifecycle: ingestion from public APIs, cleaning and schema design, exploratory analysis, performance and risk computation, dashboard construction, and advanced investor analytics."),
  body("The platform analyses 40 real mutual fund schemes spanning eight categories (Large Cap, Mid Cap, Small Cap, Flexi Cap, ELSS, Hybrid, Liquid and Index funds) across ten leading Indian AMCs, anchored to genuine AMFI data points such as SBI Mutual Fund's ₹12.50 lakh crore AUM and the industry's all-time-high SIP inflow of ₹31,002 crore in December 2025."),
  h2("1.1 Key Outcomes"),
  bullet("Built a 5-table star-schema SQLite database (dim_fund, dim_date, fact_nav, fact_transactions, fact_performance) covering 46,000+ NAV records and 47,000+ investor transactions."),
  bullet("Computed CAGR, Sharpe, Sortino, Alpha, Beta, Maximum Drawdown, Value-at-Risk (VaR) and Conditional VaR for all 40 schemes."),
  bullet("Identified Franklin MF ELSS Fund Direct Growth and Mirae MF ELSS Fund Direct Growth as the top-ranked schemes by composite score (88.4 and 87.9 out of 100 respectively), driven by strong 3-year returns (32.95% and 27.66%) and Sharpe ratios above 1.2."),
  bullet("Found that 10 of the 40 schemes posted negative 3-year returns, concentrated in Hybrid, Mid Cap and certain Large Cap / Flexi Cap funds — a critical signal for the fund scorecard."),
  bullet("Built a 4-page interactive dashboard (Industry Overview, Fund Performance, Investor Analytics, SIP & Market Trends) with slicers for Fund House, Category, State, and Date Range."),
  bullet("Discovered that 91.8% of high-frequency SIP investors show gaps exceeding 35 days between contributions — a significant churn-risk signal for AMC retention teams."),
  bullet("Flagged 3 equity schemes (HHI > 0.25) as sector-concentrated, primarily in Financials and IT — useful for portfolio diversification advice."),
  h2("1.2 Business Value"),
  body("The platform directly addresses Bluestock's five core problem statements: it unifies fragmented NAV/AUM/SIP data into one database (P1), enables side-by-side risk-adjusted fund comparison via the scorecard and dashboard (P2), benchmarks fund returns against Nifty 100 with computed tracking error (P3), surfaces demographic and geographic investor behaviour patterns (P4), and replaces static monthly PDF reporting with a self-service, slicer-driven dashboard (P5)."),
  pageBreak(),
];

module.exports = { coverPage, tocPage, execSummary };
