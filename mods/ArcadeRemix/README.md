# Arcade Remix

Twenty new arcade races, on the main menu's ARCADE REMIX: four series of five,
each with a theme. The arcade's own 75 races, their progress and unlocks stay
as they are; wins here are kept in the driver's profile by each race's name
(`remix-night-shift/3`), so a series' `id` must not change.

| Series | What it is |
|---|---|
| Night Shift | Small cars after dark, neon on: mixed grids, a point-to-point and a sprint |
| Storm Warning | Rain, and only rain; a wet Showoff among the races |
| The Long Haul | More laps than the arcade asks, up to ten; one lap without a scratch |
| Odd One Out | Your car does not belong: a prototype Beetle among stock supercars, old muscle against imports, a duel, and an Extreme Nitrous finale |

No circuit here is raced in the arcade's own series the same way round. A win
is first place; three wins open the next series and four open a series' last
race. The Series option opens all four from the start.

## Changing a race

`config/arcade-series.toml` has them all. Run Engstrom's racecheck over it:

    racecheck <game folder> --rivals <an empty file> --file mods/ArcadeRemix/config/arcade-series.toml [race numbers, from 1]

It drives every car, the player's (`*`) too, and prints who finishes and when.
The player's autopilot wins 15 of the arcade's own 52 races; these are set by
`skill` and the cars to be about as hard. The Showoff's and the perfect lap's
targets are set by hand: 25,000 points before the car's multiplier, and 1.05 x
the AI's lap. Not yet settled by play.

`tools/make_challenge_art.py --only ex_remix` draws the pictures.
