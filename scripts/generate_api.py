#!/usr/bin/env python3
"""Generate the free Open Price API files from data/prices.json.
Run after every daily price update: python3 scripts/generate_api.py
Outputs static JSON under api/ (served by GitHub Pages, CORS-open)."""
import json, csv, collections, pathlib, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
records = json.loads((ROOT/'data/prices.json').read_text())
records = [r for r in records if 'cross-check' not in r.get('source','').lower()]
by_part = collections.defaultdict(list)
for r in records: by_part[r['part']].append(r)
parts = []
for name, rows in sorted(by_part.items()):
    rows.sort(key=lambda r: r['day'])
    latest_day = rows[-1]['day']
    latest = [r for r in rows if r['day'] == latest_day]
    cheapest = min(latest, key=lambda r: r['price_inr'])
    prices = [r['price_inr'] for r in rows]
    parts.append({
        'part': name, 'category': cheapest['category'], 'brand': cheapest['brand'],
        'specs': cheapest.get('specs',''), 'image': cheapest.get('image',''),
        'cheapest_inr': cheapest['price_inr'], 'cheapest_store': cheapest['source'],
        'cheapest_url': cheapest.get('url',''), 'stock': cheapest.get('stock',''),
        'last_checked': latest_day,
        'lowest_recorded_inr': min(prices), 'highest_recorded_inr': max(prices),
        'records': len(rows),
        'stores': [{'store': r['source'], 'price_inr': r['price_inr'], 'day': r['day'],
                    'url': r.get('url',''), 'stock': r.get('stock','')} for r in sorted(latest, key=lambda r: r['price_inr'])],
    })
meta = {'name': 'Tech Verdict India Open PC Price API', 'license': 'MIT',
        'generated': datetime.date.today().isoformat(),
        'parts': len(parts), 'records': len(records),
        'note': 'Real recorded prices from Indian stores. Every price has a store and a date. No affiliate links.',
        'freshness': {'checked_today': sum(1 for p in parts if p['last_checked']==datetime.date.today().isoformat()), 'oldest_last_checked': min(p['last_checked'] for p in parts)}}
api = ROOT/'api'; api.mkdir(exist_ok=True)
(api/'index.json').write_text(json.dumps({**meta, 'endpoints': ['parts.json','cheapest.json','categories/{category}.json','drops.json']}, indent=1))
(api/'parts.json').write_text(json.dumps({**meta, 'parts': parts}, indent=1))
(api/'cheapest.json').write_text(json.dumps({**meta, 'parts': [
    {k: p[k] for k in ('part','category','brand','cheapest_inr','cheapest_store','cheapest_url','last_checked','stock')} for p in parts]}, indent=1))
cats = collections.defaultdict(list)
for p in parts: cats[p['category']].append(p)
(api/'categories').mkdir(exist_ok=True)
for cat, rows in cats.items():
    (api/'categories'/f"{cat.lower()}.json").write_text(json.dumps({**meta, 'category': cat, 'parts': rows}, indent=1))
drops = [p for p in parts if p['cheapest_inr'] < p['highest_recorded_inr'] and p['records'] > 1]
drops.sort(key=lambda p: (p['cheapest_inr']-p['highest_recorded_inr'])/p['highest_recorded_inr'])
(api/'drops.json').write_text(json.dumps({**meta, 'parts': drops[:100]}, indent=1))
with open(ROOT/'data/dataset.csv','w',newline='') as f:
    w = csv.writer(f); w.writerow(['part','category','brand','cheapest_inr','cheapest_store','last_checked','lowest_recorded_inr','highest_recorded_inr','records'])
    for p in parts: w.writerow([p['part'],p['category'],p['brand'],p['cheapest_inr'],p['cheapest_store'],p['last_checked'],p['lowest_recorded_inr'],p['highest_recorded_inr'],p['records']])
print(f"API generated: {len(parts)} parts, {len(records)} records, {len(cats)} categories, {len(drops)} drops")
