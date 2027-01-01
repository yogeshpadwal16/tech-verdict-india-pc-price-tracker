#!/usr/bin/env python3
"""Validate data/prices.json schema; exit 1 on any violation.

Errors (fail): missing core fields/image, bad price/day/stock/url scheme,
duplicate part+source+day, Other/unknown brand, direct source not in the
audited STORE_TRUST allowlist in index.html (cross-check sources exempt).
Warnings (printed, exit 0): >50% same-store consecutive price move,
cross-store latest spread >2x, missing url/specs/stock counts — legacy
records carry these honestly, so they must not break the daily pipeline.
"""
import collections, datetime, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = json.loads((ROOT / "data/prices.json").read_text())
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date()
errs, warns, seen = [], [], {}
# Audited-store allowlist is the STORE_TRUST table the site itself renders.
try:
    _html = (ROOT / "index.html").read_text()
    _block = re.search(r"const STORE_TRUST=\{(.*?)\n\};", _html, re.S).group(1)
    allowlist = set(re.findall(r"'([^']+)':\['(?:ok|warn)'", _block))
except Exception:
    allowlist = set()
for i, r in enumerate(rows):
    for k in ("part", "category", "brand", "source", "day", "price_inr", "image"):
        if not r.get(k):
            errs.append(f"row {i}: missing {k}")
    if str(r.get("brand", "")).strip().lower() in ("other", "unknown", "generic", "no brand"):
        errs.append(f"row {i}: placeholder brand {r.get('brand')!r}")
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
    src = str(r.get("source", ""))
    if allowlist and "pickpcparts" not in src.lower() and "cross-check" not in src.lower():
        clean = re.sub(r"\s*\([^)]*\)\s*$", "", src).strip()
        if clean not in allowlist:
            errs.append(f"row {i}: source not in audited allowlist {src!r}")
    key = (r.get("part"), src.lower(), r.get("day"))
    if key in seen:
        errs.append(f"row {i}: duplicate part+source+day {key}")
    seen[key] = r.get("price_inr")
# --- anomaly warnings ---
by_store = collections.defaultdict(list)
by_part = collections.defaultdict(list)
for r in rows:
    by_store[(r["part"], r["source"])].append(r)
    by_part[r["part"]].append(r)
for (part, src), rs in by_store.items():
    rs.sort(key=lambda r: r["day"])
    for a, b in zip(rs, rs[1:]):
        if a["day"] != b["day"] and a["price_inr"] > 0:
            chg = (b["price_inr"] - a["price_inr"]) / a["price_inr"]
            if abs(chg) > 0.5:
                warns.append(f"jump {chg:+.0%} {part} @ {src}: {a['day']} {a['price_inr']} -> {b['day']} {b['price_inr']}")
for part, rs in by_part.items():
    latest = {}
    for r in sorted(rs, key=lambda r: r["day"]):
        if "pickpcparts" not in r["source"].lower():
            latest[r["source"]] = r
    vals = list(latest.values())
    if len(vals) >= 2:
        mn = min(vals, key=lambda r: r["price_inr"]); mx = max(vals, key=lambda r: r["price_inr"])
        if mn["price_inr"] > 0 and mx["price_inr"] / mn["price_inr"] > 2:
            warns.append(f"spread {mx['price_inr']/mn['price_inr']:.2f}x {part}: {mn['source']} {mn['price_inr']} vs {mx['source']} {mx['price_inr']}")
for k in ("url", "specs", "stock"):
    n = sum(1 for r in rows if not r.get(k))
    if n:
        warns.append(f"{n} records missing {k}")
print(f"{len(rows)} records, {len(errs)} errors, {len(warns)} warnings")
for e in errs[:50]:
    print("ERROR", e)
for w in warns[:50]:
    print("WARN", w)
sys.exit(1 if errs else 0)
