#!/usr/bin/env python3
"""Validate data/prices.json schema; exit 1 on any violation."""
import datetime, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = json.loads((ROOT / "data/prices.json").read_text())
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date()
errs, seen = [], {}
for i, r in enumerate(rows):
    for k in ("part", "category", "brand", "source", "day", "price_inr"):
        if not r.get(k):
            errs.append(f"row {i}: missing {k}")
    if not isinstance(r.get("price_inr"), int) or r["price_inr"] <= 0:
        errs.append(f"row {i}: bad price {r.get('price_inr')!r}")
    try:
        d = datetime.date.fromisoformat(r["day"])
        if d > today:
            errs.append(f"row {i}: future day {r['day']}")
    except Exception:
        errs.append(f"row {i}: bad day {r.get('day')!r}")
    if r.get("stock") not in (None, "", "in stock", "out of stock"):
        errs.append(f"row {i}: bad stock {r.get('stock')!r}")
    for k in ("url", "image"):
        u = r.get(k) or ""
        if u and not u.lower().startswith(("https://", "http://")):
            errs.append(f"row {i}: bad {k} scheme")
    key = (r.get("part"), str(r.get("source", "")).lower(), r.get("day"))
    if key in seen and seen[key] != r.get("price_inr"):
        errs.append(f"row {i}: conflicting duplicate {key}")
    seen[key] = r.get("price_inr")
print(f"{len(rows)} records, {len(errs)} errors")
for e in errs[:50]:
    print(e)
sys.exit(1 if errs else 0)
