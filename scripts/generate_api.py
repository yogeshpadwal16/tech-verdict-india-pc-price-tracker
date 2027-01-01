#!/usr/bin/env python3
"""Generate the free Open Price API files from data/prices.json.
Run after every daily price update: python3 scripts/generate_api.py
Outputs static JSON under api/ (served by GitHub Pages, CORS-open)."""
import json, csv, collections, pathlib, datetime, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
records = json.loads((ROOT/'data/prices.json').read_text())
records = [r for r in records if 'cross-check' not in r.get('source','').lower() and 'pickpcparts' not in r.get('source','').lower()]
by_part = collections.defaultdict(list)
for r in records: by_part[r['part']].append(r)
parts = []
for name, rows in sorted(by_part.items()):
    rows.sort(key=lambda r: r['day'])
    latest_day = rows[-1]['day']
    by_store = {}
    for r in rows: by_store[r['source'].lower()] = r  # latest record per store
    latest = sorted(by_store.values(), key=lambda r: r['price_inr'])
    in_stock = [r for r in latest if r.get('stock') == 'in stock']
    not_out = [r for r in latest if r.get('stock') != 'out of stock']
    cheapest = min(in_stock or not_out or latest, key=lambda r: r['price_inr'])
    prices = [r['price_inr'] for r in rows]
    parts.append({
        'part': name, 'category': cheapest['category'], 'brand': cheapest['brand'],
        'specs': cheapest.get('specs',''), 'image': cheapest.get('image',''),
        'cheapest_inr': cheapest['price_inr'], 'cheapest_store': cheapest['source'],
        'cheapest_url': cheapest.get('url',''), 'stock': cheapest.get('stock',''),
        'cheapest_day': cheapest['day'],  # date of the cheapest price itself (last_checked = newest check of the part)
        'last_checked': latest_day,
        'lowest_recorded_inr': min(prices), 'highest_recorded_inr': max(prices),
        'records': len(rows),
        'stores': [{'store': r['source'], 'price_inr': r['price_inr'], 'day': r['day'],
                    'url': r.get('url',''), 'stock': r.get('stock','')} for r in latest],
    })
meta = {'name': 'Tech Verdict India Open PC Price API', 'license': 'MIT',
        'generated': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date().isoformat(),
        'parts': len(parts), 'records': len(records),
        'note': 'Real recorded prices from Indian stores. Every price has a store and a date. No affiliate links.',
        'freshness': {'checked_today': sum(1 for p in parts if p['last_checked']==datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date().isoformat()), 'oldest_last_checked': min(p['last_checked'] for p in parts)}}
api = ROOT/'api'; api.mkdir(exist_ok=True)
(api/'index.json').write_text(json.dumps({**meta, 'endpoints': ['parts.json','cheapest.json','categories/{category}.json','drops.json']}, indent=1))
(api/'parts.json').write_text(json.dumps({**meta, 'parts': parts}, indent=1))
(api/'cheapest.json').write_text(json.dumps({**meta, 'parts': [
    {k: p[k] for k in ('part','category','brand','cheapest_inr','cheapest_store','cheapest_url','cheapest_day','last_checked','stock')} for p in parts]}, indent=1))
cats = collections.defaultdict(list)
for p in parts: cats[p['category']].append(p)
(api/'categories').mkdir(exist_ok=True)
for cat, rows in cats.items():
    (api/'categories'/f"{re.sub(r'[^a-z0-9]+','-',cat.lower()).strip('-')}.json").write_text(json.dumps({**meta, 'category': cat, 'parts': rows}, indent=1))
_today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()
drops = [p for p in parts if p['stock'] == 'in stock' and p['cheapest_inr'] < p['highest_recorded_inr'] and p['records'] > 1
         and 0 <= (_today - datetime.date.fromisoformat(p['cheapest_day'])).days <= 3]
drops.sort(key=lambda p: (p['cheapest_inr']-p['highest_recorded_inr'])/p['highest_recorded_inr'])
(api/'drops.json').write_text(json.dumps({**meta, 'parts': drops[:100]}, indent=1))
with open(ROOT/'data/dataset.csv','w',newline='') as f:
    w = csv.writer(f); w.writerow(['part','category','brand','cheapest_inr','cheapest_store','last_checked','lowest_recorded_inr','highest_recorded_inr','records'])
    for p in parts:
        safe = lambda v: "'" + v if isinstance(v, str) and v[:1] in '=+@\t\r' else v
        w.writerow([safe(p['part']),safe(p['category']),safe(p['brand']),p['cheapest_inr'],safe(p['cheapest_store']),p['last_checked'],p['lowest_recorded_inr'],p['highest_recorded_inr'],p['records']])
print(f"API generated: {len(parts)} parts, {len(records)} records, {len(cats)} categories, {len(drops)} drops")
