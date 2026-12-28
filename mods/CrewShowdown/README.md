# Crew Showdown

45 races against the eight rival crews, on the main menu's CREW SHOWDOWN. Each
crew is a series in its own district: three duels with its members, one race
against all three, and its leader alone. Beat every crew and a hidden series
opens, THE LEADERS: they come back two at a time at the Speedway, then the five
strongest at once, all with Prototype parts.

| Crew | Leader | The leader's car | Where |
|---|---|---|---|
| Urban Maulerz | T.K. | Honda CRX | San Ricardo |
| Angel West Brotherhood | Biggi Mombassa | Subaru Impreza | Campbell Hills |
| Vixens | Sue Yen | Ford Mustang | Downtown |
| The Wild Cats | Maria | Mitsubishi Lancer Evo VIII | Angel North Central |
| Omega Tau | Jack Walker | Toyota Supra | Angel Westside |
| Public Chaos | Melody | Mazda RX-7 | Southside Beach |
| The Lordz | Poppa Zee | Chevrolet Corvette Z06 | East Angel Island |
| Legion | Carlos Carillos | Nissan Skyline GT-R | West Anderson |

The names, how well each of them drives and the crews' paint, rims, neon and
vinyls are the game's own; which car each drives is this mod's choice (the
career gives them any). It is a ladder: each win opens the next opponent, and
the leader beaten opens the next crew. Everyone keeps their car: a member
brings the one from the duel to the race against all three, and the player has
one car for a whole crew, another for the next. The Crews option opens every
crew, and THE LEADERS, from the start, still from its first opponent up.

## Changing a race

`config/arcade-series.toml` has them all. Run Engstrom's racecheck over it:

    racecheck <game folder> --rivals <an empty file> --file mods/CrewShowdown/config/arcade-series.toml [race numbers, from 1]

Each opponent is better than the one before: `skill` is one number for a whole
crew and a little more for its leader, and the cars and routes are chosen so
that the lead of the AI in the player's car shrinks from race to race. It wins
38 of the crews' 40 and none of THE LEADERS' five, which are meant to be hard.
Not yet settled by play.

`tools/make_challenge_art.py --only ex_showdown` draws the pictures.
