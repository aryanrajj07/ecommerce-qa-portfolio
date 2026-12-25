"""Parses Allure result JSON files into docs/data/last_run.json for the live dashboard."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "reports" / "allure-results"
OUT_FILE = ROOT / "docs" / "data" / "last_run.json"


def summarize() -> dict:
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    counts = {"passed": 0, "failed": 0, "broken": 0, "skipped": 0}
    total_duration_ms = 0
    tests: list[dict] = []

    latest_by_test: dict[str, dict] = {}
    if RESULTS_DIR.exists():
        for file in sorted(RESULTS_DIR.glob("*-result.json")):
            try:
                data = json.loads(file.read_text(encoding="utf-8"))
            except Exception:
                continue
            params_key = tuple(
                sorted((str(p.get("name", "")), str(p.get("value", ""))) for p in data.get("parameters", []))
            )
            key = (data.get("fullName") or data.get("name") or file.stem, params_key)
            prev = latest_by_test.get(key)
            if prev is None or (data.get("stop") or 0) >= (prev.get("stop") or 0):
                latest_by_test[key] = data

    for data in sorted(latest_by_test.values(), key=lambda d: d.get("fullName", "")):
        status = data.get("status", "skipped")
        counts[status] = counts.get(status, 0) + 1
        start = data.get("start") or 0
        stop = data.get("stop") or 0
        dur = max(0, stop - start)
        total_duration_ms += dur

        labels = {lbl.get("name"): lbl.get("value") for lbl in data.get("labels", [])}
        tests.append({
            "name": data.get("name", ""),
            "full_name": data.get("fullName", ""),
            "feature": labels.get("feature", "General"),
            "story": labels.get("story", ""),
            "status": status,
            "duration_ms": dur,
            "message": (data.get("statusDetails") or {}).get("message", "")[:240],
        })

    total = sum(counts.values())
    pass_rate = round((counts["passed"] / total) * 100, 1) if total else 0.0
    summary = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "total": total,
        "passed": counts["passed"],
        "failed": counts["failed"],
        "broken": counts["broken"],
        "skipped": counts["skipped"],
        "pass_rate": pass_rate,
        "total_duration_sec": round(total_duration_ms / 1000, 2),
        "tests": tests,
    }
    OUT_FILE.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_FILE}: {total} tests ({counts['passed']} passed, {pass_rate}%)")
    return summary


if __name__ == "__main__":
    summarize()
