"""Fetch public Chess.com data. Finished months are cached on disk, since they no longer change."""

import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://api.chess.com/pub/player"
CACHE_DIR = Path.home() / ".cache" / "chess-stats"
# Chess.com refuses the default Python user agent. Keep this generic: no name or email.
HEADERS = {"User-Agent": "chess-stats-script"}


def fetch(url):
    request = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        hints = {404: "no such player or month", 429: "rate limited, wait a minute and retry"}
        raise SystemExit(f"Chess.com answered {error.code} for {url} ({hints.get(error.code, error.reason)})")
    except urllib.error.URLError as error:
        raise SystemExit(f"Could not reach Chess.com: {error.reason}")


def profile(username):
    return fetch(f"{BASE_URL}/{username}")


def stats(username):
    return fetch(f"{BASE_URL}/{username}/stats")


def months(username):
    """Months with games, oldest first, as 'YYYY-MM'."""
    archives = fetch(f"{BASE_URL}/{username}/games/archives")["archives"]
    return ["-".join(url.split("/")[-2:]) for url in archives]


def month_games(username, month):
    """Raw games of one 'YYYY-MM' month, oldest first."""
    cache_file = CACHE_DIR / username / f"{month}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    games = fetch(f"{BASE_URL}/{username}/games/{month.replace('-', '/')}")["games"]
    if month < datetime.now(timezone.utc).strftime("%Y-%m"):
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(games))
    return games
