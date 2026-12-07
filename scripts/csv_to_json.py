#!/usr/bin/env python3
"""Rewrite data/actions.json from data/actions.csv so the two files always match."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
with (ROOT / "data" / "actions.csv").open(newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
(ROOT / "data" / "actions.json").write_text(
    json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
print("wrote data/actions.json with %d rows" % len(rows))
