"""Issue #8 regression tests: one selected record drives the visible
price/seller, the JSON-LD offer and the verdict, in any input order.
Eligible SEO pages are counted from parts present in the data, not from
the number of slug mappings."""
import datetime
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cli = load("pc_price_tracker", "pc_price_tracker.py")
seo = load("generate_seo", "generate_seo.py")
TODAY = datetime.date(2026, 12, 30)


def row(price, day, stock="in stock", source="Store"):
    r = {"part": "Part", "brand": "Brand", "category": "SSD",
         "price_inr": price, "day": day, "source": source,
         "url": "https://example.com/part", "image": ""}
    if stock is not None:
        r["stock"] = stock
    return r


def json_ld(page_html):
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>',
                  page_html, re.S)
    assert m, "JSON-LD block missing"
    return json.loads(m.group(1))


def test_selected_record_drives_page_jsonld_and_verdict_both_orders():
    history = row(12000, "2026-12-20", source="Old Store")
    selected = row(10000, "2026-12-30", source="Value Store")
    oos = row(15999, "2026-12-30", stock="out of stock", source="Other Store")
    for rows in ([history, selected, oos], [history, oos, selected]):
        assert seo.select_latest_offer(rows) is selected
        html = seo.page("part-price-in-india", "Part", rows, 1500,
                        today=TODAY)
        offer = json_ld(html)["offers"]
        assert offer["price"] == 10000
        assert offer["priceCurrency"] == "INR"
        assert offer["seller"]["name"] == "Value Store"
        assert offer["availability"] == "https://schema.org/InStock"
        assert "₹10,000" in html and "Value Store" in html
        assert "in stock" in html
        assert "VERDICT: BUY" in html


def test_single_row_without_stock_omits_availability():
    rows = [row(10000, "2026-12-30", stock=None)]
    html = seo.page("part-price-in-india", "Part", rows, 1500, today=TODAY)
    offer = json_ld(html)["offers"]
    assert offer["price"] == 10000
    assert "availability" not in offer
    assert "stock not recorded" in html
    assert "VERDICT: WAIT" in html


def test_unrecognised_stock_label_is_unknown_not_in_stock():
    for label in ("not in stock", "available soon", ""):
        rows = [row(10000, "2026-12-30", stock=label)]
        assert seo.stock_state(rows[0]) is None
        offer = json_ld(seo.page("part-price-in-india", "Part", rows, 1500,
                                 today=TODAY))["offers"]
        assert "availability" not in offer


def test_out_of_stock_only_page_says_so_everywhere():
    rows = [row(15999, "2026-12-30", stock="out of stock")]
    html = seo.page("part-price-in-india", "Part", rows, 1500, today=TODAY)
    offer = json_ld(html)["offers"]
    assert offer["availability"] == "https://schema.org/OutOfStock"
    assert "out of stock" in html
    assert "VERDICT: WAIT" in html


def test_cli_verdict_uses_same_selected_offer_both_orders():
    def rec(price, day, stock, source):
        return cli.Record("Part", price, source, day, stock=stock)
    history = rec(12000, "2026-12-20", "in stock", "Old Store")
    selected = rec(10000, "2026-12-30", "in stock", "Value Store")
    oos = rec(15999, "2026-12-30", "out of stock", "Other Store")
    for rows in ([history, selected, oos], [history, oos, selected]):
        out = cli.verdict(rows, "Part", today=TODAY)
        assert "Rs 10,000 at Value Store" in out
        assert "Verdict: BUY" in out


def test_committed_pages_match_selected_record():
    """Publishing-gap guard: a data update that skips regenerating the
    SEO pages must fail here, not silently leave a stale offer live."""
    data = json.loads((ROOT / "data/prices.json").read_text())
    by_part = {}
    for r in data:
        by_part.setdefault(r["part"], []).append(r)
    for slug, part in seo.PAGES.items():
        if part not in by_part:
            continue
        text = (ROOT / "parts" / f"{slug}.html").read_text()
        selected = seo.select_latest_offer(by_part[part])
        offer = json_ld(text)["offers"]
        assert offer["price"] == selected["price_inr"], slug
        assert offer["seller"]["name"] == selected["source"], slug
        expected = {"in": "https://schema.org/InStock",
                    "out": "https://schema.org/OutOfStock"}.get(
                        seo.stock_state(selected))
        assert offer.get("availability") == expected, slug
        assert f"checked {selected['day']}" in text, slug


def test_eligible_pages_counted_from_data_not_mappings():
    data = json.loads((ROOT / "data/prices.json").read_text())
    parts_in_data = {r["part"] for r in data}
    eligible = [part for part in seo.PAGES.values() if part in parts_in_data]
    pages = list((ROOT / "parts").glob("*.html"))
    assert len(pages) == len(eligible)
    readme = (ROOT / "README.md").read_text()
    assert f"{len(eligible)} part price pages" in readme
