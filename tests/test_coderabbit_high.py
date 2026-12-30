"""Regression tests for CodeRabbit high findings (2026-12-30)."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


refresh = load("refresh_prices", "scripts/refresh_prices.py")
seo = load("generate_seo", "generate_seo.py")
INDEX = (ROOT / "index.html").read_text()


def test_shopify_no_variants_available_false_is_out():
    r = refresh.parse_shopify('{"price":10000,"available":false,"title":"X"}')
    assert r["stock"] == "out" and r["price"] is None


def test_shopify_missing_availability_never_invents_stock():
    assert refresh.parse_shopify('{"price":10000,"title":"X"}')["stock"] is None
    r = refresh.parse_shopify(
        '{"price":10000,"variants":[{"price":9000}],"title":"X"}')
    assert r["stock"] is None and r["price"] is None


def test_shopify_uses_available_variant_price():
    r = refresh.parse_shopify(
        '{"price":10000,"variants":[{"price":9000,"available":false},'
        '{"price":11000,"available":true}],"title":"X"}')
    assert r == {"price": 110, "stock": "in", "title": "X"}


def test_shopify_ambiguous_variant_prices_skipped():
    r = refresh.parse_shopify(
        '{"price":10000,"variants":[{"price":9000,"available":true},'
        '{"price":11000,"available":true}],"title":"X"}')
    assert r["stock"] is None and r["price"] is None


def test_json_ld_cannot_break_out_of_script():
    out = seo.json_ld({"name": "x</script><script>alert(1)</script>"})
    assert "</script>" not in out and "<script>" not in out
    assert json.loads(out)["name"].startswith("x</script>")


def test_seo_safe_url_blocks_javascript():
    assert seo.safe_url("javascript:alert(1)") == ""
    assert seo.safe_url(" https://example.com/x ") == "https://example.com/x"


def test_index_xss_guards_present():
    assert "function safeUrl(u)" in INDEX
    assert "outerHTML" not in INDEX
    assert "onclick=\"setCat('" not in INDEX
    assert "onclick=\"goCat('" not in INDEX
    assert "data-cat=\"'+esc(c)+'\"" in INDEX


def test_buy_gate_in_stock_and_fresh():
    assert "stockOfRecord(r)==='in'" in INDEX
    assert "stockOf(p)==='in'&&age>=0&&age<=3" in INDEX
    assert "ageDays(p.latest.day)<=3" in INDEX  # deals exclusion


def test_builder_wording_honest():
    assert "cheapest complete, compatible PC" not in INDEX
    assert "form factor, cooler" in INDEX
    assert "Not checked: cabinet/board form factor" in INDEX


def test_no_conflicting_duplicate_records():
    rows = json.loads((ROOT / "data/prices.json").read_text())
    seen = {}
    for r in rows:
        key = (r["part"], r["source"].lower(), r["day"])
        if key in seen:
            assert seen[key] == r["price_inr"], f"conflicting duplicate {key}"
        seen[key] = r["price_inr"]
