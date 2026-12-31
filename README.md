# Mobile Police Patlabor - Game Edition (PlayStation) — English Translation

An English fan translation of *Kidou Keisatsu Patlabor - Game Edition* (機動警察パトレイバー ゲームエディション,
Bandai Visual / Production I.G, 2000, SLPS-02239) for the Sony PlayStation, by **shadwolf-labs**.

**Also known as:** Kidou Keisatsu Patlabor. **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0.2** (30 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The opening movie with English subtitles](screenshots/opening.png)

![A story scene](screenshots/story.png)
![A newspaper](screenshots/newspaper.png)

![A briefing card](screenshots/briefing.png)
![A stage with its radio voices subtitled](screenshots/stage_voice.png)

![The staff roll](screenshots/staff_roll.png)

## Translated

- All story dialogue: every scene between the missions, with the speakers' name plates
- English subtitles for every voice the original game shows no text for: the battle heard over the laptop
  at the start, and the briefings, radio talk and fights in the missions; songs are not subtitled
- The opening movie's narration, as English subtitles
- The episode title cards, the newspapers and the assignment letter
- The mission pictures: the briefing cards (target Labor makers and the place names), the MISSION START /
  COMPLETE / FAILED stamps and the results screen
- The memory-card messages, the save screen and the notice shown at the start of a new game
- The ending's staff roll: every name under every role, in English on a black box over the Japanese, timed to
  the roll
- The title screen (with a credit line)

Names follow the English releases of the Patlabor anime (Noa Izumi, Asuma Shinohara, Kiichi Goto, Isao Ohta,
Takeo Kumagami, Shige, Shinobu Nagumo ...).

## Patching

The game is one data track. Apply the patch to the `.bin`, keep the `.cue` as it is.

| Your copy (Redump) | Patch |
|---|---|
| `Mobile Police Patlabor - Game Edition (Japan).bin` (SLPS-02239) | `Mobile.Police.Patlabor.-.Game.Edition.Japan.English.1.0.2.xdelta` |

Apply the patch with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher.
Keep the patched file's name as `Mobile Police Patlabor - Game Edition (Japan).bin` (or edit the `.cue` to
match). The patch refuses a file that is not the right dump.

Checksums before patching (Redump):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| `.bin` | 545,548,752 | B7B7F329 | 3baeeee0fa9a3800f30f4ebc51478094 | ce1368899fa237805dd6194d19e98a4a976509bf |

After patching:

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| `.bin` (English 1.0.2) | 545,548,752 | 2C770883 | 0bf1947fee40402a8fe59ee8b361edc3 | b85cc6bd968042d0bc3a2ed8e438516cf7a5cee6 |

The patched game is meant to run on a real PlayStation; it was tested in PCSX-Redux and DuckStation.

## Notes

- A few staff names in the ending have no reading given anywhere in the game; those use the most likely reading.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, numpy).
No game data is included in this repository. Put the Redump `.bin`/`.cue` in the project folder, extract the
disc files to `work/disc/` with `tools/disc.py`, then `python -X utf8 tools/insert.py NAME` writes `test_NAME/`,
and `python -X utf8 tools/release.py VERSION` makes the patch. [`NOTES.md`](NOTES.md) describes the game's
formats and the techniques used.

## Version history

- **1.0.2** (2026-12-30): fixes the unreadable labels on the overall rating screen at the end of the game, and translates
  the maker's name on a briefing card (TAISYO) in the last mission. Apply this patch to the original Japanese disc, not
  to a disc already patched with an earlier version.
- **1.0.1** (2026-12-29): fixes voice subtitles, opening-movie subtitles and English staff roll that could show only a black
  box with missing text on an original PlayStation. Apply this patch to the original Japanese disc, not to a disc
  already patched with 1.0.
- **1.0** (2026-12-21): first release.

## Credits

Translation, tools and testing by shadwolf-labs. Fonts: DejaVu (Bitstream Vera licence), Cabin (SIL Open Font
Licence) and the X11 misc-fixed 6x12 font (public domain), see [`tools/fonts`](tools/fonts).

*Mobile Police Patlabor* © HEADGEAR / Bandai Visual / Production I.G. This is an unofficial fan translation;
it contains no game data.
