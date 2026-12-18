import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from pc_price_tracker import Record, verdict

def rec(part, price, day):
    return Record(part, price, "test", day)

def test_no_data():
    assert "No prices recorded" in verdict([], "RTX 5060")

def test_single_price_waits():
    assert "WAIT" in verdict([rec("RTX 5060", 50999, "2026-12-13")], "RTX 5060")

def test_lowest_is_buy():
    rows = [rec("RAM", 26000, "2026-12-01"), rec("RAM", 25498, "2026-12-13")]
    assert "BUY (lowest" in verdict(rows, "RAM")

def test_spike_is_skip():
    rows = [rec("RAM", 11000, "2026-12-01"), rec("RAM", 11500, "2026-12-05"), rec("RAM", 16000, "2026-12-13")]
    assert "SKIP" in verdict(rows, "RAM")
