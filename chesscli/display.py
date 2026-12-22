from datetime import datetime, timezone

from chesscli.constants import LEADERBOARD_MODES, MODES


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

def display_leaderboard(data: dict, label: str, limit: int = 10) -> None:
    players = data.get(LEADERBOARD_MODES[label], [])

    print(f"{label}: Top {limit}\n")
    print(f"{'#':<4}{'Title':<6}{'Username':<22}{'Country':<9}{'Rating':>7}{'Win %':>8}")
    print("-" * 56)

    for player in players[:limit]:
        country = player.get("country", "")
        country = country.rsplit("/", 1)[-1] if country else "-"
        wins = player.get("win_count", 0)
        games = wins + player.get("loss_count", 0) + player.get("draw_count", 0)
        win_pct = wins / games * 100 if games else 0

        print(
            f"{player['rank']:<4}{player.get('title', '-'):<6}{player['username']:<22}"
            f"{country:<9}{player['score']:>7}{win_pct:>7.1f}%"
        )

def display_compare(name_1: str, stats_1: dict, name_2: str, stats_2: dict) -> None:
    width = max(len(name_1), len(name_2), 8) + 2

    print(f"{'Mode':<8}{name_1:>{width}}{name_2:>{width}}{'Diff':>8}")
    print("-" * (16 + width * 2))

    for label, key in MODES.items():
        rating_1 = summarize_mode(stats_1[key])["rating"] if key in stats_1 else None
        rating_2 = summarize_mode(stats_2[key])["rating"] if key in stats_2 else None

        if rating_1 is None and rating_2 is None:
            continue

        if isinstance(rating_1, int) and isinstance(rating_2, int):
            diff = f"{rating_1 - rating_2:+}"
        else:
            diff = "-"

        r1 = rating_1 if rating_1 is not None else "-"
        r2 = rating_2 if rating_2 is not None else "-"
        print(f"{label:<8}{r1:>{width}}{r2:>{width}}{diff:>8}")

def display_titled_players(data: dict, title: str, limit: int) -> None:
    usernames = data.get("players", [])
    shown = usernames[:limit]

    print(f"{len(usernames):,} {title} accounts on Chess.com")
    if limit > len(usernames):
        print(f"(only {len(usernames):,} available, showing all)")
    print()

    for name in shown:
        print(name)

def get_date(ts: int) -> str:
    formatted_date = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%b %d, %Y")
    return formatted_date

def display_puzzle(puzzle: dict, show_solution: bool = False) -> None:
    fields = puzzle.get("fen", "").split()
    if len(fields) < 2:
        print("Puzzle data is missing a valid position.")
        return

    board, side = fields[0], fields[1]
    turn = "White" if side == "w" else "Black"

    print(puzzle.get("title", "Daily Puzzle"))
    print(f"{get_date(puzzle['publish_time'])} · {turn} to move\n")

    for index, rank in enumerate(board.split("/")):
        squares = []
        for ch in rank:
            if ch.isdigit():
                squares.extend(["."] * int(ch))
            else:
                squares.append(ch)
        print(f"  {8 - index}  {' '.join(squares)}")
    print("     a b c d e f g h\n")

    print(f"Solve it: {puzzle.get('url', 'N/A')}")

    if show_solution:
        moves = puzzle.get("pgn", "").split("\n\n")[-1].strip()
        print(f"\nSolution: {moves}")
