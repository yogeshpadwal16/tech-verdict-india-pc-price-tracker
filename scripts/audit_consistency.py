#!/usr/bin/env python3
"""Visitor-eye consistency audit: every public surface must agree with
the data. Run before reporting any tracker change done, and after every
publish. Exit 1 on any mismatch so an outsider never finds it first.

Checks: committed SEO pages vs selected record (price/seller/date/
availability), sitemap vs pages, API counts and cheapest vs recomputed,
dataset rows, README headline counts, eligible-page count.
"""
import csv
import importlib.util
import io
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("seo", ROOT / "generate_seo.py")
seo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seo)

problems = []


def check(label, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + label + (f" — {detail}" if detail else ""))
    if not ok:
        problems.append(label)


rows = json.loads((ROOT / "data/prices.json").read_text())
by_part = {}
for r in rows:
    by_part.setdefault(r["part"], []).append(r)
genuine = [p for p, rs in by_part.items()
           if any("pickpcparts" not in r["source"].lower() for r in rs)]
stores = {r["source"] for r in rows if "pickpcparts" not in r["source"].lower()}

# SEO pages vs selected record
eligible = [p for p in seo.PAGES.values() if p in by_part]
pages = list((ROOT / "parts").glob("*.html"))
check("eligible pages == committed pages", len(eligible) == len(pages),
      f"{len(eligible)} eligible, {len(pages)} pages")
bad = []
for slug, part in seo.PAGES.items():
    if part not in by_part:
        continue
    text = (ROOT / "parts" / f"{slug}.html").read_text()
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
    offer = json.loads(m.group(1))["offers"] if m else {}
    sel = seo.select_latest_offer(by_part[part])
    expected = {"in": "https://schema.org/InStock",
                "out": "https://schema.org/OutOfStock"}.get(seo.stock_state(sel))
    if not (offer.get("price") == sel["price_inr"]
            and offer.get("seller", {}).get("name") == sel["source"]
            and offer.get("availability") == expected
            and f"checked {sel['day']}" in text):
        bad.append(slug)
check("SEO page offers match selected records", not bad,
      f"{len(bad)} mismatched: {bad[:5]}")
sitemap = (ROOT / "sitemap.xml").read_text()
check("sitemap /parts/ count == pages", sitemap.count("/parts/") == len(pages))

# API vs data
api = json.loads((ROOT / "api/index.json").read_text())
check("API parts == genuine parts", api["parts"] == len(genuine),
      f"api {api['parts']}, data {len(genuine)}")
direct = [r for r in rows if "pickpcparts" not in r["source"].lower()
          and "cross-check" not in r["source"].lower()]
check("API records == direct records", api["records"] == len(direct),
      f"api {api['records']}, direct {len(direct)}")
api_parts = json.loads((ROOT / "api/parts.json").read_text())["parts"]
mismatch = []
for p in api_parts:
    rs = [r for r in by_part[p["part"]] if "pickpcparts" not in r["source"].lower()]
    by_store = {}
    for r in sorted(rs, key=lambda x: x["day"]):
        by_store[r["source"].lower()] = r
    latest = list(by_store.values())
    ins = [r for r in latest if r.get("stock") == "in stock"]
    not_out = [r for r in latest if r.get("stock") != "out of stock"]
    cheap = min(ins or not_out or latest, key=lambda r: r["price_inr"])
    if cheap["price_inr"] != p["cheapest_inr"] or cheap["source"] != p["cheapest_store"]:
        mismatch.append(p["part"])
check("API cheapest matches recomputed", not mismatch,
      f"{len(mismatch)} mismatched: {mismatch[:5]}")

# Dataset + README headline counts
dataset = list(csv.DictReader(io.StringIO((ROOT / "data/dataset.csv").read_text())))
check("dataset rows == genuine parts", len(dataset) == len(genuine))
readme = (ROOT / "README.md").read_text()
check("README part count", f"{len(genuine):,}" in readme)
check("README store count", f"{len(stores)} direct Indian stores" in readme)
check("README SEO page count", f"{len(eligible)} part price pages" in readme)

print(f"\n{len(problems)} problem(s)" if problems else "\nAll surfaces agree.")
sys.exit(1 if problems else 0)
