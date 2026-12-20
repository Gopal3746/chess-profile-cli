import argparse
import os
import sys

from dotenv import load_dotenv

from chesscli import __version__
from chesscli.api import (
    ChessAPIError,
    NotFoundError,
    get_leaderboard,
    get_profile,
    get_stats,
)
from chesscli.display import (
    display_leaderboard,
    display_profile,
    display_stats,
    display_stats_mode,
)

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

def cmd_leaderboard(args: argparse.Namespace) -> None:
    leaderboard = get_leaderboard(args.email)
    display_leaderboard(leaderboard)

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

    p_leaderboard = sub.add_parser("leaderboard", help="Show the leaderboard")
    p_leaderboard.add_argument(
        "--mode",
        choices = ["bullet", "blitz", "rapid", "daily"],
    )
    p_leaderboard.set_defaults(func=cmd_leaderboard)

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
