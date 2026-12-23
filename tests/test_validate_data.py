"""End-to-end checks for the read-only price history audit."""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "validate_data.py"
TODAY = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


def row(**changes):
    # Synthetic records, not store quotes.
    return {"part": "Test part", "source": "Test store", "day": "2020-01-01",
            "category": "CPU", "price_inr": 1, "url": "https://example.test/item",
            **changes}


def audit(path, content):
    path.write_text(content, encoding="utf-8")
    before = path.read_bytes()
    proc = subprocess.run([sys.executable, str(SCRIPT), str(path)], cwd=path.parent,
                          capture_output=True, text=True)
    assert path.read_bytes() == before
    return proc


def test_valid_history_keeps_stores_and_days_distinct(tmp_path):
    rows = [row(), row(source="Second store"), row(day=TODAY.isoformat())]
    result = audit(tmp_path / "prices.json", json.dumps(rows))
    assert result.returncode == 0
    assert "3 records, 0 problems" in result.stdout


def test_reports_all_requested_problems_with_row_numbers(tmp_path):
    # Two distinct observations, even though their prices match, start a valid history.
    rows = [row(), row(source="Second store"), row(source=" Test STORE ", price_inr=0,
            category="Unlisted", url=" "), row(day=(TODAY + timedelta(days=1)).isoformat())]
    result = audit(tmp_path / "prices.json", json.dumps(rows))
    assert result.returncode == 1
    for label in ("duplicate of row 1", "missing URL", "unknown category", "positive"):
        assert any("row 3:" in line and label in line for line in result.stdout.splitlines())
    assert any("row 4:" in line and "future date" in line for line in result.stdout.splitlines())
    assert "4 records, 5 problems" in result.stdout


def test_malformed_rows_do_not_hide_later_errors(tmp_path):
    rows = [None, row(day="2020-02-30", price_inr=True), row(url=None)]
    result = audit(tmp_path / "prices.json", json.dumps(rows))
    assert result.returncode == 1
    assert "row 1:" in result.stdout and "row 2:" in result.stdout
    assert "row 3: missing URL" in result.stdout
    assert "3 records, 4 problems" in result.stdout


@pytest.mark.parametrize("content", ["{", '{"not": "a list"}'])
def test_rejects_unreadable_dataset_without_traceback(tmp_path, content):
    result = audit(tmp_path / "prices.json", content)
    assert result.returncode != 0
    assert result.stderr and "Traceback" not in result.stderr
    assert "prices.json" in result.stderr
