import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from salmon.errors import InvalidMetadataError
from salmon.tagger import metadata_validator_base


def _metadata(track_artists):
    return {
        "artists": [("Candice Hoyes", "main"), ("Keyon Harrold", "guest")],
        "tracks": {"1": {"1": {"track#": "1", "artists": track_artists}}},
        "year": 2026,
        "rls_type": "Album",
        "genres": ["Jazz"],
        "source": "WEB",
        "label": "La Reserve Records",
        "catno": None,
        "upc": None,
    }


def _validate(md):
    try:
        metadata_validator_base(md)
    except InvalidMetadataError as e:
        if "main artist" in str(e):
            raise


def test_track_without_main_inherits_release_mains():
    md = _metadata([("Charles Stepney", "composer")])
    _validate(md)
    assert md["tracks"]["1"]["1"]["artists"] == [
        ("Candice Hoyes", "main"),
        ("Charles Stepney", "composer"),
    ]


def test_track_with_main_untouched():
    md = _metadata([("Candice Hoyes", "main"), ("Sean Jones", "guest")])
    _validate(md)
    assert md["tracks"]["1"]["1"]["artists"] == [
        ("Candice Hoyes", "main"),
        ("Sean Jones", "guest"),
    ]


def test_release_without_main_still_errors():
    md = _metadata([("Charles Stepney", "composer")])
    md["artists"] = [("Keyon Harrold", "guest")]
    with pytest.raises(InvalidMetadataError):
        metadata_validator_base(md)
