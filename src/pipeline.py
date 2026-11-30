"""Summarize NBA team-game records from a CSV file."""

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import perf_counter


INPUT_COLUMNS = (
    "game_id", "lg_id", "year_id", "date_game", "team_id",
    "opp_id", "pts", "opp_pts", "game_result",
)
OUTPUT_COLUMNS = (
    "season", "team", "games", "wins", "losses",
    "points_for", "points_against", "point_diff", "win_pct",
)


@dataclass
class TransformResult:
    rows: list[dict]
    rejected: int = 0
    duplicates: int = 0
    filtered_non_nba: int = 0


def extract(input_path: Path) -> list[dict[str, str]]:
    """Read team-game rows and check that the expected columns exist."""
    with input_path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = set(INPUT_COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Input is missing columns: {', '.join(sorted(missing))}")
        return list(reader)


def transform(raw_rows: list[dict[str, str]]) -> TransformResult:
    """Validate games, remove duplicate team-game rows, and summarize teams."""
    totals: dict[tuple[int, str], dict] = {}
    seen_games: set[tuple[str, str]] = set()
    result = TransformResult(rows=[])

    for row in raw_rows:
        if (row.get("lg_id") or "").strip() != "NBA":
            result.filtered_non_nba += 1
            continue

        try:
            game_id = row["game_id"].strip()
            team = row["team_id"].strip()
            opponent = row["opp_id"].strip()
            season = int(row["year_id"])
            datetime.strptime(row["date_game"], "%m/%d/%Y")
            points = int(row["pts"])
            opponent_points = int(row["opp_pts"])
            outcome = row["game_result"].strip()
            if (
                not game_id or not team or not opponent or team == opponent
                or season < 1946 or points < 0 or opponent_points < 0
                or points == opponent_points or outcome not in {"W", "L"}
                or (points > opponent_points) != (outcome == "W")
            ):
                raise ValueError("Invalid game record")
        except (KeyError, TypeError, ValueError):
            result.rejected += 1
            continue

        game_key = (game_id, team)
        if game_key in seen_games:
            result.duplicates += 1
            continue
        seen_games.add(game_key)

        key = (season, team)
        if key not in totals:
            totals[key] = {
                "season": season,
                "team": team,
                "games": 0,
                "wins": 0,
                "points_for": 0,
                "points_against": 0,
            }
        total = totals[key]
        total["games"] += 1
        total["wins"] += int(outcome == "W")
        total["points_for"] += points
        total["points_against"] += opponent_points

    for key in sorted(totals):
        total = totals[key]
        total["losses"] = total["games"] - total["wins"]
        total["point_diff"] = total["points_for"] - total["points_against"]
        total["win_pct"] = f"{total['wins'] / total['games']:.3f}"
        result.rows.append(total)
    return result


def load(rows: list[dict], output_path: Path) -> None:
    """Save the summary CSV to a host-mounted directory."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run_pipeline(input_path: Path, output_path: Path) -> dict:
    """Run all ETL stages and return useful run counts."""
    started = perf_counter()
    raw_rows = extract(input_path)
    transformed = transform(raw_rows)
    load(transformed.rows, output_path)
    return {
        "records_read": len(raw_rows),
        "records_rejected": transformed.rejected,
        "duplicates_removed": transformed.duplicates,
        "non_nba_filtered": transformed.filtered_non_nba,
        "records_written": len(transformed.rows),
        "elapsed_seconds": round(perf_counter() - started, 3),
        "output": str(output_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize NBA game records")
    parser.add_argument("--input", type=Path, default=Path("data/nba_2015_finals.csv"))
    parser.add_argument("--output", type=Path, default=Path("output/team_summary.csv"))
    args = parser.parse_args()
    metrics = run_pipeline(args.input, args.output)
    for key, value in metrics.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
