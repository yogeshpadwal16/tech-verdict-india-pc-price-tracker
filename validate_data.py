#!/usr/bin/env python3
"""Audit recorded PC prices without changing any data or contacting stores."""
import argparse
import json
import math
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from pc_price_tracker import DATA

# The category names used by the site's filters and documented in API.md.
CATEGORIES = ("CPU", "GPU", "Motherboard", "RAM", "SSD", "PSU", "Cabinet", "Cooler", "Monitor")
IST = timezone(timedelta(hours=5, minutes=30))


def text_field(row, name):
    value = row.get(name)
    return value.strip() if isinstance(value, str) else ""


def findings(rows, today):
    """Yield (one-based record number, problem), keeping the original rows intact."""
    seen = {}
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            yield number, "expected a record object"
            continue

        if not text_field(row, "url"):
            yield number, "missing URL"
        if row.get("category") not in CATEGORIES:
            yield number, f"unknown category: {row.get('category')!r}"

        price = row.get("price_inr")
        if (type(price) not in (int, float) or price <= 0
                or (isinstance(price, float) and not math.isfinite(price))):
            yield number, "price_inr must be a positive finite number"

        part, store = text_field(row, "part"), text_field(row, "source")
        if not part or not store:
            yield number, "missing part or source"

        day = row.get("day")
        try:
            recorded = date.fromisoformat(day)
            if recorded.isoformat() != day:
                raise ValueError
        except (TypeError, ValueError):
            yield number, "day must be a valid YYYY-MM-DD date"
            continue
        if recorded > today:
            yield number, f"future date: {day}"

        if part and store:
            key = (part.casefold(), store.casefold(), day)
            first = seen.setdefault(key, number)
            if first != number:
                yield number, f"duplicate of row {first}: {part} / {store} / {day}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", default=DATA,
                        help="price history (default: data/prices.json in this repository)")
    path = parser.parse_args().file
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise ValueError("expected a JSON array of records")
    except (OSError, ValueError) as error:
        print(f"{path}: {error}", file=sys.stderr)
        return 2

    count = 0
    for number, message in findings(rows, datetime.now(IST).date()):
        print(f"row {number}: {message}")
        count += 1
    print(f"{len(rows)} records, {count} problems")
    return 1 if count else 0


if __name__ == "__main__":
    sys.exit(main())
