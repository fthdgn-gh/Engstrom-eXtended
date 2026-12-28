# Crew Showdown

40 races against the eight rival crews, on the main menu's CREW SHOWDOWN. Each
crew is a series in its own district: three duels with its members, one race
against the whole crew, and its leader alone.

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
the leader beaten opens the next crew. The Crews option opens every crew from
the start, still from its first opponent up.

## Changing a race

`config/arcade-series.toml` has them all. Run Engstrom's racecheck over it:

    racecheck <game folder> --rivals <an empty file> --file mods/CrewShowdown/config/arcade-series.toml [race numbers, from 1]

Each opponent is better than the one before: `skill` is one number for a whole
crew, its leader's 5 above (Biggi's 10: the game has him under Brother Clide),
and the player's cars are chosen so that the AI's lead in them shrinks from race
to race. It wins 35 of the 40. Not yet settled by play.

`tools/make_challenge_art.py --only ex_showdown` draws the pictures.
