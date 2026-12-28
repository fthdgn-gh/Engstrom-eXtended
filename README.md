# Engstrom eXtended (EX)

Engstrom's own mod pack: additions to Juiced for
[Engstrom](https://github.com/fthdgn-gh/Engstrom), each a mod you can switch
on and off on Engstrom's MODS screen (main menu). Like Engstrom, it holds no
file of the game's: it needs your own Juiced install.

## Layout

This folder is itself a mod (`mod.toml` at the top) and a pack: its own
mods are in `mods/`, laid out like Engstrom's own `mods/` folder. Each
subfolder there holding a `mod.toml` is a mod you switch on and off by
itself; a folder without one groups mods, and a mod can hold mods of its own
in its `mods/` too. A mod mirrors the game's install: a file in a `.dat` archive is
replaced by the same name in a folder named after the archive
(`scripts/arcaderaces.txt` for scripts.dat's), a loose file by the same
path, and Engstrom's own config files by `config/<name>`. Engstrom's
[modding guide](https://github.com/fthdgn-gh/Engstrom/blob/main/docs/port/modding.md)
has the details.

```
mod.toml          EX itself
config/           EX's own config changes (strings.toml, frontend.toml...)
mods/<mod>/       a mod of EX's, with its mod.toml (or mods/<group>/<mod>/)
tools/            packaging
```

Each mod's `mod.toml`: `id`, `name`, `version`, `author`, `description`,
`engstrom` (the oldest Engstrom it runs on: the version that first has every
modding feature it uses), `requires = ["id", ...]` (loaded before it) and
`conflicts = ["id", ...]`, and `[[option]]` tables for choices made on the
MODS screen (each choice a folder `options/<option>/<choice>/` laid over the
mod). Every mod declares `engstrom`.
`experimental = true` marks a mod still rough: it is installed switched off
(from Engstrom 0.2.5), and its name ends in "(Experimental)".
Ids are unique across EX; give a mod inside a pack an id that says so
(`ex-rally-gravel`).

## Mods

| Mod | Folder | Needs Engstrom | What it does |
|---|---|---|---|
| Menu Colors | `mods/MenuColors` | 0.2.1 | The menus in a palette picked on the MODS screen: Neon, Ice, Crimson or Sunset. Each palette's `config/ui.toml` and highlight bar are written by `tools/make_menu_colors.py` |
| HUDs | `mods/HUDs` | 0.2.2 | The race HUD in a design picked on the MODS screen: Juiced (the game's own, redrawn sharp), Arc, Minimal or Dash Strip, each in the car's HUD colour and with a touch form clear of the touch keys. Every race type (circuits, sprints, the challenges, Show Off) and split screen. Written by `tools/make_huds.py`; Saira fonts under the SIL OFL |
| Language Pack | `mods/LanguagePack` | 0.2.2 | Turkish, Portuguese (Brazil), Ukrainian, Romanian and Hungarian on OPTIONS, GAME, LANGUAGE: every menu, option, message and the race HUD (the credits, legal notices and names stay as they are). The translations are `languages/<id>/*.txt` (corrections welcome), the mod written by `tools/make_languages.py`; Russo One font under the SIL OFL |
| Menu Sounds | `mods/MenuSounds` | 0.2.2 | The menus' sounds (select, click, swoosh, no, warning) in a style picked on the MODS screen: Chrome, Retro or Glass. Made by `tools/make_menu_sounds.py` from oscillators and noise, nothing recorded; the mod's README shows how to make your own |
| Challenge Series | `mods/ChallengeSeries` | 0.2.5 | 75 challenges on the main menu's CHALLENGE SERIES: Time Trial, Perfect Lap, Speed Challenge, Speed Sprint and Showoff, each in an easy, a normal and a hard series of five. Its README says how the targets are set (`tools/challenge_targets.py`) and the pictures drawn (`tools/make_challenge_art.py`) |
| Arcade Remix | `mods/ArcadeRemix` | 0.2.5 | 75 new arcade races on the main menu's ARCADE REMIX: 11 themed series up to a Grand Finale, three bonus series of time trials and an Extreme Nitrous series for those who win them all. The arcade's own races and progress stay as they are |
| Crew Showdown | `mods/CrewShowdown` | 0.2.5 | 45 races on the main menu's CREW SHOWDOWN against the eight rival crews in their own districts and colours: each member one-on-one, then all three at once, then its leader, and a hidden series after them all |
| Championship | `mods/Championship` | 0.2.5 | Several races for points, with the standings after each: a race type in Custom Race and in HOST, and some of the career's races |
| Elimination | `mods/Elimination` | 0.2.5 | The car in last place drops out until one is left: a race type in Custom Race and in HOST, and some of the career's races |
| Ghosts | `mods/Ghosts` | 0.2.5 | Race your own best run, a see-through car, in time trials, perfect laps and speed sprints (the arcade's and the Challenge Series'), in Ice, Gold, Green or Pink |
| Smoke & Sparks | `mods/SmokeAndSparks` | 0.2.2 | Thicker tyre smoke and dust, more sparks and bigger nitrous flames: More, Heavy or Extreme. Written by `tools/make_smoke_and_sparks.py` |
| Cameras | `mods/Cameras` | 0.2.5 | More views on the camera button: a far chase, the bonnet (placed for each car) and the bumper, each on or off; and the field of view Original, Wide or Wider |
| Easy Reading | `mods/EasyReading` | 0.2.5 | Colors for red-green or blue-yellow colour blindness wherever green, yellow and red mean something, with the respect graph's lines named by their leaders; a Large or Larger race HUD (with any design of the HUDs mod; Dash Strip's bar keeps its size) and menu text |
| Rivals | `mods/Rivals` | 0.2.5 | How hard the opponents drive: Original, Relaxed, Tough or Ruthless, and their catch-up on or off. No extra grip or power for them, and your own crew mates stay as they are |
| Career Options | `mods/CareerOptions` | 0.2.5 | Starting money, prize money, prices and respect, each Original, Easy or Hard; all but the starting money in any career, at any time |
| Pink Slips | `mods/PinkSlips` | 0.2.5 | Set up your own pink slip race in the career: HOST on the calendar, Pink slip as the RACE TYPE, then the crew, class, route and the make or country of car to race for |
| Free Roam (Experimental) | `mods/FreeRoam` | 0.2.5 | Pick a district and drive all of it alone, every route open at once: CUSTOM RACE > FREE ROAM |
| Holden Commodore (Experimental) | `mods/Commodore` | 0.2.1 | The Holden Commodore cut from Juiced, in custom races (GROUP B and ALL CARS). Its model and physics are your install's own; the mod adds its entry, on the Monaro's bonnet, bumpers and wheels |

## Installing

Put this folder in the `mods/` folder of Engstrom's user folder (where its
`settings.toml` and `engstrom.log` are), named `ex`:

| Target | Folder |
|---|---|
| Windows | `%APPDATA%\Engstrom\mods\ex` |
| Linux | `~/.local/share/Engstrom/mods/ex` |
| macOS | `~/Library/Application Support/Engstrom/mods/ex` |
| PS5 | `/data/engstrom/mods/ex` |
| PS Vita | `ux0:data/Engstrom/mods/ex` |
| Switch 2 | `sdmc:/switch/engstrom/mods/ex` |

Then open MODS on the main menu: EX and its mods are listed, new ones
switched on, but for the experimental ones: switch those on yourself.

## Working on EX

Clone straight into the mods folder and edit there; MODS → DONE reads the
game again without a restart:

```
git clone <this repository> "%APPDATA%\Engstrom\mods\ex"
```

`python tools/package.py` makes `dist/engstrom-ex-<version>.zip` (the
`ex/` folder, without the repository's own files) for a release.

## Licence

GPL-3.0-or-later, as Engstrom (`LICENSE`).
