Uchuu Senkan Yamato (PC Engine Super CD-ROM2) - English translation
by shadwolf-labs
Version 1.1 (2026-11-27)

There are two ways to patch, depending on how your copy of the game is laid out. Pick the one that matches.
Both give exactly the same translated game.

WHAT YOU NEED
- Your copy of the game in one of these two forms (see the checksums below to tell which you have):
    A) The Redump dump "Uchuu Senkan Yamato (Japan)": 16 tracks (16 .bin files + .cue), serial HMCD 2004.
    B) A single-file image: one "Uchuu Senkan Yamato (JP).img" holding the whole disc, with a .cue or
       .ccd/.sub alongside (the TruRip-style dump).
- An xdelta patcher: Delta Patcher, xdelta3, xdeltaUI, or Rom Patcher JS (in a web browser).
- To play: an emulator or console with the Super CD-ROM2 System Card 3.0 (tested with the US System Card 3.0).

Every patcher above checks the file before patching. If it says the file is "not the right one" or reports a
checksum error, your file is not the dump that patch is for. Nothing is changed when that happens.

------------------------------------------------------------------------------------------------------------
A) REDUMP SET (16 .bin tracks)

The two files this patch changes must match:
    Uchuu Senkan Yamato (Japan) (Track 02).bin  CRC32 367d1aaa  MD5 0777805cf86602028ff50c6a1ffd09db
    Uchuu Senkan Yamato (Japan) (Track 16).bin  CRC32 2d93d7cb  MD5 e1d9203e2bf2d2b98cad5c6a160d2d3e

1. Copy the whole game folder (keep your original).
2. In the copy, apply
     "Uchuu Senkan Yamato (Japan) (Track 02).xdelta"  to  "Uchuu Senkan Yamato (Japan) (Track 02).bin"
     "Uchuu Senkan Yamato (Japan) (Track 16).xdelta"  to  "Uchuu Senkan Yamato (Japan) (Track 16).bin"
   Delta Patcher patches the file in place, so the result keeps the same name.
   With xdelta3 on the command line, save each result under the SAME name as the track it came from:
     xdelta3 -d -s "...(Track 02).bin" "...(Track 02).xdelta" "patched (Track 02).bin"
3. Load the game's .cue file as usual. The 14 audio tracks are not changed.

Patched results:
    Track 02  CRC32 2f9440bb  MD5 3b47603055096846051fea724883aea4
    Track 16  CRC32 00e3420b  MD5 51fd87ecbad8878cbfc8d74ca30b6744

------------------------------------------------------------------------------------------------------------
B) SINGLE-FILE IMAGE (.img)

The .img must match:
    Uchuu Senkan Yamato (JP).img  378,568,512 bytes  CRC32 23d40dcc  MD5 ccc3ca57e4c8dc8edc03f40ec0a1cb9a
(This image is the 16 Redump tracks joined end to end, so the disc contents are identical to set A.)

1. Copy the whole game folder (keep your original).
2. In the copy, apply "Uchuu Senkan Yamato (Japan) (single-file img).xdelta" to the .img file.
   Keep the result under the .img's original name. The .cue, .ccd and .sub files are not changed.
3. Load the .cue (or .ccd) as usual.

Patched result:
    .img  CRC32 22f7f9e7  MD5 5851335d9c452a03b9587dfabec6c92a

A single-file image with a different size or checksum was made with different settings and will not match.
Converting it to the Redump layout (set A) and using those patches is the reliable way round that.

------------------------------------------------------------------------------------------------------------
WHAT IS TRANSLATED
All dialogue, menus, the analyzer, cockpit monitor labels, chapter title cards, the galaxy map, the title logo
and opening, credits, and English subtitles for every voiced cutscene, the CD-audio narration and the two
voiced Wave-Motion Gun sequences during battles.

NOTES
- The game has no pause button (the original does not either). Run + Select together resets the game.
- The ending stays on the final screen until you press Run + Select, as in the original.

VERSION HISTORY
1.1 (2026-11-27)  Opening narration: fixed graphics corruption over the mushroom cloud (dotted sky /
                  a wrong picture), subtitles re-timed so each line stays on its own shot, one line shown longer.
1.0 (2026-11-26)  First release.
