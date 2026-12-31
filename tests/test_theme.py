"""Keep the head's early theme choice and the rendered page in sync."""
from pathlib import Path

INDEX = (Path(__file__).parent.parent / "index.html").read_text()


def test_theme_bootstrap_uses_system_only_without_saved_choice():
    # The early script must choose dark before CSS and body paint, and an
    # explicitly saved light choice must prevent system-dark initialization.
    head = INDEX.split("<style>", 1)[0]
    assert 'localStorage.getItem("tvi-dark")' in head
    assert 'd==="1"||(d!=="0"' in head
    assert 'matchMedia("(prefers-color-scheme: dark)").matches' in head
    assert 'classList.add("darkpre")' in head
    assert "setAttribute('content','#161310')" in head
    assert "localStorage.setItem" not in head


def test_body_theme_uses_early_choice_and_only_manual_toggle_persists():
    assert "classList.toggle('dark',document.documentElement.classList.contains('darkpre'));syncDarkBtn();" in INDEX
    assert INDEX.count("localStorage.setItem('tvi-dark'") == 1
    assert "localStorage.setItem('tvi-dark',d?'1':'0')" in INDEX
