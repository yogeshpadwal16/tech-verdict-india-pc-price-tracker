#!/usr/bin/env python3
"""India PC Price Tracker: track PC part prices in India and get a BUY/WAIT verdict.

Prices are recorded by you (or imported from a CSV). The tool never scrapes
stores behind their back and never invents a price: every verdict is computed
only from prices you recorded, with the date and source kept alongside.
"""
import argparse, csv, json, statistics, sys
from dataclasses import dataclass, asdict, field
from datetime import date, timedelta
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

def verdict(records, part, today=None):
    """Same rule as the site: BUY only for a fresh (<=3 days) in-stock
    latest price at the recorded in-stock low and below the in-stock
    median; SKIP only for a fresh in-stock price >10% above that median;
    WAIT otherwise (stale/out-of-stock/unknown never earns BUY)."""
    rows = sorted([r for r in records if r.part.lower() == part.lower()
                   and "pickpcparts" not in r.source.lower()], key=lambda r: r.day)
    if not rows:
        return f"No prices recorded for {part!r} yet."
    # Judge the same latest-day offer the site/SEO page displays: cheapest
    # confirmed in-stock first, then stock-unknown, then out-of-stock.
    # Input order must never decide the verdict.
    last_day = rows[-1].day
    same_day = [r for r in rows if r.day == last_day]
    def state(r):
        stock = str(r.stock or "").strip().lower()
        if stock == "in stock": return "in"
        if stock == "out of stock": return "out"
        return None  # unrecognised label = unknown, never guessed
    latest = None
    for wanted in ("in", None, "out"):
        candidates = [r for r in same_day if state(r) == wanted]
        if candidates:
            latest = min(candidates, key=lambda r: r.price_inr)
            break
    prices = [r.price_inr for r in rows]
    low, med = min(prices), statistics.median(prices)
    today = today or date.today()
    try:
        age = (today - date.fromisoformat(latest.day)).days
    except ValueError:
        age = 999
    ins = [r.price_inr for r in rows if r.stock == "in stock"]
    fresh_in = latest.stock == "in stock" and 0 <= age <= 3
    if len(rows) == 1 or len(ins) < 2:
        call = "WAIT (not enough in-stock history yet)"
    elif fresh_in and latest.price_inr <= min(ins) and max(ins) > min(ins) \
            and latest.price_inr <= statistics.median(ins):
        call = "BUY (fresh in-stock price at recorded in-stock low)"
    elif fresh_in and latest.price_inr > statistics.median(ins) * 1.10:
        call = "SKIP for now (well above the usual in-stock price)"
    elif not fresh_in:
        call = "WAIT (latest price is stale, out of stock, or stock unknown)"
    else:
        call = "WAIT (above the usual in-stock price)"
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
                price = int(row["price_inr"])
                if price <= 0 or not row["part"].strip():
                    raise ValueError(f"bad CSV row: {row!r}")
                stock = row.get("stock", "")
                if stock not in ("", "in stock", "out of stock"):
                    stock = ""
                records.append(Record(row["part"], price, row.get("source", "csv"), row.get("day") or date.today().isoformat(), row.get("category", ""), row.get("brand", ""), row.get("url", ""), stock=stock))
        save(records); print(f"Imported. {len(records)} price(s) tracked.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
