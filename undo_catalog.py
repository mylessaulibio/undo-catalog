"""Tiny lookup helper for the undo catalog.

    python3 undo_catalog.py stripe refund

prints every row whose service and action contain those words, with the label and the
MCP destructiveHint this catalog suggests for it.

The label to destructiveHint mapping below is this catalog's own convention. MCP does
not define it. In the MCP schema, destructiveHint=true means a tool "may perform
destructive updates to its environment" and false means "only additive updates", and
the MCP spec tells clients to treat annotations from untrusted servers as untrusted.
Read the label and the notes, not just the hint.
"""
import csv
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "actions.csv"


def load_rows(path=DATA):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def lookup(service, action="", rows=None):
    """Return rows whose service and action contain the given text (case-insensitive)."""
    rows = load_rows() if rows is None else rows
    s, a = service.lower(), action.lower()
    return [r for r in rows if s in r["service"].lower() and a in r["action"].lower()]


def destructive_hint(label, reversible_is_destructive=False):
    """Suggest a destructiveHint for a label.

    irreversible, compensable and UNKNOWN map to True. UNKNOWN maps to True because MCP's
    default is True when a server says nothing. reversible maps to False unless
    reversible_is_destructive is set.
    """
    if label == "reversible":
        return bool(reversible_is_destructive)
    if label in ("irreversible", "compensable", "UNKNOWN"):
        return True
    raise ValueError("unknown label: %r" % (label,))


def main(argv):
    if not argv:
        print("usage: python3 undo_catalog.py SERVICE [ACTION WORDS]")
        return 2
    hits = lookup(argv[0], " ".join(argv[1:]))
    if not hits:
        print("no rows match")
        return 1
    for r in hits:
        print("%s | %s" % (r["service"], r["action"]))
        print("  label: %s | destructiveHint: %s" % (r["label"], str(destructive_hint(r["label"])).lower()))
        if r["undo_window"]:
            print("  undo window: " + r["undo_window"])
        if r["compensating_action"]:
            print("  undo with: " + r["compensating_action"])
        print("  source: " + r["source_url"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
