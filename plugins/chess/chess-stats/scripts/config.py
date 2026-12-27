"""Remember whose Chess.com account to look up, in a file outside the plugin."""

import json
from pathlib import Path

CONFIG_FILE = Path.home() / ".config" / "chess-stats" / "config.json"


def saved_username():
    if not CONFIG_FILE.exists():
        return None
    return json.loads(CONFIG_FILE.read_text()).get("username")


def save_username(username):
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps({"username": username}, indent=2) + "\n")
