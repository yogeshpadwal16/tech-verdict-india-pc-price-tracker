#!/usr/bin/env python3
"""India PC Price Tracker: track PC part prices in India and get a BUY/WAIT verdict.

Prices are recorded by you (or imported from a CSV). The tool never scrapes
stores behind their back and never invents a price: every verdict is computed
only from prices you recorded, with the date and source kept alongside.
"""
import argparse, csv, json, statistics, sys
from dataclasses import dataclass, asdict, field
from datetime import date
from pathlib import Path

DATA = Path(__file__).parent / "data" / "prices.json"

@dataclass
class Record:
    part: str
    price_inr: int
    source: str
    day: str  # ISO date
    category: str = ""
    brand: str = ""
    url: str = ""  # direct store product page, when verified
    specs: dict = field(default_factory=dict)  # manufacturer/store-verified only
    image: str = ""  # official product image URL, when verified
    stock: str = ""  # "in stock" / "out of stock" ONLY when explicitly recorded; "" = unknown

def load(path=DATA):
    if not Path(path).exists():
        return []
    return [Record(**{k: v for k, v in r.items() if k in Record.__dataclass_fields__}) for r in json.loads(Path(path).read_text())]

def save(records, path=DATA):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps([{k: v for k, v in asdict(r).items() if v not in ("", {}, None)} for r in records], indent=2))

def verdict(records, part):
    """BUY if latest price is at/below the recorded median, WAIT if well above."""
    rows = sorted([r for r in records if r.part.lower() == part.lower()], key=lambda r: r.day)
    if not rows:
        return f"No prices recorded for {part!r} yet."
    latest = rows[-1]
    prices = [r.price_inr for r in rows]
    low, med = min(prices), statistics.median(prices)
    if len(rows) == 1:
        call = "WAIT (only one price recorded; track a few days first)"
    elif latest.price_inr <= low:
        call = "BUY (lowest recorded price)"
    elif latest.price_inr <= med:
        call = "BUY (at or below the usual price)"
    elif latest.price_inr <= med * 1.10:
        call = "WAIT (above the usual price)"
    else:
        call = "SKIP for now (well above the usual price)"
    return (f"{latest.part}: Rs {latest.price_inr:,} at {latest.source} on {latest.day}\n"
            f"  recorded low Rs {low:,}, usual (median) Rs {med:,.0f}, {len(rows)} price(s)\n"
            f"  Verdict: {call}")

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="record a price you saw")
    a.add_argument("part"); a.add_argument("price_inr", type=int)
    a.add_argument("--source", default="manual"); a.add_argument("--day", default=date.today().isoformat())
    a.add_argument("--url", default="", help="direct store product page URL")
    a.add_argument("--category", default=""); a.add_argument("--brand", default="")
    a.add_argument("--stock", default="", choices=["", "in stock", "out of stock"],
                   help="only when the store page explicitly shows it; omit if unknown")
    v = sub.add_parser("verdict", help="BUY/WAIT verdict for a part")
    v.add_argument("part")
    sub.add_parser("list", help="list tracked parts with verdicts")
    i = sub.add_parser("import-csv", help="import part,price_inr,source,day rows")
    i.add_argument("file")
    args = p.parse_args(argv)
    records = load()
    if args.cmd == "add":
        if args.price_inr <= 0:
            p.error("price must be positive")
        records.append(Record(args.part, args.price_inr, args.source, args.day, args.category, args.brand, args.url, stock=args.stock))
        save(records); print(verdict(records, args.part))
    elif args.cmd == "verdict":
        print(verdict(records, args.part))
    elif args.cmd == "list":
        for part in sorted({r.part for r in records}):
            print(verdict(records, part), "\n")
        if not records:
            print("Nothing tracked yet. Add a price: pc_price_tracker.py add \"RTX 5060 8GB\" 50999 --source MDComputers")
    elif args.cmd == "import-csv":
        with open(args.file, newline="") as f:
            for row in csv.DictReader(f):
                records.append(Record(row["part"], int(row["price_inr"]), row.get("source", "csv"), row.get("day") or date.today().isoformat(), row.get("category", ""), row.get("brand", ""), row.get("url", ""), stock=row.get("stock", "")))
        save(records); print(f"Imported. {len(records)} price(s) tracked.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
