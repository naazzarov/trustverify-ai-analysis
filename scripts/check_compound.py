"""Replay the December compound-fault challenge without model calls."""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from trustverify.benchmark import dump
from trustverify.core import load_rows, verify
from trustverify.study import file_digest, tasks_and_gold

PROFILES = ("numeric", "schema_numeric", "full")
PROTOCOL = ROOT / "docs/followup_protocol.md"
OUTPUT = ROOT / "results/compound_validation.json"


def candidates(gold):
    """Return the frozen cases and paths independently specified by the mutations."""
    key = min(gold["metrics"])
    baseline = gold["metrics"][key]
    chart_index = gold["chart"]["labels"].index(key)
    metric_path, chart_path = f"metrics.{key}", f"chart.{key}"
    new_value = baseline + max(3.25, abs(baseline) * 0.01)

    clean = copy.deepcopy(gold)
    clean["chart"]["labels"].reverse()
    clean["chart"]["values"].reverse()
    yield "clean", clean, []

    coherent = copy.deepcopy(gold)
    coherent["metrics"][key] = new_value
    coherent["chart"]["values"][chart_index] = new_value
    yield "consistent_wrong_value", coherent, sorted((metric_path, chart_path))

    compound = copy.deepcopy(gold)
    compound["metrics"][key] = new_value
    compound["unit"] = "incorrect unit"
    compound["rows_used"] += 1
    compound["chart"]["values"][chart_index] = baseline - max(5, abs(baseline) * 0.02)
    yield "four_field_fault", compound, sorted((metric_path, chart_path, "unit", "rows_used"))


def run():
    tasks, gold = tasks_and_gold(ROOT)
    if len({case["domain"] for case in tasks}) != 2:
        raise ValueError("Expected both synthetic and public tasks")
    cases = []
    for task in tasks:
        rows = load_rows(ROOT / task["data"])
        for condition, report, paths in candidates(gold[task["id"]]):
            checks = {}
            for profile in PROFILES:
                verdict = verify(rows, task["spec"], report, profile)
                observed = sorted({item["field"] for item in verdict["findings"]})
                checks[profile] = {
                    "verdict": verdict, "observed_paths": observed,
                    "exact_localization": observed == paths and verdict["status"] == ("fail" if paths else "pass"),
                }
            cases.append({
                "task_id": task["id"], "domain": task["domain"],
                "source_sha256": task["data_sha256"], "condition": condition,
                "candidate": report, "planted_paths": paths, "checks": checks,
            })
    conditions = ("clean", "consistent_wrong_value", "four_field_fault")
    summary = {}
    for profile in PROFILES:
        summary[profile] = {}
        for condition in conditions:
            group = [r["checks"][profile] for r in cases if r["condition"] == condition]
            summary[profile][condition] = {
                "n": len(group),
                "failed": sum(r["verdict"]["status"] == "fail" for r in group),
                "abstained": sum(r["verdict"]["status"] == "abstain" for r in group),
                "exact_localization": sum(r["exact_localization"] for r in group),
            }
    gold_files = ("data/gold.json", "data/public/gold.json")
    return {
        "experiment": "compound_structured_faults",
        "protocol_sha256": file_digest(PROTOCOL),
        "gold_sha256": {f: file_digest(ROOT / f) for f in gold_files},
        "task_count": len(tasks), "candidate_count": len(cases),
        "summary": summary, "cases": cases,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write a new evidence archive")
    args = parser.parse_args()
    results = run()
    if args.write:
        if OUTPUT.exists():
            raise SystemExit(f"Refusing to replace archived evidence: {OUTPUT}")
        dump(OUTPUT, results)
    elif results != json.loads(OUTPUT.read_text()):
        raise SystemExit("Recomputed compound-fault evidence differs from the archive.")
    for profile, by_condition in results["summary"].items():
        print(profile)
        for condition, scores in by_condition.items():
            n = scores["n"]
            print(f"  {condition}: {scores['failed']}/{n} fail; "
                  f"{scores['exact_localization']}/{n} exact; {scores['abstained']} abstain")


if __name__ == "__main__":
    main()
