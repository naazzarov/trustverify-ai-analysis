"""Resume or replay the 0.5B replication with explicit availability accounting."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from trustverify.benchmark import dump
from trustverify.core import load_rows, verify
from trustverify.live import BRANCHES, decode
from trustverify.study import (FORMATS, OPTIONS, SCHEMA, SYSTEM, call, context,
                               digest, file_digest, record, tasks_and_gold, validate_saved)

BASE = "http://127.0.0.1:11434"
MODEL = "qwen2.5:0.5b"
DIR = ROOT / "results/study/qwen2.5-0.5b"
FAILURE = "prediction aborted, token repeat limit reached"
KNOWN = "public-sum-00-json-self_review"
SCORE_FIELDS = ("schema_valid", "numeric", "unit", "rows", "chart", "correct")


def read(path):
    return json.loads(path.read_text())


def replicate(resume):
    tasks, gold = tasks_and_gold(ROOT)
    metadata = read(DIR / "metadata.json")
    frozen = metadata["context"]
    if frozen != context(ROOT, MODEL, frozen["model_digest"], tasks):
        raise ValueError("Frozen replication context differs")
    if resume:
        with urlopen(BASE + "/api/tags", timeout=30) as response:
            tags = json.load(response)["models"]
        if not any(t["name"] == MODEL and t["digest"] == frozen["model_digest"] for t in tags):
            raise ValueError("Local checkpoint digest differs from the recorded run")
    paths, failures, outcomes = set(), set(), []

    def get(task, fmt, condition, messages, initial, rows):
        stem = f"{task['id']}-{fmt}-{condition}"
        path = DIR / "raw" / (stem + ".json")
        failed_path = DIR / "unavailable" / (stem + ".json")
        request = {"model": MODEL, "messages": messages, "stream": False,
                   "format": "json" if fmt == "json" else SCHEMA, "options": OPTIONS, "keep_alive": "30m"}
        failure = {
            "request_sha256": digest(request), "context_sha256": digest(frozen),
            "request": request, "http_status": 500, "provider_error": FAILURE,
            "observation": "recorded on original runner resume" if stem == KNOWN else "captured during continuation",
        }
        if path.exists() and failed_path.exists():
            raise ValueError(f"Both a response and failure exist for {stem}")
        if path.exists():
            result = read(path)
        elif failed_path.exists():
            if read(failed_path) != failure:
                raise ValueError(f"Changed provider failure record for {stem}")
            result = None
        elif resume:
            if stem == KNOWN:
                dump(failed_path, failure)
                result = None
            else:
                try:
                    result = call(BASE, MODEL, messages, fmt, path, frozen)
                except HTTPError as err:
                    if err.code != 500 or json.load(err).get("error") != FAILURE:
                        raise
                    dump(failed_path, failure)
                    result = None
        else:
            raise FileNotFoundError(f"No recorded outcome for {stem}")
        identifiers = {"id": task["id"], "format": fmt, "condition": condition, "domain": task["domain"]}
        if result is None:
            failures.add(failed_path)
            outcomes.append({**identifiers, "availability": "provider_aborted",
                             "failure_path": str(failed_path.relative_to(ROOT))})
        else:
            paths.add(path)
            validate_saved(result, request, frozen)
            row = record(task, fmt, condition, result, initial or result, rows, gold[task["id"]], path, ROOT)
            outcomes.append({**identifiers, "availability": "returned", "raw_path": row["raw_path"],
                             "truncated": row["truncated"], **{key: row[key] for key in SCORE_FIELDS}})
        return result

    for index, task in enumerate(tasks):
        rows = load_rows(ROOT / task["data"])
        user = f"Question: {task['question']}\nApproved contract: {json.dumps(task['spec'])}\nCSV:\n"
        messages = [{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": user + (ROOT / task["data"]).read_text()}]
        for fmt in (FORMATS if index % 2 == 0 else FORMATS[::-1]):
            first = get(task, fmt, "initial", messages, None, rows)
            for condition in (list(BRANCHES) if index % 2 == 0 else list(BRANCHES)[::-1]):
                if first is None:
                    outcomes.append({"id": task["id"], "format": fmt, "condition": condition,
                                     "domain": task["domain"], "availability": "skipped_initial_missing"})
                    continue
                response_text = first["response"]["message"]["content"]
                verdict = verify(rows, task["spec"], decode(response_text))
                prompt = BRANCHES[condition]
                if condition == "feedback_repair":
                    prompt += json.dumps(verdict, allow_nan=False)
                branch = messages + [{"role": "assistant", "content": response_text},
                                     {"role": "user", "content": prompt}]
                get(task, fmt, condition, branch, first, rows)
        if resume:
            print(f"{index+1}/24 {task['id']}: {len(paths)} returned, {len(failures)} provider aborts", flush=True)

    if paths != set((DIR / "raw").glob("*.json")) or failures != set((DIR / "unavailable").glob("*.json")):
        raise ValueError("Unexpected evidence files")
    groups = {}
    for fmt in FORMATS:
        for condition in ("initial", "self_review", "feedback_repair"):
            group = [r for r in outcomes if r["format"] == fmt and r["condition"] == condition]
            returned = [r for r in group if r["availability"] == "returned"]
            groups[f"{fmt}/{condition}/all"] = {
                "n": len(group), "returned": len(returned), "unavailable": len(group) - len(returned),
                **{key: sum(r[key] for r in returned) for key in SCORE_FIELDS},
            }
    return {"metadata": metadata, "execution_note_sha256": file_digest(ROOT/"docs/replication_execution_note.md"),
            "planned_slots": len(outcomes), "returned": len(paths), "provider_aborts": len(failures),
            "skipped": len(outcomes) - len(paths) - len(failures), "groups": groups, "records": outcomes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true", help="submit outstanding requests to local Ollama")
    args = parser.parse_args()
    summary = replicate(args.resume)
    archive = DIR / "availability.json"
    if args.resume and not archive.exists():
        dump(archive, summary)
    elif summary != read(archive):
        raise SystemExit("Recomputed availability and scores differ from the stored replication")
    print(f'{summary["returned"]} completed responses, {summary["provider_aborts"]} provider aborts, '
          f'{summary["skipped"]} skipped / {summary["planned_slots"]} planned slots verified.')
