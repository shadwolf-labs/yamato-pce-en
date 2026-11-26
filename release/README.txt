Uchuu Senkan Yamato (PC Engine Super CD-ROM2) - English translation
by shadwolf-labs

WHAT YOU NEED
- The Redump dump of the game: "Uchuu Senkan Yamato (Japan)", 16 tracks (.bin files + .cue), serial HMCD 2004.
  The two files this patch changes must match:
    Uchuu Senkan Yamato (Japan) (Track 02).bin  CRC32 367d1aaa  MD5 0777805cf86602028ff50c6a1ffd09db
    Uchuu Senkan Yamato (Japan) (Track 16).bin  CRC32 2d93d7cb  MD5 e1d9203e2bf2d2b98cad5c6a160d2d3e
- An xdelta patcher: xdelta3, Delta Patcher, xdeltaUI, or Rom Patcher JS (in a web browser).
- To play: an emulator or console with the Super CD-ROM2 System Card 3.0 (tested with the US System Card 3.0).

HOW TO PATCH
1. Copy the whole game folder (keep your original).
2. In the copy, apply
     "Uchuu Senkan Yamato (Japan) (Track 02).xdelta"  to  "Uchuu Senkan Yamato (Japan) (Track 02).bin"
     "Uchuu Senkan Yamato (Japan) (Track 16).xdelta"  to  "Uchuu Senkan Yamato (Japan) (Track 16).bin"
   and save each result under the SAME file name as the track it came from (replace it in the copy).
   With xdelta3 on the command line:
     xdelta3 -d -s "...(Track 02).bin" "...(Track 02).xdelta" "patched (Track 02).bin"
3. Load the game's .cue file as usual. The 14 audio tracks are not changed.

Patched results:
    Track 02  CRC32 65e53d40  MD5 eeda1d022610f0b884b5148d5534d03d
    Track 16  CRC32 2034b670  MD5 2edaff6a14ad98450da842ac6d1a5df3
If a patcher reports a checksum error, the track you used is not the Redump one.

WHAT IS TRANSLATED
All dialogue, menus, the analyzer, cockpit monitor labels, chapter title cards, the galaxy map, the title logo
and opening, credits, and English subtitles for every voiced cutscene, the CD-audio narration and the two
voiced Wave-Motion Gun sequences during battles. Names follow Star Blazers.

NOTES
- The game has no pause button (the original does not either). Run + Select together resets the game.
- The ending stays on the final screen until you press Run + Select, as in the original.
