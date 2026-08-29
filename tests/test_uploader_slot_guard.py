import sys
from pathlib import Path

import anyio

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from salmon.uploader import dupe_checker

RSET = {
    "groupId": 1626816,
    "artist": "Chancha Via Circuito ",
    "groupName": "Oro en Tí",
    "groupYear": 2026,
    "group": {"recordLabel": "Wonderwheel", "catalogueNumber": "WONDER301"},
    "torrents": [
        {
            "id": 3693618,
            "media": "WEB",
            "format": "FLAC",
            "encoding": "Lossless",
            "remastered": True,
            "remasterYear": 2026,
            "remasterTitle": "",
            "remasterRecordLabel": "Wonderwheel",
            "remasterCatalogueNumber": "674276781187",
        },
        {
            "id": 111,
            "media": "WEB",
            "format": "MP3",
            "encoding": "320",
            "remastered": True,
            "remasterYear": 2026,
            "remasterTitle": "",
            "remasterRecordLabel": "Wonderwheel",
            "remasterCatalogueNumber": "674276781187",
        },
    ],
}


def test_print_torrents_flags_occupied_slot():
    colliding = anyio.run(dupe_checker.print_torrents, None, 1626816, RSET, None, ("WEB", "FLAC", "Lossless"))
    assert colliding == [3693618]


def test_print_torrents_open_slot_returns_nothing():
    colliding = anyio.run(dupe_checker.print_torrents, None, 1626816, RSET, None, ("WEB", "FLAC", "24bit Lossless"))
    assert colliding == []


def test_print_torrents_without_pending_unchanged():
    colliding = anyio.run(dupe_checker.print_torrents, None, 1626816, RSET)
    assert colliding == []


def test_confirm_defaults_to_abort_on_collision(monkeypatch):
    seen_defaults = []

    async def fake_prompt(*_args, **kwargs):
        seen_defaults.append(kwargs.get("default"))
        return "n"

    monkeypatch.setattr(dupe_checker.click, "prompt", fake_prompt)
    result = anyio.run(dupe_checker._confirm_group_id, None, 1626816, [RSET], ("WEB", "FLAC", "Lossless"))
    assert result is False
    assert seen_defaults == ["a"]


def test_confirm_defaults_to_yes_without_collision(monkeypatch):
    seen_defaults = []

    async def fake_prompt(*_args, **kwargs):
        seen_defaults.append(kwargs.get("default"))
        return "y"

    monkeypatch.setattr(dupe_checker.click, "prompt", fake_prompt)
    result = anyio.run(dupe_checker._confirm_group_id, None, 1626816, [RSET], ("WEB", "FLAC", "24bit Lossless"))
    assert result is True
    assert seen_defaults == ["Y"]
