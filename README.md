# NBA Finals ETL

This project reads scores from the 2015 NBA Finals and makes a summary for
Cleveland and Golden State. The sample has 12 rows from six games. Each game
has two rows, one for each team. The sample is included in this repo.

![How the pipeline works](assets/architecture.svg)

## The data

I saved the sample in `data/nba_2015_finals.csv`. To choose the Finals games,
I kept rows with a `game_id` starting with `201506` and a team of `CLE` or
`GSW`. The values are from the original dataset. The program reads this saved
file, so anyone can run it with the same data.

## What the code does

1. `extract()` opens the CSV and checks that it has the columns the program needs.
2. `transform()` keeps NBA games and turns the season and scores into numbers.
   It skips rows with missing or incorrect scores and checks that W or L agrees
   with the score. If the same team appears twice for the same game, it keeps
   one copy. It then counts each team's games and wins, adds up the points,
   and calculates losses, point difference, and win percentage.
3. `load()` writes the results to `output/team_summary.csv`. The Docker command
   connects the container's `/app/output` folder to the `output` folder on your
   computer. This is called a bind mount, and it keeps the CSV available after
   the container finishes.

The seven tests check reading the sample, calculating results, skipping a
missing score, removing a duplicate, saving the CSV, running all three steps,
and skipping a row from another league.

## Run it

Install and start Docker, then run these commands from the repo folder.
The program uses Python's built-in libraries, which come with the image.
`requirements.txt` records this. The input and output paths are set in the script.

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

After building the image and making the output folder, the first `docker run`
command runs the whole pipeline. The second runs all seven tests in the
container. It prints a pass or fail result and exits with an error if a test
fails. GitHub Actions also builds the image, runs the pipeline, compares the
output with the expected CSV, and runs the tests after each push to main.

## Output

The results are saved in **`output/team_summary.csv` on your computer**.
There should be one row for each team, matching the example below. A copy is
also in [`expected/team_summary.csv`](expected/team_summary.csv).

```csv
season,team,games,wins,losses,points_for,points_against,point_diff,win_pct
2015,CLE,6,2,4,561,604,-43,0.333
2015,GSW,6,4,2,604,561,43,0.667
```

The program also prints the number of rows read, rejected, removed as
duplicates, skipped from other leagues, and written. It prints the time taken
in seconds too. For this sample, it reads 12 rows, skips none, and writes two
summary rows. Golden State has four wins and Cleveland has two.

## Extra credit runs

The extra work includes the row counts and running time, a published image,
and a run on a cloud computer through GitHub Actions.

I uploaded image version `1.0.1` to GitHub Container Registry (GHCR). This lets
someone download and run the finished image. The image is public, so it can
be used without a GHCR login. Run the commands below from the repo folder.
The image is listed on the [package page](https://github.com/Jiaming-aYan/nba-etl-pipeline/pkgs/container/nba-etl-pipeline).

**Windows PowerShell:**

```powershell
New-Item -ItemType Directory -Force output | Out-Null
docker run --rm --mount "type=bind,source=$((Get-Location).Path)\output,target=/app/output" ghcr.io/jiaming-ayan/nba-etl-pipeline:1.0.1
```

**macOS/Linux:**

```bash
mkdir -p output
docker run --rm --mount "type=bind,source=$(pwd)/output,target=/app/output" ghcr.io/jiaming-ayan/nba-etl-pipeline:1.0.1
```

The image was tested on a second GitHub Actions computer. It downloaded the
public image, ran the program, and checked that the CSV matched the expected
result. The CSV and row counts were saved together as a downloadable file
called `nba-cloud-run-2`. I also kept copies in [`evidence/`](evidence/).
The steps and results are on the [run page](https://github.com/Jiaming-aYan/nba-etl-pipeline/actions/runs/46531230257).

## Credits and license

I used FiveThirtyEight's NBA Elo data for the sample. FiveThirtyEight names
Basketball-Reference as the source of the game information.
[Dataset information](https://github.com/fivethirtyeight/data/blob/master/nba-elo/README.md).

The data uses a CC BY 4.0 license. The code in this project uses an MIT license.
[Data license](https://github.com/fivethirtyeight/data/blob/master/README.md),
[code license](LICENSE).
I used AI to help with parts of the Python code. It also helped me understand errors and improve the project explanations
