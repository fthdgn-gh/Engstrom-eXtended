# Elimination

Ten races on the main menu's ELIMINATION where the car in last place drops
out, until one is left.

| Series | The rule |
|---|---|
| Last One Out | Circuits: the last car is out at the end of every lap |
| Ticking Clock | Mostly point-to-point: the last car is out every 15 to 20 seconds |

A win is the last car left. Three wins open the second series and four a
series' last race; the Series option opens both from the start.

## Changing a race

`config/arcade-series.toml` has them all; the rule is each race's
`elimination` (Engstrom's docs/port/elimination.md). Run its racecheck over
the file:

    racecheck <game folder> --rivals <an empty file> --file mods/Elimination/config/arcade-series.toml [race numbers, from 1]

The player starts last on the grid, so the first car out must not come too
early. The AI in the player's car finishes second in nine of the ten, fourth in
ELEVENTH HOUR. Not yet settled by play.
