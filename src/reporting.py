"""Result files for an eval run. Rows are appended as each test finishes, so a crash keeps partial results."""
import csv
import json
from pathlib import Path

METRICS = ["correctness", "relevance", "faithfulness", "similarity", "latency_s"]


def append_row(csv_path: Path, row: dict) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    new = not csv_path.exists()
    with open(csv_path, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        if new:
            w.writeheader()
        w.writerow(row)


def summarize(rows: list[dict]) -> dict:
    """Mean of each metric over rows that were actually judged, plus overall pass rate."""
    if not rows:
        return {}
    judged = [r for r in rows if int(r.get("judged", 1)) and not r.get("judge_error") and r.get("answer", "").strip()]
    summary = {m: round(sum(float(r[m]) for r in judged) / len(judged), 3) if judged else None for m in METRICS}
    summary["cases"] = len(rows)
    summary["judged"] = len(judged)
    summary["pass_rate"] = round(sum(int(r["passed"]) for r in rows) / len(rows), 3)
    return summary


def write_summary(path: Path, rows: list[dict]) -> dict:
    summary = summarize(rows)
    if summary:
        path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
