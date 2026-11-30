"""Make team summaries from NBA game rows."""

import csv
from pathlib import Path
from time import perf_counter


INPUT_COLUMNS = (
    "game_id", "lg_id", "year_id", "team_id", "pts", "opp_pts", "game_result"
)
OUTPUT_COLUMNS = (
    "season", "team", "games", "wins", "losses",
    "points_for", "points_against", "point_diff", "win_pct"
)


def extract(input_path):
    """Read the CSV and check its columns."""
    with input_path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = [name for name in INPUT_COLUMNS if name not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("Missing columns: " + ", ".join(missing))
        return list(reader)


def transform(rows):
    """Check rows and add up each team's results."""
    totals = {}
    seen = set()
    rejected = 0
    duplicates = 0
    filtered = 0

    for row in rows:
        if row.get("lg_id") != "NBA":
            filtered += 1
            continue

        try:
            game_id = row["game_id"].strip()
            team = row["team_id"].strip()
            season = int(row["year_id"])
            points = int(row["pts"])
            against = int(row["opp_pts"])
            result = row["game_result"].strip()
            if (not game_id or not team or points < 0 or against < 0
                    or points == against or result not in ("W", "L")
                    or (points > against) != (result == "W")):
                raise ValueError("Bad game row")
        except (KeyError, AttributeError, TypeError, ValueError):
            rejected += 1
            continue

        game_key = (game_id, team)
        if game_key in seen:
            duplicates += 1
            continue
        seen.add(game_key)

        key = (season, team)
        if key not in totals:
            totals[key] = {
                "season": season, "team": team, "games": 0, "wins": 0,
                "points_for": 0, "points_against": 0
            }
        total = totals[key]
        total["games"] += 1
        total["wins"] += int(result == "W")
        total["points_for"] += points
        total["points_against"] += against

    summary = []
    for key in sorted(totals):
        total = totals[key]
        total["losses"] = total["games"] - total["wins"]
        total["point_diff"] = total["points_for"] - total["points_against"]
        total["win_pct"] = f"{total['wins'] / total['games']:.3f}"
        summary.append(total)

    return {
        "rows": summary,
        "rejected": rejected,
        "duplicates": duplicates,
        "filtered_non_nba": filtered
    }


def load(rows, output_path):
    """Save the team summaries as a CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run_pipeline(input_path, output_path):
    """Run all three steps and count what happened."""
    start = perf_counter()
    rows = extract(input_path)
    result = transform(rows)
    load(result["rows"], output_path)
    return {
        "records_read": len(rows),
        "records_rejected": result["rejected"],
        "duplicates_removed": result["duplicates"],
        "non_nba_filtered": result["filtered_non_nba"],
        "records_written": len(result["rows"]),
        "elapsed_seconds": round(perf_counter() - start, 3),
        "output": str(output_path)
    }


def main():
    metrics = run_pipeline(
        Path("data/nba_2015_finals.csv"), Path("output/team_summary.csv")
    )
    for name, value in metrics.items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
