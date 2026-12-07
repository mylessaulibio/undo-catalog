#!/usr/bin/env python3
"""Check data/actions.csv (and its JSON twin) against the rules in docs/schema.md.

Standard library only. Exit code 0 means every check passed, 1 means at least one failed.
This script checks the shape of the data. It does not check that a source page says
what a row claims. That part is done by a person reading the cited page.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "actions.csv"
JSON_PATH = ROOT / "data" / "actions.json"

COLUMNS = [
    "id", "service", "action", "api_endpoint_or_method", "label", "undo_window",
    "compensating_action", "notes", "source_url", "endpoint_source_url",
    "extra_source_urls", "evidence", "checked_date",
]
LABELS = {"reversible", "compensable", "irreversible", "UNKNOWN"}
REQUIRED = ["id", "service", "action", "api_endpoint_or_method", "label",
            "source_url", "evidence", "checked_date"]
ID_RE = re.compile(r"^[a-z0-9][a-z0-9.\-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_csv():
    with CSV_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        header = reader.fieldnames or []
        rows = list(reader)
    return header, rows


def check(rows, header):
    errors = []
    if header != COLUMNS:
        errors.append("header must be exactly: " + ",".join(COLUMNS))
        return errors
    seen_ids = {}
    seen_keys = {}
    for n, row in enumerate(rows, start=2):  # line 1 is the header
        where = "line %d (%s)" % (n, row.get("id", "?"))
        for field in REQUIRED:
            if not (row.get(field) or "").strip():
                errors.append("%s: missing required field '%s'" % (where, field))
        if row["label"] not in LABELS:
            errors.append("%s: label '%s' is not one of %s" % (where, row["label"], sorted(LABELS)))
        if row["id"] and not ID_RE.match(row["id"]):
            errors.append("%s: id must be lowercase letters, digits, dots and dashes" % where)
        if row["checked_date"] and not DATE_RE.match(row["checked_date"]):
            errors.append("%s: checked_date must look like 2026-12-07" % where)
        urls = [row["source_url"]] + row["extra_source_urls"].split()
        if row["endpoint_source_url"].strip():
            urls.append(row["endpoint_source_url"].strip())
        for url in urls:
            if url and not url.startswith("https://"):
                errors.append("%s: source URL must start with https:// (got '%s')" % (where, url))
        if row["label"] in ("reversible", "compensable") and not row["compensating_action"].strip():
            errors.append("%s: %s rows must name the compensating_action" % (where, row["label"]))
        if row["label"] == "UNKNOWN" and not row["notes"].strip():
            errors.append("%s: UNKNOWN rows must say in notes why the docs are unclear" % where)
        if row["id"] in seen_ids:
            errors.append("%s: duplicate id (also line %d)" % (where, seen_ids[row["id"]]))
        seen_ids.setdefault(row["id"], n)
        key = (row["service"].lower(), row["action"].lower(), row["api_endpoint_or_method"].lower())
        if key in seen_keys:
            errors.append("%s: duplicate service, action and endpoint (also line %d)" % (where, seen_keys[key]))
        seen_keys.setdefault(key, n)
    return errors


def check_json(rows):
    if not JSON_PATH.exists():
        return ["data/actions.json is missing (run scripts/csv_to_json.py)"]
    with JSON_PATH.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if data != rows:
        return ["data/actions.json does not match data/actions.csv (run scripts/csv_to_json.py)"]
    return []


def main():
    header, rows = load_csv()
    errors = check(rows, header)
    if not errors:
        errors += check_json(rows)
    if errors:
        for e in errors:
            print("FAIL:", e)
        print("%d problem(s) in %d rows" % (len(errors), len(rows)))
        return 1
    labels = {}
    for r in rows:
        labels[r["label"]] = labels.get(r["label"], 0) + 1
    print("OK: %d rows, %d services" % (len(rows), len({r["service"] for r in rows})))
    for label in sorted(labels):
        print("  %-12s %d" % (label, labels[label]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
