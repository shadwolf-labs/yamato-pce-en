# Uchuu Senkan Yamato (PC Engine Super CD-ROM²) — English Translation

A complete English fan translation of *Uchuu Senkan Yamato* (宇宙戦艦ヤマト, Human, 1992, serial HMCD 2004)
for the PC Engine Super CD-ROM², by **shadwolf-labs**.

**Also known as:** Space Battleship Yamato, Star Blazers. **Platform:** PC Engine CD (TurboGrafx-CD / TurboGrafx-16 CD).

**Current version: 1.1** (27 November 2026). Download it from [Releases](../../releases/latest) or the [`release/`](release/) folder.

## Screenshots

![Original Japanese title screen next to the English title screen](screenshots/title_comparison.png)

![A cutscene with English subtitles](screenshots/cutscene_subtitles.png)

## Translated

- All dialogue, bridge and battle messages, menus and the analyzer
- Cockpit monitor labels, damage-control and energy displays, radar names
- Chapter title cards, the galaxy map and in-scene captions
- Title logo, opening credits and logo animation, ending card and staff credits
- English subtitles for every voiced cutscene, the CD-audio narration and the two voiced
  Wave-Motion Gun sequences during battles

## Patching

Download the patch for your copy of the game, plus `README.txt`, from [`release/`](release/):

| Your copy of the game | Patch file(s) |
|---|---|
| **Redump** dump, 16 `.bin` tracks + `.cue` (recommended) | `(Track 02).xdelta` and `(Track 16).xdelta`, applied to those two tracks |
| **Single-file image**, one `Uchuu Senkan Yamato (JP).img` with `.cue` or `.ccd`/`.sub` | `(single-file img).xdelta`, applied to the `.img` |

Both give exactly the same translated game; the audio is untouched. `release/README.txt` has step-by-step
instructions and the checksums of the files before and after patching. The patch format was tested with
[Delta Patcher](https://github.com/marco-calautti/DeltaPatcher), which refuses to patch a file that doesn't match.

Requires the Super CD-ROM² System Card 3.0 (tested with the US System Card 3.0 in Geargrafx).

## Notes

- The original game has no pause button. Run + Select together resets the game.
- The ending stays on its final screen until Run + Select, as in the original.

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, NumPy).
No game data is included in this repository.

1. Join the Redump tracks into one 2352-byte-sector image named `Uchuu Senkan Yamato (JP).img` in the project
   folder and extract the data tracks with `tools/extract_tracks.py` (gives `work/track02.bin`). The build also
   reads the Japanese script catalogue `script/script_master.json` (message text and disc locations), which is
   not included here because it is the game's own text; `tools/extract.py` is the starting point for it.
2. `python3 tools/build_script.py . NAME` builds `tools/testNAME.sectors`.
3. `python3 tools/apply_sectors.py . tools/testNAME.sectors NAME` writes `test_NAME/Yamato_testNAME.cue/.img`.

[`NOTES.md`](NOTES.md) describes the game's formats and the patching techniques;
[`REVIEW_LOG.md`](REVIEW_LOG.md) records every build and fix.

## Credits

Translation and hacking: shadwolf-labs.
*Uchuu Senkan Yamato* © Yoshinobu Nishizaki / Human 1992. This is an unofficial fan project, not affiliated
with the rights holders. Please own the original game.

## Version history

- **1.1** (2026-11-27): opening narration - fixed graphics corruption over the mushroom cloud, subtitles
  re-timed so each line stays on its own shot.
- **1.0** (2026-11-26): first release.
