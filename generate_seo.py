#!/usr/bin/env python3
"""Generate static SEO landing pages + sitemap/robots from data/prices.json.
NOTE: there is no plain RTX 4060 in the data (only RTX 4060 Ti variants), so
there is deliberately no rtx-4060 slug; the Ti cards get their own slugs.
Real recorded data only: price, source and date come straight from the records.
Re-run after each daily price update so pages stay fresh."""
import datetime, html, json, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "https://yogeshpadwal16.github.io/tech-verdict-india-pc-price-tracker"
# slug -> exact part name in data/prices.json (top searched parts)
PAGES = {
 # GPU (26)
 "rtx-5060-price-in-india": "Gigabyte RTX 5060 Windforce OC 8GB",
 "rtx-5070-price-in-india": "Inno3D RTX 5070 Twin X2 12GB GDDR7",
 "rx-9060-xt-price-in-india": "PowerColor Reaper RX 9060 XT 16GB",
 "rx-7600-price-in-india": "Gigabyte Radeon RX 7600 Gaming OC 8GB",
 "rtx-3050-price-in-india": "ASUS Dual RTX 3050 OC Edition 6GB",
 "rtx-3060-price-in-india": "Gigabyte RTX 3060 Windforce OC 12GB GDDR6 Graphics Card",
 "rtx-4060-ti-8gb-price-in-india": "Gigabyte GeForce RTX 4060 Ti Eagle 8GB",
 "rtx-4060-ti-16gb-price-in-india": "Inno3D GeForce RTX 4060 Ti Twin X2 16GB GDDR6",
 "rtx-4070-price-in-india": "GALAX GeForce RTX 4070 EX Gamer 12GB GDDR6X",
 "rtx-5050-price-in-india": "Gigabyte RTX 5050 Windforce OC V2 8GB GDDR6",
 "rtx-5060-ti-8gb-price-in-india": "ASUS Dual GeForce RTX 5060 Ti OC Edition 8GB GDDR7",
 "rtx-5060-ti-16gb-price-in-india": "Colorful RTX 5060 Ti Ultra Duo OC 16GB-V White",
 "rtx-5070-ti-price-in-india": "Gigabyte GeForce RTX 5070 Ti WINDFORCE SFF 16GB",
 "rtx-5080-price-in-india": "Inno3D GeForce RTX 5080 X3 16GB GDDR7",
 "rtx-5090-price-in-india": "ZOTAC Gaming GeForce RTX 5090 SOLID OC 32GB GDDR7",
 "rx-6700-xt-price-in-india": "ASUS Dual Radeon RX 6700 XT Standard Edition 12GB GDDR6 Graphics Card",
 "rx-7700-xt-price-in-india": "Sapphire Pure Radeon RX 7700 XT 12GB GDDR6",
 "rx-7800-xt-price-in-india": "PowerColor Hellhound RX 7800 XT OC 16GB GDDR6",
 "rx-7900-gre-price-in-india": "ASRock Radeon RX 7900 GRE Steel Legend OC 16GB GDDR6",
 "rx-7900-xtx-price-in-india": "Sapphire Nitro+ Radeon RX 7900 XTX Vapor-X OC 24GB",
 "rx-9060-xt-8gb-price-in-india": "ASUS Prime Radeon RX 9060 XT 8GB GDDR6 OC Edition",
 "rx-9070-price-in-india": "ASRock Radeon RX 9070 Challenger 16GB",
 "rx-9070-xt-price-in-india": "Sapphire Pulse Radeon RX 9070 XT 16GB",
 "intel-arc-b580-price-in-india": "ASRock Intel Arc B580 Steel Legend 12GB OC GDDR6",
 "intel-arc-b570-price-in-india": "ASRock Intel Arc B570 Challenger 10GB OC",
 "rx-580-price-in-india": "Nextron Radeon RX 580 8GB GDDR5",
 # CPU (24)
 "ryzen-5-5600-price-in-india": "AMD Ryzen 5 5600",
 "ryzen-5-7600-price-in-india": "AMD Ryzen 5 7600",
 "ryzen-7-7800x3d-price-in-india": "AMD Ryzen 7 7800X3D",
 "ryzen-5-9600x-price-in-india": "AMD Ryzen 5 9600X",
 "intel-core-i5-12400f-price-in-india": "Intel Core i5-12400F",
 "intel-core-i3-12100f-price-in-india": "Intel Core i3-12100F",
 "ryzen-5-5500-price-in-india": "AMD Ryzen 5 5500",
 "ryzen-5-5600g-price-in-india": "AMD Ryzen 5 5600G",
 "ryzen-5-5600x-price-in-india": "AMD Ryzen 5 5600X",
 "ryzen-7-5800x3d-price-in-india": "AMD Ryzen 7 5800X3D",
 "ryzen-5-7500f-price-in-india": "AMD Ryzen 5 7500F",
 "ryzen-5-7600x-price-in-india": "AMD Ryzen 5 7600X",
 "ryzen-9-7900x-price-in-india": "AMD Ryzen 9 7900X",
 "ryzen-9-7950x-price-in-india": "AMD Ryzen 9 7950X",
 "ryzen-7-9700x-price-in-india": "AMD Ryzen 7 9700X",
 "ryzen-7-9800x3d-price-in-india": "AMD Ryzen 7 9800X3D",
 "ryzen-9-9900x-price-in-india": "AMD Ryzen 9 9900X",
 "ryzen-9-9950x-price-in-india": "AMD Ryzen 9 9950X",
 "intel-core-i5-13400f-price-in-india": "Intel Core i5-13400F",
 "intel-core-i5-14400f-price-in-india": "Intel Core i5-14400F",
 "intel-core-i5-14600k-price-in-india": "Intel Core i5-14600K",
 "intel-core-i7-14700k-price-in-india": "Intel Core i7-14700K",
 "intel-core-i9-14900k-price-in-india": "Intel Core i9-14900K",
 "intel-core-ultra-7-265k-price-in-india": "Intel Core Ultra 7 265K",
 # RAM (12)
 "corsair-vengeance-16gb-ddr5-6000-price-in-india": "Corsair Vengeance 16GB DDR5-6000",
 "gskill-ripjaws-v-16gb-ddr4-3200-price-in-india": "G.Skill Ripjaws V 16GB DDR4-3200 CL16",
 "corsair-vengeance-32gb-ddr5-6000-price-in-india": "Corsair Vengeance 32GB DDR5-6000",
 "gskill-trident-z5-rgb-32gb-ddr5-6000-price-in-india": "G.Skill Trident Z5 RGB 32GB (2x16GB) DDR5 6000MT/s CL36 RAM",
 "gskill-ripjaws-s5-16gb-ddr5-6000-price-in-india": "G.Skill Ripjaws S5 16GB DDR5-6000 CL36",
 "gskill-ripjaws-v-8gb-ddr4-3200-price-in-india": "G.Skill Ripjaws V 8GB DDR4-3200 CL16",
 "kingston-fury-beast-16gb-ddr5-6000-price-in-india": "Kingston Fury Beast 16GB DDR5-6000 CL30",
 "xpg-lancer-rgb-16gb-ddr5-6000-price-in-india": "ADATA XPG Lancer RGB 16GB (1x16GB) DDR5-6000 CL30 Black",
 "crucial-16gb-ddr5-5600-price-in-india": "Crucial 16GB DDR5-5600 CL46",
 "teamgroup-t-force-delta-rgb-16gb-ddr4-3600-price-in-india": "TeamGroup T-Force Delta RGB 16GB DDR4-3600 Black",
 "corsair-vengeance-lpx-16gb-ddr4-3200-price-in-india": "Corsair Vengeance LPX 16GB DDR4-3200",
 "gskill-flare-x5-16gb-ddr5-6000-price-in-india": "G.Skill Flare X5 16GB DDR5-6000 CL36",
 # SSD (12)
 "samsung-990-pro-1tb-price-in-india": "Samsung 990 PRO 1TB NVMe",
 "wd-black-sn7100-1tb-price-in-india": "WD Black SN7100 1TB NVMe",
 "kingston-nv3-1tb-price-in-india": "Kingston NV3 1TB NVMe",
 "samsung-990-pro-2tb-price-in-india": "Samsung 990 PRO 2TB NVMe Gen4",
 "samsung-990-evo-plus-1tb-price-in-india": "Samsung 990 EVO Plus 1TB NVMe",
 "wd-black-sn850x-1tb-price-in-india": "WD Black SN850X 1TB NVMe SSD",
 "wd-black-sn850x-2tb-price-in-india": "WD Black SN850X 2TB NVMe PCIe Gen4 SSD",
 "crucial-p310-1tb-price-in-india": "Crucial P310 1TB NVMe",
 "crucial-bx500-1tb-price-in-india": "Crucial BX500 1TB SATA SSD",
 "samsung-870-evo-1tb-price-in-india": "Samsung 870 EVO 1TB SATA SSD",
 "adata-legend-960-max-1tb-price-in-india": "ADATA Legend 960 Max 1TB NVMe Gen4 SSD",
 "xpg-gammix-s70-blade-1tb-price-in-india": "XPG Gammix S70 Blade 1TB NVMe Gen4",
 # Motherboard (10)
 "msi-b650m-gaming-wifi-price-in-india": "MSI B650M Gaming WiFi",
 "msi-b550-gaming-wifi6e-price-in-india": "MSI B550 Gaming WiFi6E",
 "gigabyte-b650-gaming-x-ax-v2-price-in-india": "Gigabyte B650 GAMING X AX V2",
 "msi-b850-gaming-plus-wifi6e-price-in-india": "MSI B850 Gaming Plus WiFi6E",
 "msi-b760-gaming-plus-wifi-price-in-india": "MSI B760 GAMING PLUS WIFI DDR5",
 "gigabyte-h610m-k-ddr4-price-in-india": "Gigabyte H610M K DDR4",
 "gigabyte-b550m-ds3h-ac-price-in-india": "Gigabyte B550M DS3H AC Wi-Fi",
 "msi-mag-b550-tomahawk-wifi-price-in-india": "MSI MAG B550 Tomahawk WiFi",
 "gigabyte-b650m-aorus-elite-ax-wifi-price-in-india": "Gigabyte B650M Aorus Elite AX WiFi",
 "msi-x870-gaming-plus-wifi-price-in-india": "MSI X870 Gaming Plus WiFi",
 # Monitor (8)
 "lg-ultragear-24gs60f-b-price-in-india": "LG UltraGear 24GS60F-B 24-inch FHD 180Hz IPS Gaming Monitor",
 "lg-ultragear-27gs60qc-price-in-india": "LG UltraGear 27GS60QC 27in QHD 180Hz",
 "samsung-odyssey-g5-27-qhd-price-in-india": "Samsung Odyssey G5 27in QHD 165Hz",
 "samsung-odyssey-g7-27-4k-price-in-india": "Samsung Odyssey G7 27in 4K IPS 144Hz (LS27DG700EWXXL)",
 "acer-nitro-vg240y-x1-price-in-india": "Acer Nitro VG240Y X1 23.8in FHD 200Hz",
 "acer-nitro-xv272u-x1-price-in-india": "Acer Nitro XV272U X1 27-inch WQHD 200Hz IPS Gaming Monitor",
 "asus-tuf-gaming-vg249q3a-price-in-india": "ASUS TUF Gaming VG249Q3A 23.8in FHD 180Hz",
 "gigabyte-gs25f2a-price-in-india": "Gigabyte GS25F2A 24.5in FHD 240Hz",
 # PSU (8)
 "corsair-rm750-price-in-india": "Corsair RM750 750W Gold",
 "corsair-cx650-price-in-india": "Corsair CX650 650W Bronze",
 "corsair-rm850e-price-in-india": "Corsair RM850e 850W Gold",
 "corsair-cx550-price-in-india": "Corsair CX550 550W Bronze",
 "corsair-cx750-price-in-india": "Corsair CX750 750W Bronze",
 "msi-mag-a650bn-price-in-india": "MSI MAG A650BN 650W Bronze",
 "msi-mag-a750gl-price-in-india": "MSI MAG A750GL 750W Gold",
 "msi-mag-a850gl-price-in-india": "MSI MAG A850GL PCIE5",
}
def json_ld(obj):
    """JSON safe to embed in <script>: a part name containing </script>
    (or <!--) must not break out of the JSON-LD block."""
    return (json.dumps(obj, ensure_ascii=False)
            .replace("<", "\\u003c").replace(">", "\\u003e")
            .replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))

def safe_url(u):
    """Only http(s) data URLs may become href/src (no javascript:)."""
    u = str(u or "").strip()
    return u if u.lower().startswith(("https://", "http://")) else ""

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

def stock_state(row):
    """Exact stock mapping: only the two recorded values are known.

    Anything else (missing, "not in stock", a future label) is unknown,
    never guessed from a substring.
    """
    stock = str(row.get("stock") or "").strip().lower()
    if stock == "in stock": return "in"
    if stock == "out of stock": return "out"
    return None

def select_latest_offer(rows):
    """The one latest-day record shown, structured and judged.

    Prefer the cheapest confirmed in-stock offer on the newest day, then
    the cheapest stock-unknown offer, then out-of-stock. Input order must
    never decide which observation the page describes.
    """
    rows = [r for r in rows if "pickpcparts" not in r["source"].lower()]
    if not rows: return None
    last_day = max(r["day"] for r in rows)
    same_day = [r for r in rows if r["day"] == last_day]
    for state in ("in", None, "out"):
        candidates = [r for r in same_day if stock_state(r) == state]
        if candidates:
            return min(candidates, key=lambda r: r["price_inr"])
    return None  # unreachable: every row has one of the three states

def verdict(rows, today=None, selected=None):
    """Same rule as the site/CLI: BUY only fresh in-stock at in-stock low.

    ``selected`` is the exact record the page displays; the verdict must
    judge that observation, not whichever row happens to be last.
    """
    rows = [r for r in rows if "pickpcparts" not in r["source"].lower()]
    if not rows: return "WAIT"
    latest = selected or select_latest_offer(rows)
    ins = [r["price_inr"] for r in rows if stock_state(r) == "in"]
    today = today or datetime.datetime.now(
        datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date()
    try: age = (today - datetime.date.fromisoformat(latest["day"])).days
    except ValueError: age = 999
    fresh_in = stock_state(latest) == "in" and 0 <= age <= 3
    if len(ins) > 1 and fresh_in and latest["price_inr"] <= min(ins) \
            and max(ins) > min(ins) and latest["price_inr"] <= statistics.median(ins):
        return "BUY"
    if len(ins) > 1 and fresh_in and latest["price_inr"] > statistics.median(ins) * 1.10:
        return "SKIP FOR NOW"
    return "WAIT"

def page(slug, part, rows, total_parts, related=(), today=None):
    rows = sorted([r for r in rows if "pickpcparts" not in r["source"].lower()],
                  key=lambda r: r["day"])
    latest = select_latest_offer(rows)
    prices = [r["price_inr"] for r in rows]
    low, med = min(prices), round(statistics.median(prices))
    v = verdict(rows, today=today, selected=latest)
    e = html.escape
    title = f"{part} Price in India — {inr(latest['price_inr'])} ({latest['day']}) | Tech Verdict India"
    desc = (f"{part} recorded at {inr(latest['price_inr'])} at {latest['source']} on {latest['day']}. "
            f"Verdict: {v}. Recorded low {inr(low)}, usual {inr(med)}. Real prices from Indian stores, source and date on every part.")
    offer = {"@type": "Offer", "priceCurrency": "INR", "price": latest["price_inr"],
             "url": safe_url(latest.get("url")) or f"{BASE}/", "seller": {"@type": "Organization", "name": latest["source"]}}
    state = stock_state(latest)
    if state == "out": offer["availability"] = "https://schema.org/OutOfStock"
    elif state == "in": offer["availability"] = "https://schema.org/InStock"
    # Unknown stock: omit availability rather than inventing it.
    stock_label = {"in": "in stock", "out": "out of stock"}.get(
        state, "stock not recorded")
    ld = {"@context": "https://schema.org", "@type": "Product", "name": part,
          "brand": {"@type": "Brand", "name": latest.get("brand", "")},
          "image": latest.get("image", ""), "offers": offer}
    hist = "".join(
        f"<tr><td>{e(r['day'])}</td><td class='num'><b>{inr(r['price_inr'])}</b></td><td>"
        + (f"<a target='_blank' rel='noopener' href='{e(safe_url(r['url']))}'>{e(r['source'])} ↗</a>" if safe_url(r.get("url")) else e(r["source"]))
        + "</td></tr>" for r in reversed(rows))
    store_btn = (f"<a class='btn primary' target='_blank' rel='noopener' href='{e(safe_url(latest['url']))}'>Check store ↗</a>"
                 if safe_url(latest.get("url")) else "")
    related_html = ""
    if related:
        links = " · ".join(f"<a href='{e(s)}.html'>{e(p)}</a>" for s, p in related)
        related_html = f"<h2>More tracked prices</h2><p class='meta'>{links}</p>"
    img = (f"<div class='imgwrap'><img src='{e(safe_url(latest['image']))}' alt='{e(part)}' loading='lazy'></div>"
           if safe_url(latest.get("image")) else "")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}/parts/{slug}.html">
<link rel="icon" href="../logo-round.png">
<meta property="og:type" content="product"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}/parts/{slug}.html">
<meta property="og:image" content="{e(safe_url(latest.get('image')) or BASE + '/logo-round.png')}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json_ld(ld)}</script>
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
<div class="top"><img src="../logo-round.png" alt="Tech Verdict India"><a href="../">Tech Verdict <span>India</span> · PC Price Tracker</a></div>
<h1>{e(part)} price in India</h1>
<p class="meta">Real recorded price from an Indian store — source and date shown, never invented. One clear verdict: <b>BUY / WAIT / SKIP</b>.</p>
<div class="card">{img}
<div class="price">{inr(latest['price_inr'])}</div>
<p class="meta">{e(latest['source'])} · checked {e(latest['day'])} · {stock_label} · recorded low {inr(low)} · usual {inr(med)} · {len(rows)} recorded price(s)</p>
<span class="verdict">VERDICT: {v}</span><br>
{store_btn}<a class="btn" href="../">All {total_parts} tracked parts →</a>
<h2>Price history</h2>
<table><tr><th>Date</th><th class="num">Price</th><th>Store</th></tr>{hist}</table>
{related_html}
<p class="meta">Prices are recorded daily directly from Indian stores and are not live — always confirm the current price and stock at the store before paying. Store links may become affiliate links later; verdicts stay independent.</p>
</div>
<footer><b>No fake prices. Ever.</b><br>Built &amp; maintained by <b>Yogesh Padwal</b> · <a href="../">Tech Verdict India PC Price Tracker</a></footer>
</div></body></html>
"""

def main():
    rows = json.loads((ROOT / "data/prices.json").read_text())
    by_part = {}
    for r in rows: by_part.setdefault(r["part"], []).append(r)
    last = max(r["day"] for r in rows)
    # Honest generation: a mapped part that is no longer in the data is
    # skipped with a warning (no crash, no fake/stale page, no sitemap entry).
    todo, skipped = [], []
    for slug, part in PAGES.items():
        assert re.fullmatch(r"[a-z0-9-]+-price-in-india", slug), f"bad slug: {slug}"
        if part not in by_part:
            print(f"WARNING: skipping {slug}: part not in data: {part}", file=sys.stderr)
            skipped.append(slug)
            continue
        todo.append((slug, part))
    def category(part):
        return sorted(by_part[part], key=lambda r: r["day"])[-1].get("category", "")
    urls = [(f"{BASE}/", last)]
    keep = {f"{slug}.html" for slug, _ in todo}
    parts_dir = ROOT / "parts"
    if parts_dir.exists():
        for old in parts_dir.glob("*.html"):
            if old.name not in keep:
                old.unlink()  # orphan page for a part no longer in data
    for slug, part in todo:
        related = [(s, p) for s, p in todo
                   if s != slug and category(p) == category(part)][:6]
        (ROOT / "parts").mkdir(exist_ok=True)
        (ROOT / "parts" / f"{slug}.html").write_text(
            page(slug, part, by_part[part], sum(1 for rs in by_part.values() if any("pickpcparts" not in r["source"].lower() for r in rs)), related))
        urls.append((f"{BASE}/parts/{slug}.html",
                     max(r["day"] for r in by_part[part])))
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join(f"  <url><loc>{u}</loc><lastmod>{lm}</lastmod></url>\n" for u, lm in urls)
               + "</urlset>\n")
    (ROOT / "sitemap.xml").write_text(sitemap)
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"generated {len(todo)} SEO pages ({len(skipped)} skipped) + sitemap.xml "
          f"({len(urls)} urls) + robots.txt, lastmod {last}")

if __name__ == "__main__":
    main()
