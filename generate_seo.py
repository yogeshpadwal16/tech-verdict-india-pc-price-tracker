#!/usr/bin/env python3
"""Generate static SEO landing pages + sitemap/robots from data/prices.json.
Real recorded data only: price, source and date come straight from the records.
Re-run after each daily price update so pages stay fresh."""
import html, json, statistics
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker"
# slug -> exact part name in data/prices.json (top searched parts)
PAGES = {
 "rtx-5060-price-in-india": "Gigabyte RTX 5060 Windforce OC 8GB",
 "rtx-4060-price-in-india": "ASUS Dual GeForce RTX 4060 V2 OC Edition 8GB GDDR6",
 "rx-9060-xt-price-in-india": "PowerColor Reaper RX 9060 XT 16GB",
 "ryzen-5-5600-price-in-india": "AMD Ryzen 5 5600",
 "ryzen-5-7600-price-in-india": "AMD Ryzen 5 7600",
 "ryzen-7-7800x3d-price-in-india": "AMD Ryzen 7 7800X3D",
 "intel-core-i5-12400f-price-in-india": "Intel Core i5-12400F",
 "intel-core-i3-12100f-price-in-india": "Intel Core i3-12100F",
 "samsung-990-pro-1tb-price-in-india": "Samsung 990 PRO 1TB NVMe",
 "wd-black-sn7100-1tb-price-in-india": "WD Black SN7100 1TB NVMe",
 "kingston-nv3-1tb-price-in-india": "Kingston NV3 1TB NVMe",
 "msi-b650m-gaming-wifi-price-in-india": "MSI B650M Gaming WiFi",
 "msi-b550-gaming-wifi6e-price-in-india": "MSI B550 Gaming WiFi6E",
 "corsair-vengeance-16gb-ddr5-6000-price-in-india": "Corsair Vengeance 16GB DDR5-6000",
 "gskill-ripjaws-v-16gb-ddr4-3200-price-in-india": "G.Skill Ripjaws V 16GB DDR4-3200 CL16",
 "corsair-rm750-price-in-india": "Corsair RM750 750W Gold",
 "corsair-cx650-price-in-india": "Corsair CX650 650W Bronze",
 "rtx-5070-price-in-india": "Inno3D RTX 5070 Twin X2 12GB GDDR7",
 "rx-7600-price-in-india": "Gigabyte Radeon RX 7600 Gaming OC 8GB",
 "ryzen-5-9600x-price-in-india": "AMD Ryzen 5 9600X",
}
def fmt(n): return "₹" + f"{n:,}".replace(",", ",")  # en-IN grouping below
def inr(n):
    s = str(n)
    if len(s) <= 3: return "₹" + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return "₹" + ",".join(parts + [tail])

def verdict(rows):
    prices = [r["price_inr"] for r in rows]
    latest, med = rows[-1]["price_inr"], statistics.median(prices)
    if len(rows) > 1 and latest <= med: return "BUY"
    if len(rows) > 1 and latest > med * 1.10: return "SKIP FOR NOW"
    return "WAIT"

def page(slug, part, rows, total_parts):
    rows = sorted(rows, key=lambda r: r["day"])
    latest = rows[-1]
    prices = [r["price_inr"] for r in rows]
    low, med = min(prices), round(statistics.median(prices))
    v = verdict(rows)
    e = html.escape
    title = f"{part} Price in India — {inr(latest['price_inr'])} ({latest['day']}) | Tech Verdict India"
    desc = (f"{part} recorded at {inr(latest['price_inr'])} at {latest['source']} on {latest['day']}. "
            f"Verdict: {v}. Recorded low {inr(low)}, usual {inr(med)}. Real prices from Indian stores, source and date on every part.")
    offer = {"@type": "Offer", "priceCurrency": "INR", "price": latest["price_inr"],
             "url": latest.get("url") or f"{BASE}/", "seller": {"@type": "Organization", "name": latest["source"]}}
    stock = str(latest.get("stock", "")).lower()
    if "out" in stock: offer["availability"] = "https://schema.org/OutOfStock"
    elif "in stock" in stock: offer["availability"] = "https://schema.org/InStock"
    ld = {"@context": "https://schema.org", "@type": "Product", "name": part,
          "brand": {"@type": "Brand", "name": latest.get("brand", "")},
          "image": latest.get("image", ""), "offers": offer}
    hist = "".join(
        f"<tr><td>{e(r['day'])}</td><td class='num'><b>{inr(r['price_inr'])}</b></td><td>"
        + (f"<a target='_blank' rel='noopener sponsored' href='{e(r['url'])}'>{e(r['source'])} ↗</a>" if r.get("url") else e(r["source"]))
        + "</td></tr>" for r in reversed(rows))
    store_btn = (f"<a class='btn primary' target='_blank' rel='noopener sponsored' href='{e(latest['url'])}'>Check store ↗</a>"
                 if latest.get("url") else "")
    img = (f"<div class='imgwrap'><img src='{e(latest['image'])}' alt='{e(part)}' loading='lazy'></div>"
           if latest.get("image") else "")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}/{slug}.html">
<link rel="icon" href="logo-round.png">
<meta property="og:type" content="product"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}/{slug}.html">
<meta property="og:image" content="{e(latest.get('image') or BASE + '/logo-round.png')}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
body{{margin:0;font-family:Inter,system-ui,sans-serif;background:#faf7f0;color:#211a0e}}
.wrap{{max-width:860px;margin:auto;padding:28px 20px 56px}}
.top{{display:flex;align-items:center;gap:12px}} .top img{{width:48px;height:48px;border-radius:50%}}
.top a{{color:#211a0e;text-decoration:none;font-weight:800}} .top span{{color:#96690a}}
h1{{font-family:Fraunces,Georgia,serif;font-size:clamp(30px,5.5vw,46px);line-height:1.1;letter-spacing:-.02em;margin:28px 0 8px}}
.card{{background:#fff;border-radius:30px;padding:30px;box-shadow:0 12px 40px rgba(90,70,20,.08);margin-top:22px}}
*{{box-sizing:border-box}}
.imgwrap{{background:#fff;border:1px solid rgba(60,45,10,.09);border-radius:24px;display:grid;place-items:center;padding:24px;height:348px;overflow:hidden}}
.imgwrap img{{display:block;width:auto;height:auto;max-width:100%;max-height:100%;min-width:0;min-height:0;object-fit:contain;object-position:center}}
.price{{font-size:44px;font-weight:850;letter-spacing:-.03em;margin:20px 0 4px}}
.meta{{color:#5f5a4e;line-height:1.65}} .verdict{{display:inline-block;background:#fdf3d7;color:#8a6d00;font-weight:850;border-radius:999px;padding:7px 16px;font-size:13px;letter-spacing:.06em}}
.btn{{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:13px 26px;border-radius:999px;border:1px solid rgba(60,45,10,.12);background:#fff;color:#211a0e;font-weight:750;text-decoration:none;margin:14px 8px 0 0}}
.btn.primary{{background:#1d1d1f;color:#f5d98b}}
table{{width:100%;border-collapse:collapse;font-size:15px;margin-top:10px}} td,th{{padding:11px 9px;border-bottom:1px solid rgba(60,45,10,.09);text-align:left}}
.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}} a{{color:#96690a;font-weight:650}}
footer{{text-align:center;color:#5f5a4e;font-size:14px;line-height:1.7;margin-top:36px}}
</style></head><body><div class="wrap">
<div class="top"><img src="logo-round.png" alt="Tech Verdict India"><a href="./">Tech Verdict <span>India</span> · PC Price Tracker</a></div>
<h1>{e(part)} price in India</h1>
<p class="meta">Real recorded price from an Indian store — source and date shown, never invented. One clear verdict: <b>BUY / WAIT / SKIP</b>.</p>
<div class="card">{img}
<div class="price">{inr(latest['price_inr'])}</div>
<p class="meta">{e(latest['source'])} · checked {e(latest['day'])} · recorded low {inr(low)} · usual {inr(med)} · {len(rows)} recorded price(s)</p>
<span class="verdict">VERDICT: {v}</span><br>
{store_btn}<a class="btn" href="./">All {total_parts} tracked parts →</a>
<h2>Price history</h2>
<table><tr><th>Date</th><th class="num">Price</th><th>Store</th></tr>{hist}</table>
<p class="meta">Prices are recorded daily directly from Indian stores and are not live — always confirm the current price and stock at the store before paying. Store links may become affiliate links later; verdicts stay independent.</p>
</div>
<footer><b>No fake prices. Ever.</b><br>Built &amp; maintained by <b>Yogesh Padwal</b> · <a href="./">Tech Verdict India PC Price Tracker</a></footer>
</div></body></html>
"""

def main():
    rows = json.loads((ROOT / "data/prices.json").read_text())
    by_part = {}
    for r in rows: by_part.setdefault(r["part"], []).append(r)
    last = max(r["day"] for r in rows)
    urls = [f"{BASE}/"]
    for slug, part in PAGES.items():
        assert part in by_part, f"part not in data: {part}"
        (ROOT / f"{slug}.html").write_text(page(slug, part, by_part[part], len(by_part)))
        urls.append(f"{BASE}/{slug}.html")
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join(f"  <url><loc>{u}</loc><lastmod>{last}</lastmod></url>\n" for u in urls)
               + "</urlset>\n")
    (ROOT / "sitemap.xml").write_text(sitemap)
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"generated {len(PAGES)} SEO pages + sitemap.xml ({len(urls)} urls) + robots.txt, lastmod {last}")

if __name__ == "__main__":
    main()
