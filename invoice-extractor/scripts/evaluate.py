"""Compare results with expected.json: python -m scripts.evaluate samples/dev"""
import json
import sys
from pathlib import Path

from extractor.__main__ import process

FIELDS = ["date", "vendor", "total", "currency", "status"]


def as_text(value):
    return None if value is None else str(value)


def main(folder):
    folder = Path(folder)
    expected = json.loads((folder / "expected.json").read_text(encoding="utf-8"))
    counts = {f: {"correct": 0, "missed": 0, "wrong": 0} for f in FIELDS}
    for name, truth in expected.items():
        row = process(folder / name)
        for field in FIELDS:
            got = as_text(row[field])
            if got == truth[field]:
                outcome = "correct"
            elif got is None:
                outcome = "missed"   # left empty although there was a value
            else:
                outcome = "wrong"    # filled in with something incorrect
            counts[field][outcome] += 1
            if outcome != "correct":
                print(f"{name} {field}: {outcome}, expected {truth[field]}, got {got}")
    print(f"\n{len(expected)} invoices")
    for field, c in counts.items():
        print(f"{field:9} correct {c['correct']:2}  missed {c['missed']:2}  wrong {c['wrong']:2}")


if __name__ == "__main__":
    main(sys.argv[1])
