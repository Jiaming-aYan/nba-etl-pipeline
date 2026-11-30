# Cloud run evidence

I ran the published `1.0.0` image in GitHub Actions on November 30, 2026.
The [run page](https://github.com/Jiaming-aYan/nba-etl-pipeline/actions/runs/46528851282)
shows the image being pushed to GHCR, then pulled and run on a second cloud
runner. The job checked the output against `expected/team_summary.csv` and
uploaded the result as the `nba-cloud-run-1` artifact.

The CSV and text file here are copies of the two files in that artifact.
I also ran the public image
[without signing in to GHCR](https://github.com/Jiaming-aYan/nba-etl-pipeline/actions/runs/46529553480).
That run saved the `nba-public-image-5` artifact.
