# Menu Sounds

The menus' sounds in another style, picked on the MODS screen: Chrome
(clean tones), Retro (chip sounds) or Glass (bells). Every sound is made by
`tools/make_menu_sounds.py` in the EX repository, from oscillators and
noise: nothing recorded.

## Your own sounds

A sound in a `sounds/ui/` folder replaces the game's sound of the same name
(the file's name without its extension, any case). Put them in either:

- the `sounds/ui/` folder of Engstrom's user folder (beside `settings.toml`):
  yours, used with any mod and kept through updates; or
- a mod of your own, to share: a folder in `mods/` with a `mod.toml` (copy
  this one's, with your own `id` and `name`) and its `sounds/ui/`.

| Name | When it plays |
|---|---|
| `select` | the selection moves |
| `click` | a choice is made |
| `swoosh` | a menu row slides in (one per row) |
| `no` | something is not allowed |
| `warning` | a warning message |

Formats: OGG, Opus, MP3, FLAC, WAV or M4A, up to 20 seconds. Keep them
short and about as loud as the game's. Also replaceable: the race's
`sounds/race/` (`count`, `wipeout`, ...) and Show Off's `sounds/cruise/`,
and music in `music/` (the soundtrack) and `music/menu/` (the menus'
music); see Engstrom's docs/port/modding.md, "Sound packs".
