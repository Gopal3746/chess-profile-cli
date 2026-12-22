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
    get_puzzle,
    get_stats,
    get_titled_players,
)
from chesscli.display import (
    display_compare,
    display_leaderboard,
    display_profile,
    display_puzzle,
    display_stats,
    display_stats_mode,
    display_titled_players,
)


# ---------- helpers ----------
def less_than_50(value: str) -> int:
    try:
        ivalue = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid integer")

    if ivalue > 50:
        raise argparse.ArgumentTypeError(
            f"{ivalue} is invalid; value must be less than 50"
        )

    return ivalue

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
    display_leaderboard(leaderboard, args.mode.capitalize(), args.top)

def cmd_compare(args: argparse.Namespace) -> None:
    stats_1 = get_stats(args.username_1, args.email)
    stats_2 = get_stats(args.username_2, args.email)
    display_compare(args.username_1, stats_1, args.username_2, stats_2)

def cmd_titled(args: argparse.Namespace) -> None:
    titled_players = get_titled_players(args.title, args.email)
    display_titled_players(titled_players, args.title, args.top)

def cmd_puzzle(args: argparse.Namespace) -> None:
    puzzle = get_puzzle(args.email)
    display_puzzle(puzzle, args.solution)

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
            choices=["bullet", "blitz", "rapid", "daily"],
            default="bullet",
            help="Leaderboard category (default: bullet)",
    )
    p_leaderboard.add_argument(
        "--top", "-n",
        type = less_than_50,
        default=10,
        help="Number of players to show (default: 10, max: 50)",
    )
    p_leaderboard.set_defaults(func=cmd_leaderboard)

    p_compare = sub.add_parser("compare", help="compare stats of two players")
    p_compare.add_argument("username_1", help = "Username of the first player")
    p_compare.add_argument("username_2", help = "Username of the second player")
    p_compare.set_defaults(func=cmd_compare)

    p_titled = sub.add_parser("titled", help="List players with a given title")
    p_titled.add_argument(
        "title",
        type=str.upper,
        choices=["GM", "WGM", "IM", "WIM", "FM", "WFM", "NM", "WNM", "CM", "WCM"],
        help="Title abbreviation, e.g. GM",
    )
    p_titled.add_argument(
        "--top", "-n",
        type=int,
        default=10,
        help="Number of players to show (default: 10)",
    )
    p_titled.set_defaults(func=cmd_titled)

    p_puzzle = sub.add_parser("puzzle", help="get todays puzzle")
    p_puzzle.add_argument(
        "--solution",
        action="store_true"
    )
    p_puzzle.set_defaults(func=cmd_puzzle)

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
