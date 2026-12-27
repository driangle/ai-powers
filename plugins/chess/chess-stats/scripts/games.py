"""Turn raw Chess.com games into simple records seen from one player's side."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime

DRAW_CODES = {"agreed", "repetition", "stalemate", "insufficient", "50move", "timevsinsufficient"}
OPENING_FAMILY = re.compile(
    r"^(.*?\b(?:Defense|Game|Opening|Attack|Gambit|System|Lopez)(?: (?:Declined|Accepted))?)\b"
)


def local_time(timestamp):
    """The moment in this computer's timezone."""
    return datetime.fromtimestamp(timestamp).astimezone()


@dataclass
class Game:
    url: str
    ended: datetime
    time_class: str
    time_control: str
    rules: str
    rated: bool
    color: str
    outcome: str  # win, loss or draw
    ending: str  # how it ended: checkmated, resigned, timeout, abandoned, repetition...
    rating: int  # after the game
    opponent: str
    opponent_rating: int
    accuracy: float | None  # only present for games that were reviewed on Chess.com
    opening: str
    pgn: str

    @property
    def opening_family(self):
        match = OPENING_FAMILY.match(self.opening)
        return match.group(1) if match else self.opening


def parse_game(raw, username):
    color = "white" if raw["white"]["username"].lower() == username.lower() else "black"
    me, opponent = raw[color], raw["black" if color == "white" else "white"]
    outcome = "win" if me["result"] == "win" else "draw" if me["result"] in DRAW_CODES else "loss"
    return Game(
        url=raw["url"],
        ended=local_time(raw["end_time"]),
        time_class=raw["time_class"],
        time_control=raw["time_control"],
        rules=raw["rules"],
        rated=raw["rated"],
        color=color,
        outcome=outcome,
        ending=opponent["result"] if outcome == "win" else me["result"],
        rating=me["rating"],
        opponent=opponent["username"],
        opponent_rating=opponent["rating"],
        accuracy=raw.get("accuracies", {}).get(color),
        opening=opening_name(raw.get("eco", "")),
        pgn=raw.get("pgn", ""),
    )


def opening_name(eco_url):
    """'.../openings/Sicilian-Defense-Open-2...Nc6-3.d4' -> 'Sicilian Defense Open'"""
    slug = eco_url.rsplit("/", 1)[-1]
    return re.split(r"-?\d+\.", slug)[0].replace("-", " ").strip() or "Unknown"
