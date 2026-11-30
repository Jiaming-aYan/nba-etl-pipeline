# NBA game summary ETL

This project turns NBA team-game records into a team summary. The included
sample is the 2015 Cavaliers–Warriors Finals: six games, with one source row
for each team in each game. It runs offline after the Docker image is built.

![NBA ETL architecture](assets/architecture.svg)

## Data and steps

The input is `data/nba_2015_finals.csv`, a fixed subset of FiveThirtyEight's
[Historical NBA Elo data](https://github.com/fivethirtyeight/data/blob/master/nba-elo/README.md).
See [data/README.md](data/README.md) for the selection rule and data credit.

1. **Extract:** `extract()` reads CSV rows and checks the required column names.
2. **Transform:** `transform()` keeps NBA rows, parses the season, date, and
   scores, rejects missing or inconsistent games, removes repeated team-game
   rows, and sums games, wins, and points by season and team. It calculates
   losses, point difference, and win percentage.
3. **Load:** `load()` writes `team_summary.csv`. A bind mount makes the file
   available in the host's `output/` folder after the container exits.

The sample contains no intentionally altered records. Tests create their own
small invalid and duplicate records to check those behaviors.

## Build, run, and test

Docker is the only host requirement. No accounts, API keys, environment
variables, or host Python packages are needed. Run these commands from the
repository folder.

**PowerShell (Windows):**

```powershell
docker build -t nba-etl:1.0 .
New-Item -ItemType Directory -Force output | Out-Null
docker run --rm --mount "type=bind,source=$((Get-Location).Path)\output,target=/app/output" nba-etl:1.0
docker run --rm nba-etl:1.0 python -m unittest discover -s tests -v
```

**Bash (macOS/Linux):**

```bash
docker build -t nba-etl:1.0 .
mkdir -p output
docker run --rm --mount "type=bind,source=$(pwd)/output,target=/app/output" nba-etl:1.0
docker run --rm nba-etl:1.0 python -m unittest discover -s tests -v
```

After the build and directory setup, the `docker run` line runs the entire
pipeline on the included sample. The separate test command runs seven tests
inside the image, reports pass/fail, and exits nonzero if a test fails.
The same image build, pipeline run, output comparison, and container tests also
run in GitHub Actions on each push.

## Expected result

The output remains at **`output/team_summary.csv` on the host**. It should
match [`expected/team_summary.csv`](expected/team_summary.csv):

```csv
season,team,games,wins,losses,points_for,points_against,point_diff,win_pct
2015,CLE,6,2,4,561,604,-43,0.333
2015,GSW,6,4,2,604,561,43,0.667
```

The run also prints records read, rejected, deduplicated, filtered, written,
elapsed time, and the output path. For the included sample, it reads 12 rows,
rejects 0, removes 0 duplicates, and writes 2 summary rows.

## Credits and license

Game records: FiveThirtyEight's [Historical NBA Elo dataset](https://github.com/fivethirtyeight/data/blob/master/nba-elo/README.md),
which credits Basketball-Reference for game information. FiveThirtyEight's
[repository README](https://github.com/fivethirtyeight/data/blob/master/README.md)
lists its data under CC BY 4.0. The pipeline code and documentation in this
repository are released under the [MIT License](LICENSE).
