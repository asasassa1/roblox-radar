#!/usr/bin/env python3
"""Undervisited Radar: rank the Roblox games likeliest to break out.

Reads every ``*.in`` snapshot in the input directory and writes a matching
``*.out`` JSON file with up to ten eligible game ids, likeliest first.

Approach, tuned on the practice snapshots:
  * A game is eligible while its total visits are under 25,000.
  * The week's overall drift is estimated from established games
    (25,000+ visits): recent daily visits versus the first week.  In a
    falling week almost nothing breaks out, so the pick list shrinks --
    down to empty -- instead of guessing; in a rising week it grows.
  * Eligible games are ranked by recent level, sustained growth
    (Theil-Sen slope of log daily visits, which one-day spikes barely
    move), favorites share as a staying-power signal, and a mild
    penalty for games that have already been out a long time.

Standard library only, no network, fully deterministic.
"""

import json
import math
import os
from pathlib import Path
from statistics import median

ELIGIBLE_VISITS = 25_000
MAX_PICKS = 10


def number(value, default=0.0):
    """Best-effort float for a snapshot field; never raises."""
    try:
        result = float(value)
    except (TypeError, ValueError):
        return default
    return result if math.isfinite(result) else default


def daily_of(game):
    """Daily visit counts as floats, oldest first; [] when unusable."""
    raw = game.get("daily_visits") or []
    days = []
    for value in raw:
        try:
            days.append(float(value))
        except (TypeError, ValueError):
            days.append(0.0)
    return days


def theil_sen_slope(values):
    """Median pairwise slope; robust to a single spike day."""
    slopes = []
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            slopes.append((values[j] - values[i]) / (j - i))
    return median(slopes) if slopes else 0.0


def week_drift(games):
    """Median recent-vs-first-week ratio across established games."""
    ratios = []
    for game in games:
        if number(game.get("visits")) < ELIGIBLE_VISITS:
            continue
        days = daily_of(game)
        if len(days) < 4:
            continue
        recent = median(days[-3:])
        baseline = max(median(days[:7]), 1.0)
        ratios.append(recent / baseline)
    return median(ratios) if ratios else 1.0


def pick_count(drift, eligible_count):
    """How many picks this week's drift justifies."""
    if eligible_count <= 3:
        # Tiny snapshots (like the worked example) carry no reliable
        # drift signal; simply rank what is eligible.
        return min(eligible_count, MAX_PICKS)
    if drift < 0.86:
        return 0
    if drift < 0.99:
        return 4
    if drift < 1.12:
        return 6
    return MAX_PICKS


def game_score(game):
    """Breakout likelihood score; higher is likelier."""
    days = daily_of(game)
    last3 = median(days[-3:]) if days else 0.0
    growth = theil_sen_slope([math.log(day + 10.0) for day in days])
    visits = max(number(game.get("visits")), 1.0)
    favorites_share = number(game.get("favorites")) / visits
    age = number(game.get("days_since_release"), 1.0)
    age_penalty = 0.5 * max(0.0, math.log(age / 40.0)) if age > 0 else 0.0
    return (
        math.log(last3 + 10.0)
        + 14.0 * growth
        + 4.0 * favorites_share
        - age_penalty
    )


def rank_games(games):
    eligible = [
        game
        for game in games
        if isinstance(game, dict)
        and game.get("id")
        and number(game.get("visits")) < ELIGIBLE_VISITS
    ]
    count = pick_count(week_drift(games), len(eligible))
    if count == 0:
        return []
    ordered = sorted(eligible, key=lambda game: (-game_score(game), str(game["id"])))
    ranked = []
    for game in ordered:
        game_id = str(game["id"])
        if game_id not in ranked:
            ranked.append(game_id)
        if len(ranked) >= count:
            break
    return ranked


def solve_file(input_path, output_path):
    try:
        snapshot = json.loads(input_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        snapshot = {}
    games = snapshot.get("games") if isinstance(snapshot, dict) else []
    if not isinstance(games, list):
        games = []
    payload = json.dumps({"ranked": rank_games(games)}, separators=(",", ":"))
    output_path.write_text(payload + "\n", encoding="utf-8")


def main():
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    if not input_dir.is_dir():
        return
    for input_path in sorted(input_dir.glob("*.in")):
        solve_file(input_path, output_dir / (input_path.stem + ".out"))


if __name__ == "__main__":
    main()
