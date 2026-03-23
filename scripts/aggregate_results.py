#!/usr/bin/env python3
"""Aggregate batch results and show overall score with difficulty breakdown."""

import csv
import json
import glob
import sys
from pathlib import Path

RESULTS_DIR = Path("results/full_eval")
CSV_PATH = Path("data/officeqa_full.csv")


def main():
    batches = sorted(glob.glob(str(RESULTS_DIR / "full246-b*.json")),
                     key=lambda f: int(json.load(open(f))["tag"].split("-b")[1]))

    if not batches:
        print("No results found. Run the evaluation first.")
        sys.exit(0)

    # Load question metadata
    with open(CSV_PATH) as f:
        qmap = {r["uid"].lower(): r for r in csv.DictReader(f)}

    total_pass = 0
    total_fail = 0
    total_cost = 0

    for f in batches:
        d = json.load(open(f))
        total_pass += int(d.get("passed", 0))
        total_fail += int(d.get("failed", 0))
        total_cost += float(d.get("cost", 0) or 0)

    total = total_pass + total_fail
    remaining = 246 - total

    print(f"╔═══════════════════════════════════════════╗")
    print(f"║  Score: {total_pass}/{total} = {total_pass/total*100:.1f}%{' '*17}║")
    print(f"║  Cost:  ${total_cost:.2f}{' '*(27-len(f'${total_cost:.2f}'))}║")
    print(f"║  Scored: {total}/246 ({remaining} remaining){' '*(10-len(str(remaining)))}║")
    print(f"╚═══════════════════════════════════════════╝")

    print(f"\nPer-batch breakdown:")
    for f in batches:
        d = json.load(open(f))
        bn = int(d["tag"].split("-b")[1])
        p = int(d["passed"])
        fl = int(d["failed"])
        t = p + fl
        pct = p / t * 100 if t else 0
        cost = float(d.get("cost", 0) or 0)
        print(f"  B{bn:2d}: {p}/{t} ({pct:5.1f}%) ${cost:.2f}")


if __name__ == "__main__":
    main()
