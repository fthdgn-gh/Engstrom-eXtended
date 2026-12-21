# Challenge Series

Five kinds of challenge (Time Trial, Perfect Lap, Speed Challenge, Speed
Sprint, Showoff), each with three series of five: easy, normal and hard, in
cars with Sports, Competition and Prototype parts. The rules, the unlocking
and the file's format are Engstrom's (its docs/port/challenge-series.md).
What a driver has won is kept in their profile, by each challenge's name
(`speed-sprint-1/3`): it stays when this mod is off, and a series' `id` must
not change.

## The targets

`python tools/challenge_targets.py <challengecheck> <game folder>`
(challengecheck is a tool Engstrom builds) has the AI drive
every challenge in its own car, without graphics, and writes the targets as a
share of what it did. `--check` only compares. Run it after changing a
challenge or the handling.

| Kind | Easy | Normal | Hard |
|---|---|---|---|
| Time Trial | 1.06 x the AI's time | 0.98 x | 0.92 x |
| Perfect Lap | 1.08 x the AI's time | 1.02 x | 0.96 x |
| Speed Challenge | 0.85 x the speed the AI could have held all lap | that speed | a fifth of the way from it to the lap's average speed, at least 1.04 x |
| Speed Sprint | 0.93 x the AI's speed over the line | halfway from it to the best run | 0.8 of the way |

Times are whole seconds, speeds whole mph. The AI fires its nitrous early in
a sprint; kept for the end it is worth 10 to 40 mph over the line. The best
run is the fastest of the AI's with the nitrous kept for the last 50 m, 75 m,
and so on (`RaceSession::setAutopilotNitroFrom`), so a hard sprint has been
beaten in the simulation by a car driven that way.

The other hard targets are not: they are set by the original's own, measured
the same way. Most of its time trials ask 0.92 to 1.01 of the AI's time (the
hardest 0.77), its perfect laps 1.02 to 1.13, its speed challenges 0.77 to
1.20 of what the AI holds. Not yet settled by play.

A **Showoff** is a score to beat in three minutes
(Engstrom's docs/formats/game-modes.md). The AI does no stunts,
so its targets are set by hand, by what they ask of the driver: the target
over the car's multiplier (1 to 3). The original's three ask 8,300, 26,700 and
87,500; ours rise from about 8,700 to 29,400 (easy), 35,000 to 66,700 (normal)
and 83,300 to 116,700 (hard). Not yet settled by play. High speed alone scores (the
AI makes up to 200,000 in a fast car), so a target is also at least 1.25 x the
AI's score. The targets tool checks both and never rewrites these. As in the
arcade, a score past the route's record becomes it.

The committed targets are the Windows build's. Another compiler's rounding
sends the AI down a slightly different lap, so `--check` differs elsewhere:
it was 7 of the 60 on Linux with the first targets, most by 1, a few speed
challenges by 5 to 8 mph (one slow corner decides the speed held).

## The pictures

`tools/make_challenge_art.py` draws the backgrounds and the lettering into
`ui/textures/`, in the manner of the arcade's own pictures but an original
design: a blurred street, its horizon and tilt from the pose, and a font a
series (OFL and Apache, fetched from Google Fonts). The car between them is
the player's own install's, drawn live by Engstrom: none of the game's artwork
is here. Run it after changing a name or a pose's height, distance, up, tilt or
zoom. The names on the pictures, and the challenges' own, are English in every
language.
