---
name: chess-stats
description: Look up the user's chess on Chess.com through the public API, with no sign-in. Covers current and peak ratings, win/loss records, recent games, rating trends, results by opening, color and time of day, how games are lost, and the moves of any game. Use whenever the user asks about their chess, e.g. "what's my blitz rating", "how is my chess going", "show my last games", "which openings do I lose with", "am I improving", "go over my last game", or invokes /chess-stats. Also looks up any other Chess.com player by username.
argument-hint: "[question about your chess]"
---

# Chess Stats

The user asked: $ARGUMENTS

The script is plain Python 3 with no packages to install.

```bash
CHESS="${CLAUDE_SKILL_DIR}/scripts/chess_stats.py"
python3 "$CHESS" overview
```

## Whose account

The default player is saved in `~/.config/chess-stats/config.json`. If a command says that no username is saved, ask the user for their Chess.com username (don't guess it from their name, email or other accounts), then save it:

```bash
python3 "$CHESS" set-user <username>
```

To look up someone else, pass `--user <name>` to any command below. That doesn't change the saved player.

## Commands

| Command | Answers |
|---|---|
| `overview` | Current and peak ratings, lifetime records, puzzle peak |
| `games --limit 10` | The newest games, with links |
| `summary` | Results by time class, color and time of day, how games ended, average accuracy |
| `openings` | Results per opening family and color (`--variations` for detail, `--min-games N`) |
| `trend` | Rating by month: end, low, high |
| `pgn <game URL or ID>` | Moves and clock times of one game |

`games`, `summary`, `openings` and `trend` share these filters:

- Period: `--months N` (default 3, counting only months with games), `--since YYYY-MM` or `--all`
- `--time-class bullet|blitz|rapid|daily`, `--color white|black`, `--outcome win|loss|draw`

## Reading the results

- **Keep time classes apart.** Each has its own rating, and most games are bullet and blitz. Pass `--time-class` for questions about openings or improvement.
- **Score** is wins plus half of draws. Matchmaking pulls it toward 50%, so use `trend`, not score, to judge improvement.
- **Small samples mislead.** Don't call an opening good or bad on fewer than about 30 games; say how many there were.
- **Accuracy** exists only for some games, so it isn't a fair average of all play.
- **Endings** are the loser's result code: `timeout` under losses means the user ran out of time.
- Times are in this computer's timezone. Variants such as Chess960 are left out.

## What the API doesn't give

- Blunders, mistakes and engine evaluations. For a game review, read the `pgn` output and say that your comments are not engine-checked, or link the game so the user can open Chess.com's own review.
- The current puzzle rating (only the highest and lowest) and lesson progress.

## API details

For questions the script doesn't cover, extend it, or call the API directly:

- `https://api.chess.com/pub/player/{username}`: profile
- `.../stats`: ratings and records
- `.../games/archives`: list of months with games
- `.../games/{YYYY}/{MM}`: all games of a month as JSON (add `/pgn` for one PGN file)

It is read-only and public. Use lowercase usernames, send requests one at a time (parallel ones can get a 429), and set a generic User-Agent with no personal details. Docs: https://www.chess.com/news/view/published-data-api

Finished months are cached in `~/.cache/chess-stats/`; it is safe to delete. The current month is always fetched again. The first `--all` run downloads every month, so it is slower.
