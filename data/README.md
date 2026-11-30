# Sample data

`nba_2015_finals.csv` contains 12 original team-game rows from the six games of
the 2015 NBA Finals (Cleveland Cavaliers and Golden State Warriors). It is a
fixed subset of FiveThirtyEight's [`nbaallelo.csv`](https://github.com/fivethirtyeight/data/blob/master/nba-elo/nbaallelo.csv).
The rows were selected where `game_id` begins with `201506` and the two teams
are `CLE` and `GSW`. Only nine source columns were retained; the values were
not changed. The upstream [data dictionary](https://github.com/fivethirtyeight/data/blob/master/nba-elo/README.md)
explains the fields.

FiveThirtyEight credits Basketball-Reference for the game information. The
upstream repository makes its data available under
[CC BY 4.0](https://github.com/fivethirtyeight/data/blob/master/README.md).
This project's MIT license covers its code, not the upstream data.
