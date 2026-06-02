"""
GMP Deviation Tracker
Loads deviation_log.csv, computes statistics, flags overdue CAPAs and
open critical deviations, and exports a findings summary to JSON.
"""

import json
from datetime import date
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).parent / "deviation_log.csv"
OUTPUT_FILE = Path(__file__).parent / "output" / "findings_summary.json"
TODAY = date.today()


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date_detected", "capa_due_date", "capa_completed_date"])
    df["date_detected"] = pd.to_datetime(df["date_detected"]).dt.date
    df["capa_due_date"] = pd.to_datetime(df["capa_due_date"], errors="coerce").dt.date
    df["capa_completed_date"] = pd.to_datetime(df["capa_completed_date"], errors="coerce").dt.date
    return df


def compute_statistics(df: pd.DataFrame) -> dict:
    total = len(df)
    closed = (df["status"] == "Closed").sum()
    closure_rate = round(closed / total * 100, 1) if total else 0

    by_severity = df["severity"].value_counts().to_dict()
    by_status = df["status"].value_counts().to_dict()
    by_department = df["department"].value_counts().to_dict()
    by_root_cause = df["root_cause_category"].value_counts().to_dict()
    by_type = df["deviation_type"].value_counts().to_dict()

    return {
        "total_deviations": total,
        "closed_deviations": int(closed),
        "closure_rate_pct": closure_rate,
        "by_severity": {k: int(v) for k, v in by_severity.items()},
        "by_status": {k: int(v) for k, v in by_status.items()},
        "by_department": {k: int(v) for k, v in by_department.items()},
        "by_root_cause": {k: int(v) for k, v in by_root_cause.items()},
        "by_deviation_type": {k: int(v) for k, v in by_type.items()},
    }


def identify_overdue_capas(df: pd.DataFrame) -> list[dict]:
    """CAPAs are overdue when due date has passed and status is not Closed."""
    mask = (
        df["capa_due_date"].notna()
        & (df["capa_due_date"] < TODAY)
        & (df["status"] != "Closed")
    )
    overdue = df[mask].copy()
    overdue["days_overdue"] = overdue["capa_due_date"].apply(
        lambda d: (TODAY - d).days if pd.notna(d) else None
    )
    cols = ["deviation_id", "department", "severity", "status", "capa_due_date", "days_overdue", "description"]
    return overdue[cols].to_dict(orient="records")


def flag_open_criticals(df: pd.DataFrame) -> list[dict]:
    mask = (df["severity"] == "Critical") & (df["status"] != "Closed")
    cols = ["deviation_id", "date_detected", "department", "process_step", "description", "status"]
    return df[mask][cols].to_dict(orient="records")


def build_summary(df: pd.DataFrame) -> dict:
    stats = compute_statistics(df)
    overdue_capas = identify_overdue_capas(df)
    open_criticals = flag_open_criticals(df)

    summary = {
        "report_date": str(TODAY),
        "statistics": stats,
        "open_critical_deviations": {
            "count": len(open_criticals),
            "items": open_criticals,
        },
        "overdue_capas": {
            "count": len(overdue_capas),
            "items": overdue_capas,
        },
    }
    return summary


def main():
    df = load_data(DATA_FILE)
    summary = build_summary(df)

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    with open(OUTPUT_FILE, "w") as f:
        json.dump(summary, f, indent=2, default=str)

    print(f"Deviation Tracker — Report Date: {summary['report_date']}")
    print(f"  Total deviations    : {summary['statistics']['total_deviations']}")
    print(f"  Closure rate        : {summary['statistics']['closure_rate_pct']}%")
    print(f"  By severity         : {summary['statistics']['by_severity']}")
    print(f"  By status           : {summary['statistics']['by_status']}")
    print(f"  Open Criticals      : {summary['open_critical_deviations']['count']}")
    print(f"  Overdue CAPAs       : {summary['overdue_capas']['count']}")
    print(f"\nFindings summary exported to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
