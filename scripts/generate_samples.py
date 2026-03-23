#!/usr/bin/env python3
"""Generate arena-compatible sample directories for all 246 OfficeQA questions.

Uses an existing arena sample as a template (from `arena pull`) and creates
properly formatted sample directories that the arena CLI can evaluate.

IMPORTANT: Each sample's tests/config.json must have 'expected_answer' (not 'answer').
The arena verifier reads config.get("expected_answer") — using the wrong key causes
every answer to score 0 regardless of correctness.
"""

import csv
import json
import os
import shutil
import sys
from pathlib import Path

SAMPLES_DIR = Path(".arena/samples")
CSV_PATH = Path("data/officeqa_full.csv")
BACKUP_DIR = Path("/tmp/arena-samples-backup")


def find_template():
    """Find an existing arena sample to use as template."""
    for d in SAMPLES_DIR.iterdir():
        if d.is_dir() and (d / "tests" / "evaluate.py").exists():
            return d
    return None


def main():
    if not SAMPLES_DIR.exists():
        print("ERROR: .arena/samples/ not found. Run 'arena pull' first.")
        sys.exit(1)

    if not CSV_PATH.exists():
        print("ERROR: data/officeqa_full.csv not found. Run 'python3 scripts/download_dataset.py' first.")
        sys.exit(1)

    template = find_template()
    if not template:
        print("ERROR: No valid template sample found. Run 'arena pull' to get the original samples.")
        sys.exit(1)

    print(f"Using template: {template.name}")

    with open(CSV_PATH) as f:
        questions = list(csv.DictReader(f))

    existing = set(d.name for d in SAMPLES_DIR.iterdir() if d.is_dir())
    generated = 0

    for q in questions:
        uid = q["uid"]
        sample_name = f"officeqa-{uid.lower()}"

        if sample_name in existing:
            continue

        sample_dir = SAMPLES_DIR / sample_name
        shutil.copytree(template, sample_dir)

        # Write the question
        (sample_dir / "instruction.md").write_text(q["question"] + "\n")

        # Update task.toml with correct source_id
        toml = (sample_dir / "task.toml").read_text()
        # Replace the template's source_id
        import re
        toml = re.sub(r'source_id = "[^"]*"', f'source_id = "{uid}"', toml)
        # Remove template-specific source_files/source_docs
        lines = [l for l in toml.split("\n") if "source_files" not in l and "source_docs" not in l]
        (sample_dir / "task.toml").write_text("\n".join(lines))

        # Write solution
        (sample_dir / "solution" / "solve.sh").write_text(
            f'#!/bin/bash\necho "{q["answer"]}" > /app/answer.txt\n'
        )

        # Write config.json with CORRECT key: expected_answer
        config = {
            "uid": uid,
            "question": q["question"],
            "expected_answer": q["answer"],  # MUST be expected_answer, NOT answer
            "difficulty": q.get("difficulty", ""),
            "tolerance": 0.01,
            "source_docs": [s.strip() for s in q.get("source_docs", "").split(",") if s.strip()],
            "source_files": [s.strip() for s in q.get("source_files", "").split(",") if s.strip()],
        }
        (sample_dir / "tests" / "config.json").write_text(json.dumps(config, indent=2))

        generated += 1

    total = len(list(d for d in SAMPLES_DIR.iterdir() if d.is_dir()))
    print(f"Generated {generated} new samples. Total: {total} sample directories.")

    # Backup
    if BACKUP_DIR.exists():
        shutil.rmtree(BACKUP_DIR)
    shutil.copytree(SAMPLES_DIR, BACKUP_DIR)
    print(f"Backed up to {BACKUP_DIR}")


if __name__ == "__main__":
    main()
