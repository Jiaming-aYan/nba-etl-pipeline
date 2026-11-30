# NBA Finals ETL

I used game data from the 2015 NBA Finals to make a short team summary. The
sample has 12 rows: six games, with one row for each team in each game. You can
run the project with the sample already in this repo.

![How the pipeline works](assets/architecture.svg)

## The data

The sample is in `data/nba_2015_finals.csv`. I took it from FiveThirtyEight's
[Historical NBA Elo data](https://github.com/fivethirtyeight/data/blob/master/nba-elo/README.md).
I kept the rows whose `game_id` starts with `201506` and whose teams are `CLE`
and `GSW`. I kept the original values. No account, API key, or live download
is needed to run it.

## What the code does

1. `extract()` reads the CSV and checks that the needed columns are there.
2. `transform()` keeps NBA rows, checks the scores and W/L results,
   skips bad rows, and removes repeated team-game rows. It then adds up each
   team's games, wins, and points, and works out losses, point difference, and
   win percentage.
3. `load()` saves the two team summaries to `output/team_summary.csv`. The
   `output` folder is mounted from your computer, so the file is still there
   after Docker stops.

The sample itself has no made-up bad rows. The tests make a few small bad and
duplicate rows to check that the code handles them.

## Run it

You only need Docker on your computer. There are no other packages or settings
to add. Run these commands from the repo folder.

**Windows PowerShell:**

```powershell
docker build -t nba-etl:1.0 .
New-Item -ItemType Directory -Force output | Out-Null
docker run --rm --mount "type=bind,source=$((Get-Location).Path)\output,target=/app/output" nba-etl:1.0
docker run --rm nba-etl:1.0 python -m unittest discover -s tests -v
```

**macOS/Linux:**

```bash
docker build -t nba-etl:1.0 .
mkdir -p output
docker run --rm --mount "type=bind,source=$(pwd)/output,target=/app/output" nba-etl:1.0
docker run --rm nba-etl:1.0 python -m unittest discover -s tests -v
```

After the build and folder setup, the first `docker run` command runs the
whole pipeline. The second one runs all seven tests inside Docker. It shows
which tests pass or fail and returns an error if a test fails. GitHub Actions
runs the same build, pipeline, output check, and tests after each push.

## Output

The saved file is **`output/team_summary.csv` on your computer**. It should
have the same values as [`expected/team_summary.csv`](expected/team_summary.csv):

```csv
season,team,games,wins,losses,points_for,points_against,point_diff,win_pct
2015,CLE,6,2,4,561,604,-43,0.333
2015,GSW,6,4,2,604,561,43,0.667
```

The script also prints how many rows it read, skipped, and wrote, plus how
long it took. With this sample, it reads 12 rows, skips none, and writes two
summary rows.

## Extra credit runs

The run counts and elapsed time are printed each time the script runs. I also
published version `1.0.0` of the image to GitHub Container Registry. You can
run that [public image](https://github.com/Jiaming-aYan/nba-etl-pipeline/pkgs/container/nba-etl-pipeline)
without building it yourself or signing in to GHCR. From the repo folder, use:

**Windows PowerShell:**

```powershell
New-Item -ItemType Directory -Force output | Out-Null
docker run --rm --mount "type=bind,source=$((Get-Location).Path)\output,target=/app/output" ghcr.io/jiaming-ayan/nba-etl-pipeline:1.0.0
```

**macOS/Linux:**

```bash
mkdir -p output
docker run --rm --mount "type=bind,source=$(pwd)/output,target=/app/output" ghcr.io/jiaming-ayan/nba-etl-pipeline:1.0.0
```

A GitHub Actions runner also pulls the published image, runs it in the cloud,
checks the CSV, and saves the output and run counts as a downloadable artifact.
The [release run](https://github.com/Jiaming-aYan/nba-etl-pipeline/actions/runs/46528851282)
shows the image being published and run. I also kept a copy of that run's files
in [`evidence/`](evidence/). I also checked that the public image runs
without signing in to GHCR in this
[public-image check](https://github.com/Jiaming-aYan/nba-etl-pipeline/actions/runs/46529553480)
and saved another artifact.

## Credits and license

The game data comes from FiveThirtyEight's
[Historical NBA Elo dataset](https://github.com/fivethirtyeight/data/blob/master/nba-elo/README.md).
FiveThirtyEight credits Basketball-Reference for the game information and
[lists its data under CC BY 4.0](https://github.com/fivethirtyeight/data/blob/master/README.md).
I used the [MIT License](LICENSE) for my code. That license does not replace
the license for the original game data.
