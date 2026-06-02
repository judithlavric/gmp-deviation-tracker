"""
GMP Deviation & CAPA Report Generator
Produces a professional HTML report from deviation_log.csv.
Dependencies: pandas, json, pathlib, datetime only.
"""

import json
from datetime import date
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).parent / "deviation_log.csv"
OUTPUT_DIR = Path(__file__).parent / "output"
REPORT_FILE = OUTPUT_DIR / "deviation_report.html"
TODAY = date.today()

SEVERITY_COLOR = {
    "Critical": "#dc2626",
    "Major": "#d97706",
    "Minor": "#16a34a",
}

STATUS_COLOR = {
    "Open": "#dc2626",
    "Under Investigation": "#d97706",
    "CAPA Open": "#2563eb",
    "Closed": "#16a34a",
}


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_FILE, parse_dates=["date_detected", "capa_due_date", "capa_completed_date"])
    df["date_detected"] = pd.to_datetime(df["date_detected"]).dt.date
    df["capa_due_date"] = pd.to_datetime(df["capa_due_date"], errors="coerce").dt.date
    df["capa_completed_date"] = pd.to_datetime(df["capa_completed_date"], errors="coerce").dt.date
    return df


def fmt_date(val) -> str:
    if pd.isna(val) or val is None:
        return "—"
    return str(val)


# ── KPI Cards ────────────────────────────────────────────────────────────────

def kpi_cards(df: pd.DataFrame) -> str:
    total = len(df)
    open_criticals = ((df["severity"] == "Critical") & (df["status"] != "Closed")).sum()
    overdue_capas = (
        df["capa_due_date"].notna()
        & (df["capa_due_date"] < TODAY)
        & (df["status"] != "Closed")
    ).sum()
    closed = (df["status"] == "Closed").sum()
    closure_rate = round(closed / total * 100) if total else 0

    cards = [
        ("Total Deviations", total, "#2563eb", "All deviations recorded"),
        ("Open Criticals", open_criticals, "#dc2626", "Require immediate action"),
        ("Overdue CAPAs", overdue_capas, "#d97706", "Past due date, not closed"),
        ("Closure Rate", f"{closure_rate}%", "#16a34a", f"{closed} of {total} closed"),
    ]
    html = '<div class="kpi-grid">'
    for title, value, color, subtitle in cards:
        html += f"""
        <div class="kpi-card" style="border-top: 4px solid {color};">
            <div class="kpi-value" style="color:{color};">{value}</div>
            <div class="kpi-title">{title}</div>
            <div class="kpi-subtitle">{subtitle}</div>
        </div>"""
    html += "</div>"
    return html


# ── Deviation Log Table ───────────────────────────────────────────────────────

def deviation_table(df: pd.DataFrame) -> str:
    html = """
    <table>
        <thead>
            <tr>
                <th>ID</th><th>Date</th><th>Department</th><th>Process Step</th>
                <th>Type</th><th>Severity</th><th>Status</th><th>CAPA Due</th>
            </tr>
        </thead>
        <tbody>"""
    for _, row in df.iterrows():
        sev_color = SEVERITY_COLOR.get(row["severity"], "#6b7280")
        sta_color = STATUS_COLOR.get(row["status"], "#6b7280")
        html += f"""
            <tr>
                <td><code>{row['deviation_id']}</code></td>
                <td>{fmt_date(row['date_detected'])}</td>
                <td>{row['department']}</td>
                <td>{row['process_step']}</td>
                <td>{row['deviation_type']}</td>
                <td><span class="badge" style="background:{sev_color};">{row['severity']}</span></td>
                <td><span class="badge" style="background:{sta_color};">{row['status']}</span></td>
                <td>{fmt_date(row['capa_due_date'])}</td>
            </tr>"""
    html += "</tbody></table>"
    return html


# ── CSS Bar Chart helper ──────────────────────────────────────────────────────

def css_bar_chart(counts: dict, title: str, color: str = "#2563eb") -> str:
    if not counts:
        return ""
    max_val = max(counts.values())
    html = f'<div class="chart-container"><h3 class="chart-title">{title}</h3><div class="bar-chart">'
    for label, value in sorted(counts.items(), key=lambda x: -x[1]):
        pct = round(value / max_val * 100) if max_val else 0
        html += f"""
        <div class="bar-row">
            <div class="bar-label">{label}</div>
            <div class="bar-track">
                <div class="bar-fill" style="width:{pct}%; background:{color};"></div>
            </div>
            <div class="bar-count">{value}</div>
        </div>"""
    html += "</div></div>"
    return html


# ── Pie-style status distribution (CSS) ──────────────────────────────────────

def status_distribution(df: pd.DataFrame) -> str:
    counts = df["status"].value_counts().to_dict()
    total = sum(counts.values())
    html = '<div class="chart-container"><h3 class="chart-title">Deviations by Status</h3><div class="donut-chart">'
    for status, count in counts.items():
        color = STATUS_COLOR.get(status, "#6b7280")
        pct = round(count / total * 100) if total else 0
        html += f"""
        <div class="donut-item">
            <div class="donut-dot" style="background:{color};"></div>
            <div class="donut-label">{status}</div>
            <div class="donut-value">{count} <span class="donut-pct">({pct}%)</span></div>
        </div>"""
    html += "</div></div>"
    return html


# ── Overdue CAPA Alert Table ──────────────────────────────────────────────────

def overdue_capa_table(df: pd.DataFrame) -> str:
    mask = (
        df["capa_due_date"].notna()
        & (df["capa_due_date"] < TODAY)
        & (df["status"] != "Closed")
    )
    overdue = df[mask].copy()
    if overdue.empty:
        return '<p class="no-overdue">No overdue CAPAs at this time.</p>'

    overdue["days_overdue"] = overdue["capa_due_date"].apply(lambda d: (TODAY - d).days)
    html = """
    <table>
        <thead>
            <tr>
                <th>ID</th><th>Severity</th><th>Department</th>
                <th>CAPA Description</th><th>Due Date</th><th>Days Overdue</th>
            </tr>
        </thead>
        <tbody>"""
    for _, row in overdue.iterrows():
        sev_color = SEVERITY_COLOR.get(row["severity"], "#6b7280")
        html += f"""
            <tr class="overdue-row">
                <td><code>{row['deviation_id']}</code></td>
                <td><span class="badge" style="background:{sev_color};">{row['severity']}</span></td>
                <td>{row['department']}</td>
                <td>{str(row['capa_description'])[:90]}{"…" if len(str(row['capa_description'])) > 90 else ""}</td>
                <td>{fmt_date(row['capa_due_date'])}</td>
                <td><strong style="color:#dc2626;">{row['days_overdue']} days</strong></td>
            </tr>"""
    html += "</tbody></table>"
    return html


# ── Full HTML document ────────────────────────────────────────────────────────

def build_html(df: pd.DataFrame) -> str:
    dept_counts = df["department"].value_counts().to_dict()
    rc_counts = df["root_cause_category"].value_counts().to_dict()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>GMP Deviation & CAPA Report — {TODAY}</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f1f5f9; color: #1e293b; }}

  /* ── Header ── */
  .header {{ background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%); color: white; padding: 36px 48px 28px; }}
  .header-top {{ display: flex; justify-content: space-between; align-items: flex-start; }}
  .header h1 {{ font-size: 1.75rem; font-weight: 700; letter-spacing: -0.02em; }}
  .header .subtitle {{ opacity: 0.85; margin-top: 4px; font-size: 0.9rem; }}
  .header .meta {{ text-align: right; font-size: 0.8rem; opacity: 0.8; line-height: 1.7; }}
  .header .tag {{ display: inline-block; background: rgba(255,255,255,0.2); border-radius: 4px;
                  padding: 2px 8px; font-size: 0.75rem; margin-top: 8px; }}

  /* ── Layout ── */
  .main {{ max-width: 1200px; margin: 32px auto; padding: 0 24px 64px; }}
  .section {{ background: white; border-radius: 12px; box-shadow: 0 1px 4px rgba(0,0,0,0.08);
              padding: 28px 32px; margin-bottom: 28px; }}
  .section-title {{ font-size: 1.05rem; font-weight: 700; color: #1e3a5f;
                    border-bottom: 2px solid #e2e8f0; padding-bottom: 12px; margin-bottom: 20px; }}
  .section-title span {{ font-size: 0.75rem; font-weight: 500; background: #dbeafe;
                         color: #1d4ed8; padding: 2px 8px; border-radius: 12px; margin-left: 10px; }}

  /* ── KPI Cards ── */
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }}
  .kpi-card {{ background: white; border-radius: 10px; padding: 22px 24px;
               box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
  .kpi-value {{ font-size: 2.4rem; font-weight: 800; line-height: 1; }}
  .kpi-title {{ font-size: 0.9rem; font-weight: 600; color: #374151; margin-top: 6px; }}
  .kpi-subtitle {{ font-size: 0.75rem; color: #9ca3af; margin-top: 3px; }}

  /* ── Table ── */
  table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
  th {{ background: #f8fafc; color: #475569; font-weight: 600; text-align: left;
        padding: 10px 14px; border-bottom: 2px solid #e2e8f0; white-space: nowrap; }}
  td {{ padding: 10px 14px; border-bottom: 1px solid #f1f5f9; vertical-align: top; }}
  tr:hover td {{ background: #f8fafc; }}
  .overdue-row td {{ background: #fff7ed; }}
  code {{ font-family: monospace; font-size: 0.8rem; background: #f1f5f9;
          padding: 2px 5px; border-radius: 3px; }}

  /* ── Badges ── */
  .badge {{ display: inline-block; color: white; font-size: 0.73rem; font-weight: 600;
            padding: 3px 9px; border-radius: 12px; white-space: nowrap; }}

  /* ── Charts ── */
  .charts-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
  .chart-container {{ background: white; border-radius: 10px; padding: 24px 26px;
                      box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
  .chart-title {{ font-size: 0.95rem; font-weight: 700; color: #1e3a5f; margin-bottom: 18px; }}
  .bar-chart {{ display: flex; flex-direction: column; gap: 10px; }}
  .bar-row {{ display: flex; align-items: center; gap: 10px; }}
  .bar-label {{ width: 160px; font-size: 0.78rem; color: #374151; flex-shrink: 0; }}
  .bar-track {{ flex: 1; height: 18px; background: #f1f5f9; border-radius: 9px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 9px; transition: width 0.3s; }}
  .bar-count {{ width: 24px; font-size: 0.8rem; font-weight: 700; color: #374151; text-align: right; }}

  /* ── Donut-style list ── */
  .donut-chart {{ display: flex; flex-direction: column; gap: 12px; }}
  .donut-item {{ display: flex; align-items: center; gap: 10px; }}
  .donut-dot {{ width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; }}
  .donut-label {{ flex: 1; font-size: 0.82rem; color: #374151; }}
  .donut-value {{ font-size: 0.82rem; font-weight: 700; color: #1e293b; }}
  .donut-pct {{ font-weight: 400; color: #9ca3af; }}

  /* ── Alert banner ── */
  .alert-banner {{ background: #fff7ed; border-left: 4px solid #d97706;
                   border-radius: 0 8px 8px 0; padding: 12px 18px; margin-bottom: 20px;
                   font-size: 0.85rem; color: #92400e; font-weight: 500; }}
  .no-overdue {{ color: #16a34a; font-weight: 600; font-size: 0.9rem; }}

  /* ── Footer ── */
  .footer {{ text-align: center; padding: 32px; color: #94a3b8; font-size: 0.8rem; }}
  .footer a {{ color: #2563eb; text-decoration: none; font-weight: 600; }}
  .footer a:hover {{ text-decoration: underline; }}
</style>
</head>
<body>

<div class="header">
  <div class="header-top">
    <div>
      <h1>GMP Deviation &amp; CAPA Management Report</h1>
      <div class="subtitle">Biologics Manufacturing Site — Upstream Processing | Downstream Processing | Washing &amp; Dispensing</div>
      <div class="tag">CONFIDENTIAL — INTERNAL USE ONLY</div>
    </div>
    <div class="meta">
      Report Date: <strong>{TODAY}</strong><br/>
      System: GMP Deviation Tracker v1.0<br/>
      Standard: ICH Q10 / EU GMP Annex 11<br/>
      Prepared by: Quality Systems
    </div>
  </div>
</div>

<div class="main">

  <!-- KPIs -->
  <div style="margin-bottom: 28px;">
    {kpi_cards(df)}
  </div>

  <!-- Deviation Log -->
  <div class="section">
    <div class="section-title">
      Deviation Log
      <span>{len(df)} records</span>
    </div>
    {deviation_table(df)}
  </div>

  <!-- Charts -->
  <div class="charts-grid">
    {css_bar_chart(dept_counts, "Deviations by Department", "#2563eb")}
    {status_distribution(df)}
    {css_bar_chart(rc_counts, "Deviations by Root Cause Category", "#7c3aed")}
    {css_bar_chart(df["deviation_type"].value_counts().to_dict(), "Deviations by Type", "#0891b2")}
  </div>

  <!-- Overdue CAPAs -->
  <div class="section" style="margin-top: 28px;">
    <div class="section-title">Overdue CAPA Actions</div>
    <div class="alert-banner">
      &#9888;&nbsp; The following CAPA actions have passed their due date and remain open.
      Immediate review required by responsible department head and QA.
    </div>
    {overdue_capa_table(df)}
  </div>

</div>

<div class="footer">
  Generated by GMP Deviation Tracker &nbsp;|&nbsp;
  <a href="https://judithlavric.com" target="_blank">Judith Lavric</a>
  &nbsp;|&nbsp; judithlavric.com
</div>

</body>
</html>"""


def main():
    df = load_data()
    OUTPUT_DIR.mkdir(exist_ok=True)
    html = build_html(df)
    REPORT_FILE.write_text(html, encoding="utf-8")
    print(f"Report generated: {REPORT_FILE}")
    print(f"File size: {REPORT_FILE.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
