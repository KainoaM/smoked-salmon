import sys
from pathlib import Path

import anyio

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from salmon.tagger.sources.qobuz import Scraper

SOUP = {
    "artist": {"name": "Chancha Vía Circuito"},
    "artists": [
        {"name": "Chancha Vía Circuito", "roles": ["main-artist"]},
        {"name": "Sofía Viola", "roles": ["main-artist"]},
    ],
    "tracks": {
        "items": [
            {
                "media_number": 1,
                "track_number": 1,
                "title": "Renacimiento",
                "performer": {"name": "Chancha Vía Circuito"},
            }
        ]
    },
}


def _scraper() -> Scraper:
    return object.__new__(Scraper)


def test_release_level_co_main_is_main_not_guest():
    tracks = anyio.run(_scraper().parse_tracks, SOUP)
    artists = tracks["1"]["1"]["artists"]
    assert ("Chancha Vía Circuito", "main") in artists
    assert ("Sofía Viola", "main") in artists
    assert ("Sofía Viola", "guest") not in artists


def test_featured_release_artist_stays_guest():
    soup = dict(SOUP)
    soup["artists"] = [
        {"name": "Chancha Vía Circuito", "roles": ["main-artist"]},
        {"name": "Someone Else", "roles": ["featured-artist"]},
    ]
    tracks = anyio.run(_scraper().parse_tracks, soup)
    artists = tracks["1"]["1"]["artists"]
    assert ("Chancha Vía Circuito", "main") in artists
    assert ("Someone Else", "guest") in artists


def test_track_performer_not_in_release_artists_is_guest():
    soup = dict(SOUP)
    soup["artists"] = [{"name": "Chancha Vía Circuito", "roles": ["main-artist"]}]
    soup["tracks"] = {
        "items": [
            {
                "media_number": 1,
                "track_number": 1,
                "title": "Renacimiento",
                "performer": {"name": "Sofía Viola"},
            }
        ]
    }
    tracks = anyio.run(_scraper().parse_tracks, soup)
    artists = tracks["1"]["1"]["artists"]
    assert ("Chancha Vía Circuito", "main") in artists
    assert ("Sofía Viola", "guest") in artists
