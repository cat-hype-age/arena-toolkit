#!/usr/bin/env python3
"""Download the full OfficeQA dataset (246 questions with ground truth)."""

import csv
import os
import sys
import urllib.request

URL = "https://raw.githubusercontent.com/databricks/officeqa/main/officeqa_full.csv"
OUTPUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "officeqa_full.csv")


def main():
    if os.path.exists(OUTPUT):
        with open(OUTPUT) as f:
            n = sum(1 for _ in csv.reader(f)) - 1
        print(f"Dataset already exists: {OUTPUT} ({n} questions)")
        return

    print(f"Downloading OfficeQA dataset from GitHub...")
    urllib.request.urlretrieve(URL, OUTPUT)

    with open(OUTPUT) as f:
        n = sum(1 for _ in csv.reader(f)) - 1

    print(f"Downloaded: {OUTPUT} ({n} questions)")


if __name__ == "__main__":
    main()
