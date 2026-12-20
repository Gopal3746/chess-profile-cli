import argparse
import os
import sys

from dotenv import load_dotenv

from chesscli.api import ChessAPIError, NotFoundError, get_profile, get_stats
from chesscli.constants import MODES
from chesscli import __version__


# ---------- display ----------

def display_profile(profile: dict) -> None:
    country = profile.get("country", "")
    print(f"Username: {profile.get('username', 'N/A')}")
    print(f"Name: {profile.get('name', 'N/A')}")
    print(f"Title: {profile.get('title', 'None')}")
    print(f"Followers: {profile.get('followers', 0)}")
    print(f"Country: {country.rsplit('/', 1)[-1] if country else 'N/A'}")
    print(f"Status: {profile.get('status', 'N/A')}")

def summarize_mode(mode: dict) -> dict:
    record = mode.get("record", {})
    wins = record.get("win", 0)
    losses = record.get("loss", 0)
    draws = record.get("draw", 0)
    games = wins + losses + draws

    return {
        "rating": mode.get("last", {}).get("rating", "N/A"),
        "best": mode.get("best", {}).get("rating", "N/A"),
        "best_game": mode.get("best", {}).get("game", "N/A"),
        "wins": wins,
        "losses": losses,
        "draws": draws,
        "games": games,
        "win_pct": wins / games * 100 if games else 0,
    }

def display_stats(stats: dict) -> None:
    print(f"{'Mode':<8}{'Rating':>8}{'Best':>8}{'Games':>10}{'Win %':>8}")
    print("-" * 42)

    for label, key in MODES.items():
        mode = stats.get(key)
        if not mode:
            continue
        s = summarize_mode(stats[key])
        print(f"{label:<8}{s['rating']:>8}{s['best']:>8}{s['games']:>10,}{s['win_pct']:>7.1f}%")


def display_stats_mode(stats: dict, label: str) -> None:
    print(f"{'Mode':<8}{'Rating':>8}{'Best':>8}{'Games':>10}{'Win %':>8}")
    print("-" * 42)
    key = MODES[label]
    if key not in stats:
        print(f"No {label.lower()} games found.")
        return

    s = summarize_mode(stats[key])
    print(f"{label}\n{'-' * 42}")
    print(f"{'Rating:':<12}{s['rating']}")
    print(f"{'Best:':<12}{s['best']}")
    print(f"{'Best game:':<12}{s['best_game']}")
    print(f"{'Record:':<12}{s['wins']:,}W / {s['losses']:,}L / {s['draws']:,}D")
    print(f"{'Win rate:':<12}{s['win_pct']:.1f}% of {s['games']:,} games")

# ---------- command handlers ----------

def cmd_profile(args: argparse.Namespace) -> None:
    profile = get_profile(args.username, args.email)
    display_profile(profile)

def cmd_stats(args: argparse.Namespace) -> None:
    stats = get_stats(args.username, args.email)
    if args.mode:
        display_stats_mode(stats, args.mode.capitalize())
        return
    display_stats(stats)

# ---------- parser ----------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chesscli",
        description="Explore Chess.com players from your terminal.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_profile = sub.add_parser("profile", help="Show a player's profile")
    p_profile.add_argument("username", help="Chess.com username")
    p_profile.set_defaults(func=cmd_profile)

    p_stats = sub.add_parser("stats", help="Show a player's stats")
    p_stats.add_argument("username", help="Chess.com username")
    p_stats.add_argument(
        "--mode",
        choices = ["bullet", "blitz", "rapid", "daily"],
    )
    p_stats.set_defaults(func=cmd_stats)

    return parser


# ---------- entry point ----------

def main() -> None:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args()

    args.email = os.getenv("CHESS_CONTACT_EMAIL", "")
    if not args.email:
        print("Warning: set CHESS_CONTACT_EMAIL in .env", file=sys.stderr)

    try:
        args.func(args)
    except NotFoundError:
        print(f"Not found: {getattr(args, 'username', '')}", file=sys.stderr)
        sys.exit(1)
    except ChessAPIError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
