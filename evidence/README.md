# Cloud run evidence

This folder has the saved results from the GitHub Actions run on November 30,
2026. A second cloud computer downloaded image version `1.0.1` from GHCR
without signing in, ran it, and checked the CSV against
`expected/team_summary.csv`. The steps are on the
[run page](https://github.com/Jiaming-aYan/nba-etl-pipeline/actions/runs/46531230257).

- `team_summary.csv` is the result from that run.
- `run_metrics.txt` shows the row counts and time taken.

These are copies of the files saved as `nba-cloud-run-2` on the run page.
