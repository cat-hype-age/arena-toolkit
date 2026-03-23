#!/usr/bin/env python3
"""Verify (and optionally fix) the scoring pipeline for all generated samples.

The most common failure mode: tests/config.json has "answer" instead of
"expected_answer". The arena verifier reads config.get("expected_answer") —
using the wrong key causes every answer to score 0.

Usage:
    python3 scripts/verify_samples.py          # Check only
    python3 scripts/verify_samples.py --fix    # Check and fix
"""

import csv
import json
import sys
from pathlib import Path

SAMPLES_DIR = Path(".arena/samples")
BACKUP_DIR = Path("/tmp/arena-samples-backup")
CSV_PATH = Path("data/officeqa_full.csv")


def main():
    fix_mode = "--fix" in sys.argv

    dirs_to_check = [SAMPLES_DIR]
    if BACKUP_DIR.exists():
        dirs_to_check.append(BACKUP_DIR)

    with open(CSV_PATH) as f:
        qmap = {r["uid"].lower(): r for r in csv.DictReader(f)}

    for check_dir in dirs_to_check:
        broken = 0
        fixed = 0
        total = 0

        for d in sorted(check_dir.iterdir()):
            cfg = d / "tests" / "config.json"
            if not cfg.exists():
                continue
            total += 1
            data = json.loads(cfg.read_text())

            if "expected_answer" not in data:
                broken += 1
                if fix_mode:
                    uid = d.name.replace("officeqa-", "")
                    q = qmap.get(uid, {})
                    new_config = {
                        "uid": uid.upper(),
                        "question": q.get("question", ""),
                        "expected_answer": q.get("answer", data.get("answer", "")),
                        "difficulty": q.get("difficulty", ""),
                        "tolerance": 0.01,
                        "source_docs": [s.strip() for s in q.get("source_docs", "").split(",") if s.strip()],
                        "source_files": [s.strip() for s in q.get("source_files", "").split(",") if s.strip()],
                    }
                    cfg.write_text(json.dumps(new_config, indent=2))
                    fixed += 1

        status = "PASS" if broken == 0 else ("FIXED" if fix_mode else "FAIL")
        print(f"[{status}] {check_dir}: {total} samples, {broken} broken" + (f", {fixed} fixed" if fix_mode else ""))

        if broken > 0 and not fix_mode:
            print(f"  Run with --fix to repair: python3 scripts/verify_samples.py --fix")

    if fix_mode:
        print("\nAll samples verified and fixed.")
    elif broken > 0:
        sys.exit(1)
    else:
        print("\nAll samples verified. Scoring pipeline is correct.")


if __name__ == "__main__":
    main()
