# Sample data

`nba_2015_finals.csv` has 12 team-game rows from the six 2015 Finals games
between Cleveland and Golden State. I took them from FiveThirtyEight's
[`nbaallelo.csv`](https://github.com/fivethirtyeight/data/blob/master/nba-elo/nbaallelo.csv).

I kept rows whose `game_id` starts with `201506` and whose teams are `CLE` and
`GSW`. I kept nine columns and did not change the values. The
[source notes](https://github.com/fivethirtyeight/data/blob/master/nba-elo/README.md)
explain what the columns mean.

FiveThirtyEight credits Basketball-Reference for the game information. Its
[repo README](https://github.com/fivethirtyeight/data/blob/master/README.md)
lists the data under CC BY 4.0. The MIT license in this project is for my code,
not the original data.
