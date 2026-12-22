# chesscli

Explore Chess.com players, leaderboards and puzzles from your terminal.

https://github.com/user-attachments/assets/1410c33d-f7eb-47ec-8ba6-0a996f08f5ba

## Features

- **profile**: a player's name, title, country, followers and status
- **stats**: ratings, best ratings, games and win % across bullet, blitz, rapid and daily
- **leaderboard**: the top players in any time control
- **compare**: two players' ratings side by side
- **titled**: every account with a given title (GM, IM, FM and so on)
- **puzzle**: the daily puzzle drawn as a board in your terminal

## Installation

Requires Python 3.10 or later.

```bash
git clone https://github.com/Gopal3746/chess-profile-cli.git
cd chess-profile-cli
pip install -e .
```

Chess.com asks API users to include contact details in their requests. Create a `.env` file in the project folder:

```
CHESS_CONTACT_EMAIL=you@example.com
```

## Usage

### Profile

```bash
chesscli profile hikaru
```

### Stats

```bash
chesscli stats hikaru
```

```
Mode      Rating    Best     Games   Win %
------------------------------------------
Bullet      3461    3570    21,380   82.2%
Blitz       3430    3515    46,595   78.5%
Rapid       2838    2927       495   41.6%
Daily       2239    2464        88   83.0%
```

Detailed view for one mode:

```bash
chesscli stats hikaru --mode blitz
```

```
Blitz
------------------------------------------
Rating:     3430
Best:       3515
Best game:  https://www.chess.com/game/live/184580310677
Record:     36,573W / 5,601L / 4,421D
Win rate:   78.5% of 46,595 games
```

### Leaderboard

```bash
chesscli leaderboard --mode blitz --top 3
```

```
Blitz: Top 3

#   Title Username              Country   Rating   Win %
--------------------------------------------------------
1   GM    Hikaru                US          3460   78.9%
2   GM    DenLaz                BY          3367   61.9%
3   GM    Firouzja2003          FR          3349   56.0%
```

### Compare

```bash
chesscli compare hikaru magnuscarlsen
```

### Titled players

```bash
chesscli titled GM --top 5
```

### Daily puzzle

```bash
chesscli puzzle
```

```
Smothered & Anastasia Mate in 7
Dec 20, 2026 · White to move

  8  . r . . . k . .
  7  p . . . . p p p
  6  b . . . . . . .
  5  Q p . . . N . .
  4  . . . p P . P .
  3  . P . . . . . .
  2  P . . r q P K .
  1  R . . . . . . R
     a b c d e f g h

Solve it: https://www.chess.com/daily/2026-12-20
```

Add `--solution` to show the answer.

## Options

| Command | Option | Description |
|---|---|---|
| `stats` | `--mode` | `bullet`, `blitz`, `rapid` or `daily` for a detailed view |
| `leaderboard` | `--mode` | Time control (default: `bullet`) |
| `leaderboard` | `-n`, `--top` | Number of players, 1 to 50 (default: 10) |
| `titled` | `-n`, `--top` | Number of usernames, in alphabetical order (default: 10) |
| `puzzle` | `--solution` | Show the puzzle's solution |
| all | `--version` | Show the version |
