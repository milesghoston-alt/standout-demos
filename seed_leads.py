#!/usr/bin/env python3
"""Writes leads.csv with correct quoting. Pipe-delimited source rows."""
import csv
import pathlib

COLS = ["slug", "name", "category", "category_key", "phone", "address", "area", "rating",
        "reviews", "email", "hours", "services", "about", "owner", "website", "yelp_url",
        "verified_on", "priority"]

DATA = None  # replaced below by leads.psv file


def main():
    here = pathlib.Path(__file__).resolve().parent
    src = (here / "leads.psv").read_text(encoding="utf-8").strip().splitlines()
    rows = []
    for line in src:
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 19 and parts[-3].startswith("http"):
            parts = parts[:12] + ["", "", ""] + parts[-3:]
        if len(parts) != len(COLS):
            raise SystemExit(f"bad row ({len(parts)} cols): {parts[0]}")
        rows.append(parts)
    out = here / "leads.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        w.writerows(rows)
    print(f"wrote {len(rows)} leads to {out}")


if __name__ == "__main__":
    main()
