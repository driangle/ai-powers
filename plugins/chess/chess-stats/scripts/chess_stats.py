#!/usr/bin/env python3
"""Chess.com ratings, games and trends. Run with --help for the commands."""

import argparse
import re
from collections import Counter, defaultdict

import chesscom_api
import config
from games import local_time, parse_game

TIME_CLASSES = ["bullet", "blitz", "rapid", "daily"]


def day(timestamp):
    return f"{local_time(timestamp):%Y-%m-%d}"


def load_games(args):
    """Standard-chess games matching the filters, oldest first."""
    months = chesscom_api.months(args.user)
    if args.since:
        months = [m for m in months if m >= args.since]
    elif not args.all:
        months = months[-args.months:]
    games = [parse_game(raw, args.user) for m in months for raw in chesscom_api.month_games(args.user, m)]
    games = [
        g for g in games
        if g.rules == "chess"
        and (not args.time_class or g.time_class == args.time_class)
        and (not args.color or g.color == args.color)
        and (not args.outcome or g.outcome == args.outcome)
    ]
    if not games:
        raise SystemExit("No games match these filters.")
    print(f"{len(games)} games, {games[0].ended:%Y-%m-%d} to {games[-1].ended:%Y-%m-%d}\n")
    return games


def record(games):
    outcomes = Counter(g.outcome for g in games)
    score = (outcomes["win"] + outcomes["draw"] / 2) / len(games)
    return f"{len(games):5} games  {outcomes['win']}W {outcomes['loss']}L {outcomes['draw']}D  score {score:.0%}"


def print_groups(title, games, key, order=None):
    groups = defaultdict(list)
    for game in games:
        groups[key(game)].append(game)
    print(title)
    for name in order or sorted(groups):
        if name in groups:
            print(f"  {name:<22}{record(groups[name])}")
    print()


def show_overview(args):
    profile, stats = chesscom_api.profile(args.user), chesscom_api.stats(args.user)
    print(f"{profile['username']}: joined {day(profile['joined'])}, last online {day(profile['last_online'])}, "
          f"league {profile.get('league', 'none')}\n")
    for name in TIME_CLASSES:
        entry = stats.get(f"chess_{name}")
        if not entry:
            continue
        last, best, total = entry["last"], entry.get("best"), entry["record"]
        peak = f"peak {best['rating']} ({day(best['date'])})" if best else "no peak"
        print(f"{name:<7} {last['rating']} (last game {day(last['date'])})  {peak}  "
              f"{total['win']}W {total['loss']}L {total['draw']}D")
    tactics = stats.get("tactics", {})
    if tactics.get("highest"):
        print(f"puzzles peak {tactics['highest']['rating']} ({day(tactics['highest']['date'])})")
    rush = stats.get("puzzle_rush", {}).get("best")
    if rush:
        print(f"puzzle rush best {rush['score']}")


def show_games(args):
    for g in load_games(args)[-args.limit:][::-1]:
        accuracy = f"  accuracy {g.accuracy:.0f}" if g.accuracy is not None else ""
        print(f"{g.ended:%Y-%m-%d %H:%M}  {g.time_class:<6} {g.time_control:<8} {g.color:<5} {g.outcome:<4} "
              f"({g.ending})  {g.rating} vs {g.opponent} {g.opponent_rating}  {g.opening}{accuracy}\n    {g.url}")


def show_summary(args):
    games = load_games(args)
    print(f"Overall: {record(games)}\n")
    print_groups("By time class", games, lambda g: g.time_class, TIME_CLASSES)
    print_groups("By color", games, lambda g: g.color)
    print_groups("By time of day (local)", games, lambda g: f"{g.ended.hour // 4 * 4:02}-{g.ended.hour // 4 * 4 + 4:02}h")
    for outcome, title in (("win", "How wins ended"), ("loss", "How losses ended")):
        endings = Counter(g.ending for g in games if g.outcome == outcome)
        total = sum(endings.values())
        print(title + ": " + (", ".join(f"{name} {n} ({n / total:.0%})" for name, n in endings.most_common()) or "none"))
    reviewed = [g.accuracy for g in games if g.accuracy is not None]
    if reviewed:
        print(f"\nAverage accuracy: {sum(reviewed) / len(reviewed):.1f} ({len(reviewed)} of {len(games)} games have one)")


def show_openings(args):
    groups = defaultdict(list)
    for game in load_games(args):
        groups[(game.color, game.opening if args.variations else game.opening_family)].append(game)
    for color in ("white", "black"):
        rows = sorted(((name, gs) for (c, name), gs in groups.items() if c == color and len(gs) >= args.min_games),
                      key=lambda row: -len(row[1]))[:args.limit]
        if rows:
            print(f"As {color}")
            for name, group in rows:
                print(f"  {name[:48]:<50}{record(group)}")
            print()


def show_trend(args):
    by_month = defaultdict(list)
    for game in load_games(args):
        if game.rated:
            by_month[(game.time_class, f"{game.ended:%Y-%m}")].append(game)
    for time_class in TIME_CLASSES:
        rows = [(month, gs) for (c, month), gs in sorted(by_month.items()) if c == time_class]
        if rows:
            print(time_class)
            for month, group in rows:
                ratings = [g.rating for g in group]
                print(f"  {month}  end {ratings[-1]}  low {min(ratings)}  high {max(ratings)}  {record(group)}")
            print()


def show_pgn(args):
    for month in reversed(chesscom_api.months(args.user)):
        for raw in chesscom_api.month_games(args.user, month):
            if raw["url"].rsplit("/", 1)[-1] == args.game.rstrip("/").rsplit("/", 1)[-1]:
                print(raw["pgn"])
                return
    raise SystemExit("Game not found in this player's archives.")


def save_user(args):
    profile = chesscom_api.profile(args.username)
    config.save_username(profile["username"].lower())
    print(f"Saved {profile['username']} as the default player in {config.CONFIG_FILE}")


def username(value):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise argparse.ArgumentTypeError("not a Chess.com username")
    return value.lower()


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--user", type=username, help="player to look up (default: the saved one)")

    filters = argparse.ArgumentParser(add_help=False)
    period = filters.add_mutually_exclusive_group()
    period.add_argument("--months", type=int, default=3, help="last N months with games (default 3)")
    period.add_argument("--since", metavar="YYYY-MM")
    period.add_argument("--all", action="store_true", help="whole history")
    filters.add_argument("--time-class", choices=TIME_CLASSES)
    filters.add_argument("--color", choices=["white", "black"])
    filters.add_argument("--outcome", choices=["win", "loss", "draw"])

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)

    def add(name, handler, help_text, parents):
        command = commands.add_parser(name, help=help_text, parents=parents)
        command.set_defaults(handler=handler)
        return command

    add("set-user", save_user, "save the default player", []).add_argument("username", type=username)
    add("overview", show_overview, "current and peak ratings, lifetime records", [common])
    add("games", show_games, "newest games", [common, filters]).add_argument("--limit", type=int, default=10)
    add("summary", show_summary, "results by time class, color, hour and ending", [common, filters])
    openings = add("openings", show_openings, "results per opening", [common, filters])
    openings.add_argument("--limit", type=int, default=12)
    openings.add_argument("--min-games", type=int, default=5)
    openings.add_argument("--variations", action="store_true", help="split families into variations")
    add("trend", show_trend, "rating by month", [common, filters])
    add("pgn", show_pgn, "moves and clocks of one game", [common]).add_argument("game", help="game URL or ID")
    return parser


if __name__ == "__main__":
    arguments = build_parser().parse_args()
    if "user" in arguments and not arguments.user:
        arguments.user = config.saved_username()
        if not arguments.user:
            raise SystemExit("No Chess.com username saved. Run: chess_stats.py set-user <username>")
    arguments.handler(arguments)
