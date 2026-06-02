# GMP Deviation & CAPA Management System

A Python-based tool for tracking GMP deviations and CAPA actions in a clinical biologics manufacturing environment. Designed for quality systems professionals working under ICH Q10, EU GMP, and FDA 21 CFR Part 211 frameworks.

---

## Overview

This project simulates the deviation management workflow of a biologics manufacturing site covering three departments: **Upstream Processing (USP)**, **Downstream Processing (DSP)**, and **Washing & Dispensing (W&D)**.

It demonstrates how a GMP Documentation Specialist would:

- Maintain a structured deviation log with ALCOA+ principles
- Identify open Critical deviations requiring immediate escalation
- Track CAPA status and flag overdue actions
- Generate a professional compliance report for QA review

---

## Project Structure

```
gmp-deviation-tracker/
├── deviation_log.csv        # 15 realistic biologics manufacturing deviations
├── deviation_tracker.py     # Statistics engine + JSON findings export
├── report_generator.py      # Professional HTML report builder
├── output/
│   ├── findings_summary.json
│   └── deviation_report.html
└── README.md
```

---

## Sample Data

`deviation_log.csv` contains 15 realistic deviations from a biologics site, covering:

| Deviation Type | Examples |
|---|---|
| Process Deviation | Inoculation density OOS, UF/DF TMP spike, formulation hold time exceeded |
| Out-of-Spec Result | HCP level >spec, osmolality failure, SEC-HPLC aggregation at stability |
| Equipment Malfunction | Viral filter pressure limit breach, ÄKTA UV detector failure |
| Documentation Error | Back-filled logbook data, wrong SOP revision referenced |
| GDP Violation | Missing operator signature, late batch record entries |
| Labeling Error | Incorrect concentration, wrong batch number on secondary packaging |

Severity classifications follow the ICH Q10 risk-based approach: **Critical** (potential patient safety/regulatory impact), **Major** (significant quality impact), **Minor** (low risk, process improvement required).

---

## Features

### `deviation_tracker.py`

- Loads and parses `deviation_log.csv`
- Computes deviation statistics: by severity, status, department, root cause, and type
- Identifies **overdue CAPAs** — due date passed, status not Closed
- Flags **open Critical deviations** requiring immediate QA attention
- Exports a structured `findings_summary.json`

### `report_generator.py`

- Generates a professional **HTML compliance report** with no external dependencies
- KPI dashboard: Total Deviations, Open Criticals, Overdue CAPAs, Closure Rate
- Color-coded deviation log table (Critical = red, Major = amber, Minor = green)
- Pure CSS bar charts: deviations by department, root cause, and type
- Status distribution panel
- Overdue CAPA alert table with days-overdue calculation

---

## Quick Start

**Requirements:** Python 3.10+ and `pandas`

```bash
pip install pandas
```

```bash
# Generate findings summary (JSON)
python3 deviation_tracker.py

# Generate HTML report
python3 report_generator.py
```

Open `output/deviation_report.html` in any browser to view the report.

---

## Sample Output

**Tracker console output:**

```
Deviation Tracker — Report Date: 2026-06-02
  Total deviations    : 15
  Closure rate        : 60.0%
  By severity         : {'Major': 8, 'Critical': 4, 'Minor': 3}
  By status           : {'Closed': 9, 'CAPA Open': 3, 'Open': 2, 'Under Investigation': 1}
  Open Criticals      : 2
  Overdue CAPAs       : 6
```

**HTML report sections:**

- KPI cards with colour-coded metrics
- Full deviation log table with severity and status badges
- Deviation distribution charts (CSS, no external libraries)
- Overdue CAPA alert table with days overdue

---

## GMP Compliance Context

This tool reflects the documentation and quality systems competencies required in regulated biologics manufacturing:

- **ICH Q10** — Pharmaceutical Quality System: CAPA lifecycle management
- **EU GMP Chapter 8** — Complaints and Product Recall, deviation handling
- **21 CFR Part 211** — Current GMP for finished pharmaceuticals
- **ALCOA+ principles** — Attributable, Legible, Contemporaneous, Original, Accurate, plus Complete, Consistent, Enduring, Available

---

## Dependencies

| Package | Purpose |
|---|---|
| `pandas` | Data loading and manipulation |
| `json` | JSON export |
| `pathlib` | File path handling |
| `datetime` | Date calculations and overdue logic |

No matplotlib, plotly, or other visualisation libraries required. All charts are built with pure HTML and CSS.

---

## Author

**Judith Lavric** — GMP Documentation Specialist  
[judithlavric.com](https://judithlavric.com)

---

*This project is part of a GMP documentation portfolio demonstrating practical quality systems knowledge for clinical biologics manufacturing roles.*
