import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from salmon.common.strings import make_searchstrs


def test_normalize_keeps_accented_original_alongside_folded():
    out = make_searchstrs([("Chancha Vía Circuito", "main")], "Oro en Tí", normalize=True)
    assert out == ["chancha via circuito oro en ti", "chancha vía circuito oro en tí"]


def test_normalize_ascii_input_stays_single():
    out = make_searchstrs([("Daxten", "main")], "Flawless", normalize=True)
    assert out == ["daxten flawless"]


def test_normalize_multiple_main_artists_keeps_all_variants():
    out = make_searchstrs(
        [("Chancha Vía Circuito", "main"), ("Sofía Viola", "main")],
        "Oro en Tí",
        normalize=True,
    )
    assert "chancha via circuito oro en ti" in out
    assert "chancha vía circuito oro en tí" in out
    assert "sofia viola oro en ti" in out
    assert "sofía viola oro en tí" in out


def test_no_normalize_unchanged():
    out = make_searchstrs([("Chancha Vía Circuito", "main")], "Oro en Tí")
    assert out == ["chancha vía circuito oro en tí"]
