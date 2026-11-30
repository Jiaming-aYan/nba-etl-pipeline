import csv
import tempfile
import unittest
from pathlib import Path

from src.pipeline import OUTPUT_COLUMNS, extract, load, run_pipeline, transform


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "nba_2015_finals.csv"
EXPECTED = ROOT / "expected" / "team_summary.csv"


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def game(team="GSW", points="108", opponent_points="100", result="W"):
    return {
        "game_id": "201506040GSW",
        "lg_id": "NBA",
        "year_id": "2015",
        "date_game": "6/4/2015",
        "team_id": team,
        "opp_id": "CLE" if team == "GSW" else "GSW",
        "pts": points,
        "opp_pts": opponent_points,
        "game_result": result,
    }


class PipelineTests(unittest.TestCase):
    def test_extract_reads_known_sample_and_fields(self):
        rows = extract(SAMPLE)
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0]["game_id"], "201506040GSW")
        self.assertEqual(rows[0]["team_id"], "CLE")
        self.assertIn("opp_pts", rows[0])

    def test_transform_calculates_wins_and_point_difference(self):
        result = transform([game()])
        self.assertEqual(result["rows"][0]["team"], "GSW")
        self.assertEqual(result["rows"][0]["wins"], 1)
        self.assertEqual(result["rows"][0]["point_diff"], 8)
        self.assertEqual(result["rows"][0]["win_pct"], "1.000")

    def test_missing_score_is_rejected(self):
        bad = game(points="")
        bad["game_id"] = "missing-score"
        result = transform([game(), bad])
        self.assertEqual(result["rejected"], 1)
        self.assertEqual(result["rows"][0]["games"], 1)

    def test_duplicate_team_game_is_counted_once(self):
        result = transform([game(), game()])
        self.assertEqual(result["duplicates"], 1)
        self.assertEqual(result["rows"][0]["games"], 1)

    def test_load_saves_expected_fields_and_values(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "summary.csv"
            load(transform([game()])["rows"], output)
            saved = read_csv(output)
            self.assertEqual(list(saved[0]), list(OUTPUT_COLUMNS))
            self.assertEqual(saved[0]["points_for"], "108")
            self.assertEqual(saved[0]["point_diff"], "8")

    def test_complete_pipeline_matches_expected_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "team_summary.csv"
            metrics = run_pipeline(SAMPLE, output)
            self.assertEqual(metrics["records_read"], 12)
            self.assertEqual(metrics["records_written"], 2)
            self.assertEqual(read_csv(output), read_csv(EXPECTED))

    def test_non_nba_record_is_filtered(self):
        other_league = game()
        other_league["lg_id"] = "ABA"
        result = transform([other_league])
        self.assertEqual(result["filtered_non_nba"], 1)
        self.assertEqual(result["rows"], [])


if __name__ == "__main__":
    unittest.main()
