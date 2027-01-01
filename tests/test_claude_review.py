"""Regression tests for Muse detailed review (2026-12-30)."""
import datetime
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
INDEX = (ROOT / "index.html").read_text()
SW = (ROOT / "sw.js").read_text()


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cli = load("pc_price_tracker", "pc_price_tracker.py")
seo = load("generate_seo", "generate_seo.py")
TODAY = datetime.date(2026, 12, 30)


def rec(price, day, stock="in stock", source="Store"):
    return cli.Record("Part", price, source, day, stock=stock)


def test_cli_buy_only_fresh_in_stock_at_low():
    rows = [rec(12000, "2026-12-20"), rec(11000, "2026-12-25"),
            rec(10000, "2026-12-30")]
    assert "BUY" in cli.verdict(rows, "Part", today=TODAY)


def test_cli_stale_or_oos_never_buy():
    stale = [rec(12000, "2026-12-10"), rec(10000, "2026-12-15")]
    assert "BUY" not in cli.verdict(stale, "Part", today=TODAY)
    oos = [rec(12000, "2026-12-20"), rec(10000, "2026-12-30", "out of stock")]
    assert "BUY" not in cli.verdict(oos, "Part", today=TODAY)


def test_cli_skip_only_fresh_in_stock():
    rows = [rec(10000, "2026-12-20"), rec(10000, "2026-12-25"),
            rec(13000, "2026-12-30", "out of stock")]
    assert "SKIP" not in cli.verdict(rows, "Part", today=TODAY)


def test_seo_verdict_parity():
    rows = [{"price_inr": 12000, "day": "2026-12-20", "source": "S",
             "stock": "in stock"},
            {"price_inr": 10000, "day": "2026-12-30", "source": "S",
             "stock": "in stock"}]
    assert seo.verdict(rows, today=TODAY) == "BUY"
    rows[-1]["stock"] = "out of stock"
    assert seo.verdict(rows, today=TODAY) == "WAIT"


def test_index_review_fixes_present():
    assert "not available|not in stock|delivery not" in INDEX
    assert "stockOf(p)==='in'&&age>=0&&age<=3&&p.latest.price_inr>bs.med*1.10" in INDEX
    assert "a.category.localeCompare(b.category)" in INDEX  # value sort units
    assert "tabindex=\"-1\" ':'" not in INDEX  # history links reachable
    assert "offlineNote" in INDEX
    assert "#(build=|b=)" in INDEX  # shared build links route
    assert "ramGB(p){const k=p.part.match" in INDEX  # 2x16GB = 32
    assert "stockOfRecord(cur)==='out'" in INDEX  # drops exclude OOS
    assert "recommendedPsu(sel.CPU,sel.GPU).rec" in INDEX


def test_sw_offline_non_home():
    assert re.search(r"tvi-pwa-v\d+", SW)
    assert "if (!isHome) return caches.match('./offline.html')" in SW


def test_api_generator_excludes_crosscheck_and_oos_cheapest():
    src = (ROOT / "scripts/generate_api.py").read_text()
    assert "'pickpcparts' not in" in src
    assert "in_stock or not_out or latest" in src  # OOS never cheapest while a buyable offer exists
    assert "cheapest_day" in src


def test_seo_pages_fresh_and_sitemap_matches():
    pages = list((ROOT / "parts").glob("*.html"))
    sitemap = (ROOT / "sitemap.xml").read_text()
    assert len(pages) == sitemap.count("/parts/")
    assert re.search(r"<lastmod>\d{4}-\d{2}-\d{2}</lastmod>", sitemap)
