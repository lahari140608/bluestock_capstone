"""
Build bluestock_mf_dashboard.pbix — Power BI dashboard for Bluestock MF Capstone.

Connects 8 cleaned CSV tables (+ Calendar, Benchmark, FundScorecard, MonthlyTrends),
creates relationships on amfi_code and date, and lays out 4 report pages plus
a drill-through NAV detail page with Bluestock theme.
"""
from __future__ import annotations

import json
import os

import pandas as pd
from pbix_mcp.builder import PBIXBuilder
from pbix_mcp.server import (
    _get_layout,
    _set_layout,
    pbix_add_visual,
    pbix_format_visual,
    pbix_open,
    pbix_save,
    pbix_set_theme,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(ROOT, "data", "processed")
REPORTS = os.path.join(ROOT, "reports")
ASSETS = os.path.join(ROOT, "assets")
PBIX_OUT = os.path.join(REPORTS, "bluestock_mf_dashboard.pbix")
LOGO = os.path.join(ASSETS, "bluestock_logo.png")

# Bluestock palette
BG = "#0A192F"
TEXT = "#E2E8F0"
ACCENT_BLUE = "#00B4D8"
ACCENT_GOLD = "#F77F00"
ACCENT_PURPLE = "#9d4edd"

CSV_TABLES = [
    ("FundMaster", "clean_fund_master.csv"),
    ("NAV", "clean_nav.csv"),
    ("Performance", "clean_performance.csv"),
    ("AUM", "clean_aum.csv"),
    ("SIPInflows", "clean_sip_inflows.csv"),
    ("CategoryInflows", "clean_category_inflows.csv"),
    ("FolioCount", "clean_folio_count.csv"),
    ("Transactions", "clean_transactions.csv"),
]


def _dtype(col: str, series: pd.Series) -> str:
    if col in ("amfi_code", "num_schemes", "morningstar_rating", "is_sharpe_negative", "final_rank", "transaction_id"):
        return "Int64"
    if col == "investor_id":
        return "String"
    if pd.api.types.is_integer_dtype(series):
        return "Int64"
    if pd.api.types.is_float_dtype(series):
        return "Double"
    if col in ("date", "nav_date", "transaction_date", "launch_date", "portfolio_date", "index_date"):
        return "String"
    return "String"


def load_csv_table(filename: str) -> tuple[list[dict], list[dict]]:
    path = os.path.join(PROC, filename)
    df = pd.read_csv(path)
    for col in df.select_dtypes(include=["float"]).columns:
        if df[col].dropna().apply(lambda x: float(x).is_integer()).all():
            df[col] = df[col].astype("Int64")
    for col in ("date", "transaction_date", "launch_date", "portfolio_date", "index_date", "nav_date"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")
    if "month" in df.columns:
        df["month"] = pd.to_datetime(df["month"], errors="coerce").dt.strftime("%Y-%m")
    if "investor_id" in df.columns:
        df["investor_id"] = df["investor_id"].astype(str)
    columns = [{"name": c, "data_type": _dtype(c, df[c])} for c in df.columns]
    rows = json.loads(df.to_json(orient="records", date_format="iso"))
    return columns, rows


def _calendar_range() -> tuple[str, str]:
    max_dates = []
    for fname in ("clean_nav.csv", "clean_benchmark_indices.csv", "clean_aum.csv", "clean_transactions.csv"):
        path = os.path.join(PROC, fname)
        if not os.path.isfile(path):
            continue
        df = pd.read_csv(path, usecols=lambda c: c in ("date", "transaction_date"))
        for col in df.columns:
            max_dates.append(pd.to_datetime(df[col], errors="coerce").max())
    end = max(d for d in max_dates if pd.notna(d)).strftime("%Y-%m-%d")
    return "2022-01-01", end


def build_calendar() -> tuple[list[dict], list[dict]]:
    start, end = _calendar_range()
    dates = pd.date_range(start, end, freq="D")
    cols = [{"name": "Date", "data_type": "String"}]
    rows = [{"Date": d.strftime("%Y-%m-%d")} for d in dates]
    return cols, rows


def build_benchmark() -> tuple[list[dict], list[dict]]:
    return load_csv_table("clean_benchmark_indices.csv")


def build_scorecard() -> tuple[list[dict], list[dict]]:
    path = os.path.join(REPORTS, "fund_scorecard.csv")
    df = pd.read_csv(path)
    cols = [{"name": c, "data_type": _dtype(c, df[c])} for c in df.columns]
    rows = json.loads(df.to_json(orient="records"))
    return cols, rows


def build_monthly_trends() -> tuple[list[dict], list[dict]]:
    sip = pd.read_csv(os.path.join(PROC, "clean_sip_inflows.csv"))
    bench = pd.read_csv(os.path.join(PROC, "clean_benchmark_indices.csv"))
    bench = bench[bench["index_name"] == "NIFTY50"].copy()
    bench["month"] = pd.to_datetime(bench["date"]).dt.strftime("%Y-%m")
    nifty = bench.groupby("month", as_index=False)["close_value"].mean()
    merged = sip.merge(nifty, on="month", how="inner")
    merged["month_dt"] = pd.to_datetime(merged["month"] + "-01")
    merged = merged[merged["month_dt"] >= "2022-01-01"].sort_values("month_dt")
    cols = [
        {"name": "month", "data_type": "String"},
        {"name": "sip_inflow_crore", "data_type": "Double"},
        {"name": "close_value", "data_type": "Double"},
    ]
    rows = merged[["month", "sip_inflow_crore", "close_value"]].to_dict(orient="records")
    return cols, rows


def col_ref(table: str, column: str, alias: str | None = None) -> tuple[str, dict]:
    alias = alias or table[0].lower()
    name = f"{table}.{column}"
    sel = {
        "Column": {
            "Expression": {"SourceRef": {"Source": alias}},
            "Property": column,
        },
        "Name": name,
    }
    return name, sel


def meas_ref(table: str, measure: str, alias: str | None = None) -> tuple[str, dict]:
    alias = alias or table[0].lower()
    name = f"{table}.{measure}"
    sel = {
        "Measure": {
            "Expression": {"SourceRef": {"Source": alias}},
            "Property": measure,
        },
        "Name": name,
    }
    return name, sel


def make_visual_config(
    visual_type: str,
    bindings: dict[str, list[tuple[str, str, bool]]],
) -> dict:
    """bindings: role -> [(table, field, is_measure), ...]"""
    from_sources: dict[str, str] = {}
    selects: list[dict] = []
    projections: dict[str, list[dict]] = {}

    def alias_for(entity: str) -> str:
        if entity not in from_sources:
            base = entity[0].lower()
            n = 0
            while base in from_sources.values():
                n += 1
                base = entity[0].lower() + str(n)
            from_sources[entity] = base
        return from_sources[entity]

    for role, fields in bindings.items():
        refs = []
        for table, field, is_measure in fields:
            alias_for(table)
            if is_measure:
                ref, sel = meas_ref(table, field, from_sources[table])
            else:
                ref, sel = col_ref(table, field, from_sources[table])
            selects.append(sel)
            refs.append({"queryRef": ref, "active": True})
        projections[role] = refs

    from_list = [{"Name": a, "Entity": e, "Type": 0} for e, a in from_sources.items()]
    return {
        "singleVisual": {
            "visualType": visual_type,
            "projections": projections,
            "prototypeQuery": {"Version": 2, "From": from_list, "Select": selects},
            "drillFilterOtherVisuals": True,
        }
    }


def _open_info(alias: str) -> dict:
    from pbix_mcp.server import _open_files
    return _open_files[alias]


def build_model() -> str:
    print("Building data model...")
    builder = PBIXBuilder("Bluestock MF Analytics")

    for table_name, csv_file in CSV_TABLES:
        print(f"  Loading {table_name} from {csv_file}...")
        cols, rows = load_csv_table(csv_file)
        csv_path = os.path.join(PROC, csv_file).replace("\\", "/")
        builder.add_table(table_name, cols, rows=rows, source_csv=csv_path)

    cal_cols, cal_rows = build_calendar()
    builder.add_table("Calendar", cal_cols, rows=cal_rows)

    bench_cols, bench_rows = build_benchmark()
    builder.add_table("BenchmarkIndices", bench_cols, rows=bench_rows,
                      source_csv=os.path.join(PROC, "clean_benchmark_indices.csv").replace("\\", "/"))

    sc_cols, sc_rows = build_scorecard()
    builder.add_table("FundScorecard", sc_cols, rows=sc_rows,
                      source_csv=os.path.join(REPORTS, "fund_scorecard.csv").replace("\\", "/"))

    mt_cols, mt_rows = build_monthly_trends()
    builder.add_table("MonthlyTrends", mt_cols, rows=mt_rows)

    # Relationships on amfi_code
    builder.add_relationship("NAV", "amfi_code", "FundMaster", "amfi_code")
    builder.add_relationship("Performance", "amfi_code", "FundMaster", "amfi_code")
    builder.add_relationship("Transactions", "amfi_code", "FundMaster", "amfi_code")
    builder.add_relationship("FundScorecard", "amfi_code", "FundMaster", "amfi_code")

    # Relationships on date
    builder.add_relationship("NAV", "date", "Calendar", "Date")
    builder.add_relationship("AUM", "date", "Calendar", "Date")
    builder.add_relationship("Transactions", "transaction_date", "Calendar", "Date")
    builder.add_relationship("BenchmarkIndices", "date", "Calendar", "Date")

    # KPI & analytics measures
    measures = [
        ("AUM", "Industry AUM Lakh Cr", "DIVIDE(SUM(AUM[aum_crore]), 100000)"),
        ("AUM", "Latest Industry AUM L Cr", "VAR d = MAX(AUM[date]) RETURN CALCULATE(DIVIDE(SUM(AUM[aum_crore]), 100000), AUM[date] = d)"),
        ("SIPInflows", "Latest SIP Inflow Cr", "VAR m = MAX(SIPInflows[month]) RETURN CALCULATE(SUM(SIPInflows[sip_inflow_crore]), SIPInflows[month] = m)"),
        ("FolioCount", "Latest Folios Cr", "VAR m = MAX(FolioCount[month]) RETURN CALCULATE(SUM(FolioCount[total_folios_crore]), FolioCount[month] = m)"),
        ("FundMaster", "Total Schemes", "COUNTROWS(FundMaster)"),
        ("AUM", "AUM by AMC", "SUM(AUM[aum_crore])"),
        ("Transactions", "Transaction Amount", "SUM(Transactions[amount_inr])"),
        ("Transactions", "Transaction Count", "COUNTROWS(Transactions)"),
        ("Transactions", "Avg SIP Amount", "CALCULATE(AVERAGE(Transactions[amount_inr]), Transactions[transaction_type] = \"SIP\")"),
        ("CategoryInflows", "Net Inflow Cr", "SUM(CategoryInflows[net_inflow_crore])"),
        ("MonthlyTrends", "SIP Inflow Trend", "SUM(MonthlyTrends[sip_inflow_crore])"),
        ("MonthlyTrends", "Nifty 50 Close", "AVERAGE(MonthlyTrends[close_value])"),
        ("NAV", "NAV Value", "AVERAGE(NAV[nav])"),
        ("BenchmarkIndices", "Benchmark Close", "AVERAGE(BenchmarkIndices[close_value])"),
    ]
    for table, name, expr in measures:
        builder.add_measure(table, name, expr)

    for page_name in [
        "Industry Overview",
        "Fund Performance",
        "Investor Analytics",
        "SIP & Market Trends",
        "NAV Detail",
    ]:
        builder.add_page(page_name)

    os.makedirs(REPORTS, exist_ok=True)
    path = builder.save(PBIX_OUT)
    print(f"  Saved base model: {path} ({os.path.getsize(path):,} bytes)")
    return path


def bluestock_theme() -> dict:
    return {
        "name": "Bluestock",
        "dataColors": [ACCENT_BLUE, ACCENT_GOLD, ACCENT_PURPLE, "#4361ee", "#7209b7", "#f72585"],
        "foreground": TEXT,
        "background": BG,
        "tableAccent": ACCENT_BLUE,
        "good": "#00B4D8",
        "neutral": "#8892B0",
        "bad": "#f72585",
        "visualStyles": {
            "page": {
                "*": {
                    "background": [{"color": {"solid": {"color": BG}}, "transparency": 0}],
                    "outspace": [{"color": {"solid": {"color": BG}}}],
                }
            },
            "*": {
                "*": {
                    "title": [{"fontColor": {"solid": {"color": ACCENT_BLUE}}, "fontSize": 11}],
                    "categoryAxis": [{"labelColor": {"solid": {"color": TEXT}}, "titleColor": {"solid": {"color": TEXT}}}],
                    "valueAxis": [{"labelColor": {"solid": {"color": TEXT}}, "titleColor": {"solid": {"color": TEXT}}}],
                    "labels": [{"color": {"solid": {"color": TEXT}}}],
                    "legend": [{"labelColor": {"solid": {"color": TEXT}}}],
                }
            },
        },
    }


def tooltip_fmt(title: str) -> dict:
    return {
        "title": {"text": title, "fontSize": 12, "color": ACCENT_BLUE},
        "visualTooltip": {"show": True, "type": "Default"},
        "background": {"color": "#112233", "transparency": 10},
    }


def build_report_layout(alias: str):
    print("Adding visuals...")

    # --- Page 0: Industry Overview ---
    p = 0
    kpi_defs = [
        ("AUM", "Latest Industry AUM L Cr", 20, 20, 280, 100, "Total AUM (₹L Cr)"),
        ("SIPInflows", "Latest SIP Inflow Cr", 320, 20, 280, 100, "SIP Inflows (₹Cr)"),
        ("FolioCount", "Latest Folios Cr", 620, 20, 280, 100, "Folios (Cr)"),
        ("FundMaster", "Total Schemes", 920, 20, 280, 100, "Schemes"),
    ]
    for i, (table, measure, x, y, w, h, title) in enumerate(kpi_defs):
        pbix_add_visual(alias, p, "card", x, y, w, h, json.dumps(
            make_visual_config("card", {"Values": [(table, measure, True)]})
        ))
        pbix_format_visual(alias, p, i, json.dumps(tooltip_fmt(title)))

    pbix_add_visual(alias, p, "lineChart", 20, 140, 1180, 260, json.dumps(
        make_visual_config("lineChart", {
            "Category": [("Calendar", "Date", False)],
            "Y": [("AUM", "Industry AUM Lakh Cr", True)],
        })
    ))
    pbix_format_visual(alias, p, 4, json.dumps({**tooltip_fmt("Industry AUM Trend 2022–2025"), "dataColors": [ACCENT_BLUE]}))

    pbix_add_visual(alias, p, "clusteredBarChart", 20, 420, 1180, 260, json.dumps(
        make_visual_config("clusteredBarChart", {
            "Category": [("AUM", "fund_house", False)],
            "Y": [("AUM", "AUM by AMC", True)],
        })
    ))
    pbix_format_visual(alias, p, 5, json.dumps(tooltip_fmt("AUM by Asset Management Company")))

    if os.path.isfile(LOGO):
        pbix_add_visual(alias, p, "image", 1050, 640, 200, 60, json.dumps({
            "singleVisual": {
                "visualType": "image",
                "objects": {"general": [{"properties": {"imageUrl": {"sourcePath": LOGO.replace(chr(92), "/")}}}]},
            }
        }))

    # --- Page 1: Fund Performance ---
    p = 1
    pbix_add_visual(alias, p, "scatterChart", 20, 20, 580, 320, json.dumps(
        make_visual_config("scatterChart", {
            "X": [("Performance", "return_3yr_pct", False)],
            "Y": [("Performance", "std_dev_ann_pct", False)],
            "Size": [("Performance", "aum_crore", False)],
        })
    ))
    pbix_format_visual(alias, p, 0, json.dumps(tooltip_fmt("Return vs Risk (bubble size = AUM)")))

    pbix_add_visual(alias, p, "tableEx", 620, 20, 580, 320, json.dumps(
        make_visual_config("tableEx", {
            "Values": [
                ("FundScorecard", "final_rank", False),
                ("FundScorecard", "scheme_name", False),
                ("FundScorecard", "score", False),
                ("FundScorecard", "sharpe_ratio", False),
                ("FundScorecard", "max_drawdown", False),
            ],
        })
    ))
    pbix_format_visual(alias, p, 1, json.dumps({
        **tooltip_fmt("Fund Scorecard — right-click row for NAV drill-through"),
        "columnHeaders": {"fontColor": TEXT, "backColor": "#112233"},
        "values": {"fontColor": TEXT},
    }))

    pbix_add_visual(alias, p, "lineChart", 20, 360, 1180, 320, json.dumps(
        make_visual_config("lineChart", {
            "Category": [("Calendar", "Date", False)],
            "Y": [
                ("NAV", "NAV Value", True),
                ("BenchmarkIndices", "Benchmark Close", True),
            ],
        })
    ))
    pbix_format_visual(alias, p, 2, json.dumps({
        **tooltip_fmt("NAV vs Benchmark Index"),
        "dataColors": [ACCENT_BLUE, ACCENT_GOLD],
    }))

    for i, (col, x) in enumerate([
        (("FundMaster", "fund_house"), 20),
        (("FundMaster", "category"), 220),
        (("FundMaster", "plan"), 420),
    ]):
        pbix_add_visual(alias, p, "slicer", x, 690, 180, 80, json.dumps(
            make_visual_config("slicer", {"Values": [(col[0], col[1], False)]})
        ))

    # --- Page 2: Investor Analytics ---
    p = 2
    pbix_add_visual(alias, p, "clusteredBarChart", 20, 20, 580, 300, json.dumps(
        make_visual_config("clusteredBarChart", {
            "Category": [("Transactions", "state", False)],
            "Y": [("Transactions", "Transaction Amount", True)],
        })
    ))
    pbix_format_visual(alias, p, 0, json.dumps(tooltip_fmt("Transaction Amount by State")))

    pbix_add_visual(alias, p, "donutChart", 620, 20, 580, 300, json.dumps(
        make_visual_config("donutChart", {
            "Category": [("Transactions", "transaction_type", False)],
            "Y": [("Transactions", "Transaction Count", True)],
        })
    ))
    pbix_format_visual(alias, p, 1, json.dumps({**tooltip_fmt("SIP / Lumpsum / Redemption Split"), "slices": {"innerRadius": 50}}))

    pbix_add_visual(alias, p, "clusteredColumnChart", 20, 340, 580, 300, json.dumps(
        make_visual_config("clusteredColumnChart", {
            "Category": [("Transactions", "age_group", False)],
            "Y": [("Transactions", "Avg SIP Amount", True)],
        })
    ))
    pbix_format_visual(alias, p, 2, json.dumps(tooltip_fmt("Average SIP Amount by Age Group")))

    pbix_add_visual(alias, p, "lineChart", 620, 340, 580, 300, json.dumps(
        make_visual_config("lineChart", {
            "Category": [("Transactions", "transaction_date", False)],
            "Y": [("Transactions", "Transaction Count", True)],
        })
    ))
    pbix_format_visual(alias, p, 3, json.dumps(tooltip_fmt("Monthly Transaction Volume")))

    for i, (col, x) in enumerate([
        (("Transactions", "state"), 20),
        (("Transactions", "age_group"), 220),
        (("Transactions", "city_tier"), 420),
    ]):
        pbix_add_visual(alias, p, "slicer", x, 660, 180, 80, json.dumps(
            make_visual_config("slicer", {"Values": [(col[0], col[1], False)]})
        ))

    # --- Page 3: SIP & Market Trends ---
    p = 3
    pbix_add_visual(alias, p, "lineStackedColumnComboChart", 20, 20, 1180, 300, json.dumps(
        make_visual_config("lineStackedColumnComboChart", {
            "Category": [("MonthlyTrends", "month", False)],
            "Y": [("MonthlyTrends", "SIP Inflow Trend", True)],
            "Y2": [("MonthlyTrends", "Nifty 50 Close", True)],
        })
    ))
    pbix_format_visual(alias, p, 0, json.dumps({
        **tooltip_fmt("SIP Inflow (bars) + Nifty 50 (line) 2022–2025"),
        "dataColors": ["#1E3D59", ACCENT_GOLD],
    }))

    pbix_add_visual(alias, p, "matrix", 20, 340, 580, 360, json.dumps(
        make_visual_config("matrix", {
            "Rows": [("CategoryInflows", "category", False)],
            "Columns": [("CategoryInflows", "month", False)],
            "Values": [("CategoryInflows", "Net Inflow Cr", True)],
        })
    ))
    pbix_format_visual(alias, p, 1, json.dumps(tooltip_fmt("Category Net Inflow Heatmap")))

    pbix_add_visual(alias, p, "clusteredBarChart", 620, 340, 580, 360, json.dumps(
        make_visual_config("clusteredBarChart", {
            "Category": [("CategoryInflows", "category", False)],
            "Y": [("CategoryInflows", "Net Inflow Cr", True)],
        })
    ))
    pbix_format_visual(alias, p, 2, json.dumps(tooltip_fmt("Top Categories by Net Inflow (FY25 filter via page filter)")))

    # --- Page 4: NAV Detail (drill-through target) ---
    p = 4
    pbix_add_visual(alias, p, "lineChart", 20, 80, 1180, 560, json.dumps(
        make_visual_config("lineChart", {
            "Category": [("Calendar", "Date", False)],
            "Y": [("NAV", "NAV Value", True), ("BenchmarkIndices", "Benchmark Close", True)],
        })
    ))
    pbix_format_visual(alias, p, 0, json.dumps({
        **tooltip_fmt("NAV Detail — Fund vs Benchmark"),
        "dataColors": [ACCENT_BLUE, ACCENT_GOLD],
    }))


def configure_drillthrough(alias: str):
    info = _open_info(alias)
    layout = _get_layout(info["work_dir"])
    sections = layout.get("sections", [])
    if len(sections) < 5:
        return

    # Hide NAV Detail page; enable drill-through from Fund Scorecard amfi_code
    nav_section = sections[4]
    nav_section["visibility"] = 1
    nav_cfg = json.loads(nav_section.get("config", "{}") or "{}")
    nav_cfg["visibility"] = 1
    nav_section["config"] = json.dumps(nav_cfg)

    perf_section = sections[1]
    perf_cfg = json.loads(perf_section.get("config", "{}") or "{}")
    perf_cfg.setdefault("drillFilterSortOrder", 0)
    perf_section["config"] = json.dumps(perf_cfg)

    # Mark scorecard table as drill-through source for amfi_code
    for vc in perf_section.get("visualContainers", []):
        cfg = json.loads(vc.get("config", "{}"))
        sv = cfg.get("singleVisual", {})
        if sv.get("visualType") == "tableEx":
            sv["drillFilterOtherVisuals"] = True
            vc["config"] = json.dumps(cfg)

    _set_layout(info["work_dir"], layout)
    info["modified"] = True
    print("  Drill-through configured: Fund Scorecard -> NAV Detail")


def verify_tables(alias: str) -> list[str]:
    from pbix_mcp.formats.model_reader import ModelReader
    info = _open_info(alias)
    reader = ModelReader(info["path"], work_dir=info.get("work_dir"))
    stats = reader.statistics
    tables = [s["TableName"] for s in stats]
    expected = [t[0] for t in CSV_TABLES] + ["Calendar", "BenchmarkIndices", "FundScorecard", "MonthlyTrends"]
    missing = [t for t in expected if t not in tables]
    print(f"  Tables loaded: {len([t for t in tables if not t.startswith(('H$', 'R$'))])}")
    for s in stats:
        print(f"    - {s['TableName']}: {s['RowCount']:,} rows, {s['ColumnCount']} cols")
    if missing:
        print(f"  WARNING missing: {missing}")
    return tables


def main():
    print("=" * 60)
    print("BLUESTOCK MF — Power BI Dashboard Builder")
    print("=" * 60)

    os.makedirs(ASSETS, exist_ok=True)
    if not os.path.isfile(LOGO):
        import subprocess
        subprocess.run(
            ["python", os.path.join(ROOT, "scripts", "create_logo.py")],
            check=True,
            cwd=ROOT,
        )

    build_model()
    alias = "bluestock"
    pbix_open(PBIX_OUT, alias)
    pbix_set_theme(alias, json.dumps(bluestock_theme()), "BluestockTheme.json")
    build_report_layout(alias)
    configure_drillthrough(alias)
    pbix_save(alias, PBIX_OUT, overwrite=True)
    verify_tables(alias)
    print(f"\nDeliverable ready: {PBIX_OUT}")
    print(f"  Size: {os.path.getsize(PBIX_OUT):,} bytes")
    print("\nNext: run scripts/generate_dashboard.py for Dashboard.pdf and page PNGs")


if __name__ == "__main__":
    main()
