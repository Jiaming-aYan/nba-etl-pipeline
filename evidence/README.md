# Cloud run evidence

I ran the published `1.0.1` image in GitHub Actions on November 30, 2026.
The [run page](https://github.com/Jiaming-aYan/nba-etl-pipeline/actions/runs/46531230257)
shows the image being pushed to GHCR, then pulled without signing in and run
on a second cloud runner. The job checked the output against
`expected/team_summary.csv` and uploaded it as the `nba-cloud-run-2` artifact.

The CSV and text file here are copies of the two files in that artifact.
