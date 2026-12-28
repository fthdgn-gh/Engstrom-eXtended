# Arcade Remix

75 new arcade races, on the main menu's ARCADE REMIX: 15 series of five, as
many as the arcade has, each with a theme. The arcade's own 75 races, their progress and unlocks stay
as they are; wins here are kept in the driver's profile by each race's name
(`remix-night-shift/3`), so a series' `id` must not change.

| Series | What it is |
|---|---|
| Night Shift | Small cars after dark, neon on: mixed grids, a point-to-point and a sprint |
| Front Runners | Hot hatches and other small cars on short circuits, and a Showoff |
| Storm Warning | Rain, and only rain; a wet Showoff among the races |
| Back Roads | Point-to-point only |
| The Long Haul | More laps than the arcade asks, up to ten; one lap without a scratch |
| Green Light | Sprints only, one of them for the speed over the line |
| Sunday Morning | American muscle and V8s, early |
| Rear View | Light rear-wheel drive sports cars, and a perfect lap |
| Two's Company | One or two rivals |
| Odd One Out | Your car does not belong: a prototype Beetle among stock supercars, old muscle against imports, a duel, and an Extreme Nitrous finale |
| Grand Finale | The fastest cars, ending with prototype Vipers |
| Modders Bronze, Silver, Gold | Bonus: time trials in prototypes, hidden until every race above is won |
| Extreme Nitrous Remix | Hidden until the bonus series are won too |

No circuit here is raced in the arcade's own series the same way round. A win
is first place; three wins open the next series and four open a series' last
race. The Series option opens every series from the start, the hidden ones too.

Eight races are eliminations, where the last car drops out until one is left:
Mind the Gap (Night Shift), Short Straw (Front Runners), Washed Out (Storm
Warning), Run for It and Flash Flood (Back Roads), Last in Church (Sunday
Morning), Winner Stays On (Grand Finale) and Empty Bottle (Extreme Nitrous
Remix).

## Changing a race

`config/arcade-series.toml` has them all. Run Engstrom's racecheck over it:

    racecheck <game folder> --rivals <an empty file> --file mods/ArcadeRemix/config/arcade-series.toml [race numbers, from 1]

It drives every car, the player's (`*`) too, and prints who finishes and when.
The player's autopilot wins 15 of the arcade's own 52 races; these are set by
`skill` and the cars to be about as hard. The AI wins about four in ten here. Other
targets: a Showoff 15,000 to 25,000 points before the car's multiplier, a
perfect lap 1.05 x the AI's, the speed sprint halfway from the AI's speed to
its best run, the time trials 1.00 (Bronze), 0.97 (Silver) and 0.94 (Gold) x
the AI's lap, from challengecheck. Not yet settled by play.

`tools/make_challenge_art.py --only ex_remix` draws the pictures.
