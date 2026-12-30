#!/usr/bin/env python3
"""Token-free daily price refresh for Tech Verdict India PC Price Tracker.

Fetches each part's latest store product page and extracts price + stock from
structured data only (Shopify /products/{handle}.js JSON, JSON-LD Product
offers, product meta tags, microdata). No LLM, no HTML price guessing.

Trust rules enforced here:
- Only allowlisted genuine stores (sources already in data/prices.json,
  minus blocked names below). Category/search URLs are never used as a
  product price source.
- A new dated record is appended ONLY when today's price AND an in-stock
  signal are verified on the exact product page, the page title matches the
  part's model tokens, and the price is within +/-40% of the last recorded
  price. Anything else leaves the old record untouched (honest stale date)
  and is logged with a reason for the manual/agent fallback run.
- Out-of-stock pages never produce a record.

Usage:
  python3 scripts/refresh_prices.py [--limit N] [--per-store N]
                                    [--dry-run] [--report PATH]
Default: all parts whose latest record is not dated today (IST), oldest
first. --per-store N caps targets per store (stratified sample for tests).
"""
import argparse, collections, datetime, gzip, html as htmlmod, json, pathlib
import re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-IN,en;q=0.9",
    "Accept-Encoding": "gzip",
}
# Never refresh from these sources (removed/suspect or not a direct store).
BLOCKED_SOURCE_HINTS = ("pickpcparts", "cross-check", "storage hub",
                        "ks computech")
# Marketplaces: bot-walled and seller-ambiguous; manual verification only.
MANUAL_ONLY_DOMAINS = {"www.amazon.in", "amazon.in", "www.flipkart.com",
                       "flipkart.com", "www.croma.com", "croma.com"}
PRICE_BAND = 0.40          # reject >40% move vs last price -> manual review
DOMAIN_GAP_S = 1.2         # polite per-domain spacing
TIMEOUT_S = 12
MAX_RETRIES = 1            # on 429/5xx/network, exponential backoff
# Bot-walled domains (e.g. MDComputers) hang every request; after this many
# consecutive fetch failures, skip the rest of that domain for manual fallback
# instead of stalling the whole run for an hour.
DOMAIN_FAIL_LIMIT = 4


def atomic_write_json(path, obj):
    """Write via temp file + rename so a killed run never truncates data."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1))
    tmp.replace(path)


def today_ist():
    return datetime.datetime.now(IST).date().isoformat()


def is_product_url(url):
    """Reject category/search/collection listing URLs as price sources."""
    p = urllib.parse.urlparse(url)
    path = p.path.lower()
    if "/products/" in path:            # Shopify product (incl. /collections/x/products/y)
        return True
    bad = ("/product-category/", "/category/", "/collections/", "/search",
           "/shop/", "/product-tag/", "/brand/")
    if any(b in path for b in bad):
        return False
    if path in ("", "/"):
        return False
    return True


def fetch(url):
    if not url.lower().startswith("https://"):
        raise ValueError("https-only fetch")
    """GET with retries/backoff. Returns (status, text) or raises."""
    last_err = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
                raw = resp.read(3_000_000)
                if resp.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return resp.status, raw.decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < MAX_RETRIES:
                time.sleep(3 * (2 ** attempt))
                continue
            raise
        except Exception as e:  # network/timeout
            last_err = e
            if attempt < MAX_RETRIES:
                time.sleep(3 * (2 ** attempt))
                continue
            raise
    raise last_err


def shopify_json_url(url):
    m = re.search(r"^(https?://[^/]+)(?:/collections/[^/]+)?/products/([^/?#]+)", url)
    if m:
        return f"{m.group(1)}/products/{m.group(2)}.js"
    return None


def parse_shopify(text):
    """Shopify .js: price in paise, available bool, title.

    Stock is never invented: "in" requires an explicit available=true on
    a variant (or the product when it has no variants). Missing/unknown
    availability returns stock=None so the caller skips the record.
    """
    try:
        d = json.loads(text)
    except Exception:
        return None
    if not isinstance(d, dict) or "price" not in d:
        return None
    title = d.get("title", "")
    variants = d.get("variants") or []
    if variants:
        avail = [v for v in variants if v.get("available") is True]
        if not avail:
            if all(v.get("available") is False for v in variants):
                return {"price": None, "stock": "out", "title": title}
            return {"price": None, "stock": None, "title": title}
        prices = {v.get("price") for v in avail if v.get("price") is not None}
        if len(prices) != 1:
            # Several available variants at different prices: the exact
            # tracked variant cannot be identified from this payload.
            return {"price": None, "stock": None, "title": title}
        return {"price": round(prices.pop() / 100), "stock": "in",
                "title": title}
    if d.get("available") is True:
        return {"price": round(d["price"] / 100), "stock": "in",
                "title": title}
    if d.get("available") is False:
        return {"price": None, "stock": "out", "title": title}
    return {"price": None, "stock": None, "title": title}


def _walk_jsonld(node, out):
    if isinstance(node, dict):
        t = node.get("@type", "")
        if t == "Product" or (isinstance(t, list) and "Product" in t):
            out.append(node)
        for v in node.values():
            _walk_jsonld(v, out)
    elif isinstance(node, list):
        for v in node:
            _walk_jsonld(v, out)


def parse_jsonld(html):
    products = []
    for m in re.finditer(
            r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            html, re.S | re.I):
        try:
            _walk_jsonld(json.loads(m.group(1).strip()), products)
        except Exception:
            continue
    for prod in products:
        offers = prod.get("offers") or {}
        if isinstance(offers, list):
            offers = offers[0] if offers else {}
        cur = str(offers.get("priceCurrency", "INR")).upper()
        if cur not in ("INR", "RS", "₹"):
            continue
        price = offers.get("price") or offers.get("lowPrice")
        if price is None:
            continue
        try:
            price = round(float(str(price).replace(",", "")))
        except ValueError:
            continue
        avail = str(offers.get("availability", "")).lower()
        stock = "in" if "instock" in avail else ("out" if "outofstock" in avail
                                                 or "soldout" in avail else None)
        return {"price": price, "stock": stock, "title": prod.get("name", "")}
    return None


def parse_meta(html):
    price = None
    for pat in (r'(?:product:price:amount|og:price:amount)["\']\s+content=["\']([\d,]+\.?\d*)',
                r'content=["\']([\d,]+\.?\d*)["\']\s+(?:property|name)=["\'](?:product:price:amount|og:price:amount)',
                r'itemprop=["\']price["\'][^>]*content=["\']([\d,]+\.?\d*)',
                r'content=["\']([\d,]+\.?\d*)["\'][^>]*itemprop=["\']price'):
        m = re.search(pat, html, re.I)
        if m:
            price = round(float(m.group(1).replace(",", "")))
            break
    if not price:
        return None
    stock = None
    m = re.search(r'(?:product:availability|og:availability)["\']\s+content=["\']([^"\']+)', html, re.I)
    if m:
        v = m.group(1).lower()
        stock = "in" if "in stock" in v or v == "instock" else ("out" if "out" in v else None)
    if stock is None:
        stock = stock_from_text(html)
    return {"price": price, "stock": stock, "title": page_title(html)}


def stock_from_text(html):
    """Conservative stock signal from visible buy-box text."""
    low = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html,
                 flags=re.S | re.I).lower()
    if re.search(r"\bout of stock\b|\bsold out\b|notify me when", low):
        # Only trust if no add-to-cart affordance competes.
        if "add to cart" not in low and "buy now" not in low:
            return "out"
        return None
    if "add to cart" in low or "buy now" in low or "in stock" in low:
        return "in"
    return None


def page_title(html):
    m = re.search(r'property=["\']og:title["\']\s+content=["\']([^"\']+)', html, re.I)
    if not m:
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    return htmlmod.unescape(m.group(1)).strip() if m else ""


STOP = {"the", "and", "with", "for", "graphics", "card", "memory", "kit",
        "desktop", "gaming", "series", "edition", "india", "buy", "online",
        "price", "best", "new"}


def _tokens(name):
    # Split letter/digit boundaries so CSK850 == "CSK 850W", 3200MHz == 3200.
    raw = re.findall(r"[a-z]+|\d+", name.lower())
    return [t for t in raw if t not in ("mhz", "mt", "s", "w", "x")]


def model_tokens(name):
    return [t for t in _tokens(name) if len(t) >= 2 and t not in STOP]


def title_matches(part, title):
    """Exact-model sanity: digit-bearing tokens (model numbers) must mostly
    appear in the page title; overall token overlap must be decent."""
    if not title:
        return False
    tt = set(_tokens(title))
    toks = model_tokens(part)
    if not toks:
        return False
    digit_toks = [t for t in toks if any(c.isdigit() for c in t)]
    if digit_toks:
        hit = sum(1 for t in digit_toks if t in tt)
        if hit / len(digit_toks) < 0.6:
            return False
    # Discriminating variant tokens must match exactly (Ti vs non-Ti etc.)
    disc = {"ti", "super", "xt", "xtx", "x3d", "gre", "oc"}
    if {t for t in toks if t in disc} != {t for t in tt if t in disc}:
        # only fail when part has a discriminating token title lacks
        if {t for t in toks if t in disc} - tt:
            return False
    return sum(1 for t in toks if t in tt) / len(toks) >= 0.5


def verify_one(rec):
    """Returns (status, detail_dict). status: verified|skipped|failed."""
    url = rec.get("url") or ""
    source = rec.get("source", "")
    if any(h in source.lower() for h in BLOCKED_SOURCE_HINTS):
        return "skipped", {"reason": "blocked_source"}
    domain = urllib.parse.urlparse(url).netloc.lower()
    if domain in MANUAL_ONLY_DOMAINS:
        return "skipped", {"reason": "manual_only_marketplace"}
    if not url or not is_product_url(url):
        return "skipped", {"reason": "no_product_url"}

    parsed, method = None, None
    sj = shopify_json_url(url)
    if sj:
        try:
            _, text = fetch(sj)
            parsed = parse_shopify(text)
            if parsed:
                method = "shopify_json"
        except Exception:
            parsed = None  # fall through to HTML parsers
    if not parsed:
        try:
            _, html = fetch(url)
        except urllib.error.HTTPError as e:
            return "failed", {"reason": f"http_{e.code}"}
        except Exception as e:
            return "failed", {"reason": f"fetch_error:{type(e).__name__}"}
        if re.search(r"captcha|are you a robot|verify you are human|"
                     r"attention required|cloudflare", html[:20000], re.I) \
                and "ld+json" not in html:
            return "failed", {"reason": "bot_wall"}
        parsed = parse_jsonld(html)
        method = "json_ld" if parsed else None
        if not parsed:
            parsed = parse_meta(html)
            method = "meta" if parsed else None
        if parsed and parsed.get("stock") is None:
            parsed["stock"] = stock_from_text(html)
        if parsed and not parsed.get("title"):
            parsed["title"] = page_title(html)
    if not parsed or not parsed.get("price"):
        if parsed and parsed.get("stock") == "out":
            return "skipped", {"reason": "out_of_stock", "method": method}
        return "failed", {"reason": "no_structured_price"}
    if parsed.get("stock") == "out":
        return "skipped", {"reason": "out_of_stock", "method": method,
                           "seen_price": parsed["price"]}
    if parsed.get("stock") != "in":
        return "skipped", {"reason": "stock_unverified", "method": method,
                           "seen_price": parsed["price"]}
    if not title_matches(rec["part"], parsed.get("title", "")):
        return "skipped", {"reason": "title_mismatch", "method": method,
                           "seen_price": parsed["price"],
                           "page_title": parsed.get("title", "")[:120]}
    price, last = parsed["price"], rec["price_inr"]
    if not (500 <= price <= 2_000_000):
        return "skipped", {"reason": "price_out_of_range", "seen_price": price}
    if last and abs(price - last) / last > PRICE_BAND:
        return "skipped", {"reason": "price_jump_manual_review",
                           "seen_price": price, "last_price": last,
                           "method": method}
    return "verified", {"price": price, "method": method}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="max targets (0=all)")
    ap.add_argument("--per-store", type=int, default=0,
                    help="cap targets per store (stratified sample)")
    ap.add_argument("--dry-run", action="store_true",
                    help="verify only; never write data/prices.json")
    ap.add_argument("--report", default=str(ROOT / "data" / "refresh-report.json"))
    args = ap.parse_args()

    today = today_ist()
    records = json.loads((ROOT / "data" / "prices.json").read_text())
    latest = {}
    for r in records:
        k = (r["category"], r["part"])
        if k not in latest or r["day"] > latest[k]["day"]:
            latest[k] = r
    targets = sorted((r for r in latest.values() if r["day"] != today),
                     key=lambda r: (r["day"], r["source"], r["part"]))
    if args.per_store:
        seen, picked = collections.Counter(), []
        for r in targets:
            if seen[r["source"]] < args.per_store:
                picked.append(r)
                seen[r["source"]] += 1
        targets = picked
    if args.limit:
        targets = targets[:args.limit]

    results, new_records = [], []
    total_appended = 0
    last_hit = {}
    domain_fails = collections.Counter()
    existing_today = {(r["part"], r["source"]) for r in records
                      if r["day"] == today}
    for i, rec in enumerate(targets, 1):
        domain = urllib.parse.urlparse(rec.get("url") or "").netloc.lower()
        if domain and domain_fails[domain] >= DOMAIN_FAIL_LIMIT:
            status, detail = "failed", {"reason": "domain_circuit_open"}
        else:
            wait = DOMAIN_GAP_S - (time.time() - last_hit.get(domain, 0))
            if wait > 0:
                time.sleep(wait)
            status, detail = verify_one(rec)
            last_hit[domain] = time.time()
            reason = str(detail.get("reason", ""))
            if status == "failed" and (reason.startswith("fetch_error")
                                       or reason == "bot_wall"
                                       or reason.startswith("http_")):
                domain_fails[domain] += 1
            elif status == "verified":
                domain_fails[domain] = 0
        row = {"part": rec["part"], "source": rec["source"],
               "last_day": rec["day"], "last_price": rec["price_inr"],
               "status": status, **detail}
        results.append(row)
        if status == "verified" and (rec["part"], rec["source"]) not in existing_today:
            new = {k: rec[k] for k in
                   ("category", "brand", "part", "source", "url", "specs", "image")
                   if rec.get(k)}
            new.update(price_inr=detail["price"], day=today, stock="in stock")
            new_records.append(new)
            existing_today.add((rec["part"], rec["source"]))
        if i % 50 == 0:
            print(f"  ...{i}/{len(targets)}", flush=True)
            # Checkpoint: persist verified records so a stalled/killed run
            # never loses them (they stay valid dated records).
            if new_records and not args.dry_run:
                records.extend(new_records)
                atomic_write_json(ROOT / "data" / "prices.json", records)
                total_appended += len(new_records)
                print(f"  checkpoint: appended {len(new_records)}", flush=True)
                new_records = []

    by_store = {}
    for row in results:
        s = by_store.setdefault(row["source"],
                                {"attempted": 0, "verified": 0,
                                 "skipped": 0, "failed": 0})
        s["attempted"] += 1
        s[row["status"]] += 1
    reasons = collections.Counter(r.get("reason", "verified") for r in results)
    summary = {"date": today, "attempted": len(results),
               "verified": sum(1 for r in results if r["status"] == "verified"),
               "skipped": sum(1 for r in results if r["status"] == "skipped"),
               "failed": sum(1 for r in results if r["status"] == "failed"),
               "dry_run": args.dry_run, "by_store": by_store,
               "reasons": dict(reasons)}
    pathlib.Path(args.report).write_text(
        json.dumps({"summary": summary, "results": results}, indent=1))
    print(json.dumps({k: summary[k] for k in
                      ("date", "attempted", "verified", "skipped", "failed",
                       "reasons")}, indent=1))
    for store, s in sorted(by_store.items(), key=lambda kv: -kv[1]["attempted"]):
        print(f"  {store}: {s['verified']}/{s['attempted']} verified "
              f"(skipped {s['skipped']}, failed {s['failed']})")

    if new_records and not args.dry_run:
        records.extend(new_records)
        atomic_write_json(ROOT / "data" / "prices.json", records)
        total_appended += len(new_records)
        print(f"appended {total_appended} verified records for {today}")
    elif args.dry_run:
        print(f"dry-run: {len(new_records)} records would be appended; "
              "data/prices.json untouched")
    # Machine-readable line for the workflow commit message.
    print(f"VERIFIED_COUNT={total_appended}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
