import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from pc_price_tracker import Record, verdict


def rec(part, price, day):
    return Record(part, price, "test", day)


def test_no_data():
    assert verdict([], "Example part") == "No prices recorded for 'Example part' yet."


def test_single_price_waits():
    rows = [rec("Example part", 1000, "2026-12-13")]
    assert verdict(rows, "Example part").endswith(
        "Verdict: WAIT (only one price recorded; track a few days first)"
    )


@pytest.mark.parametrize(
    ("latest_price", "expected"),
    [
        (900, "BUY (lowest recorded price)"),
        (950, "BUY (at or below the usual price)"),
        (1000, "BUY (at or below the usual price)"),
        (1050, "WAIT (above the usual price)"),
        (1100, "WAIT (above the usual price)"),
        (1101, "SKIP for now (well above the usual price)"),
    ],
)
def test_verdict_price_bands(latest_price, expected):
    # Synthetic price history with recorded low 900 and median 1000,
    # including the latest observation in the calculation.
    rows = [
        rec("Example part", price, f"2026-12-{day:02d}")
        for day, price in enumerate([900, 1000, 1000, 1200, latest_price], start=1)
    ]
    assert verdict(rows, "Example part") == (
        f"Example part: Rs {latest_price:,} at test on 2026-12-05\n"
        "  recorded low Rs 900, usual (median) Rs 1,000, 5 price(s)\n"
        f"  Verdict: {expected}"
    )


def test_verdict_uses_latest_matching_part_not_input_order():
    rows = [
        rec("EXAMPLE PART", 1100, "2026-12-05"),
        rec("Unrelated part", 1, "2026-12-06"),
        rec("Example part", 900, "2026-12-01"),
        rec("Example part", 1200, "2026-12-04"),
        rec("Example part", 1000, "2026-12-02"),
        rec("Example part", 1000, "2026-12-03"),
    ]
    assert verdict(rows, "example part") == (
        "EXAMPLE PART: Rs 1,100 at test on 2026-12-05\n"
        "  recorded low Rs 900, usual (median) Rs 1,000, 5 price(s)\n"
        "  Verdict: WAIT (above the usual price)"
    )
