# Uchuu Senkan Yamato (PC Engine Super CD-ROM², Human 1992) – English translation notes

## How to build a test disc
    python3 tools/build_script.py . <NAME>          # writes tools/test<NAME>.sectors, prints any text that doesn't fit
    python3 tools/apply_sectors.py . tools/test<NAME>.sectors <NAME>   # -> test_<NAME>/Yamato_test<NAME>.cue/.img
    python3 tools/export_script.py .                 # refresh script/Yamato_script.xlsx (English column from the tools)
Saves/states from one test disc don't carry over to another (the resident program and overlays sit in RAM).

## Disc
- One .img with 16 tracks; data on track 2 (LBA 3590) with a near-identical copy on track 16 (LBA 126229).
  apply_sectors.py writes each patched sector to both copies.
- work/track02.bin, work/track16.bin = extracted 2048-byte user data.
- IPL loads 20 sectors from sector 2 to $4000; the resident program is $4000-$5FFF (CD RAM bank $87, always mapped).

## Text
- Plain Shift-JIS, drawn with the System Card font (EX_GETFNT, $E060). ~8,500 Japanese characters, 276 messages,
  most repeated in many chapter overlays (one English line patches every copy).
- Message format: pages separated by $01, message ends with $00 xx. Full-width spaces pad/centre lines.
- Box widths: 12 cells (bridge/briefing/centre box), 10 cells (side box with a face: advice, analysis reports,
  analyzer, comms), 16 cells (game-over screen). tools/layout.py guesses the box from the padding;
  overrides in translations.W_OVERRIDE.
- ？ in a message = number filled in at run time -> those messages have fixed layouts (translations.FIXED)
  that keep each ？ at its original byte position.

## Narrow font (tools/yfont.py)
- All 20 glyph-fetch sites (`LDA $01..STA $FB, JSR $E060`) now call NEWGET at $5A70 (resident free space).
- First byte >= $80 -> normal Shift-JIS. Otherwise the 2 bytes are two ASCII letters drawn as one 16x16 cell
  from an 8x16 font (DejaVu Sans Mono Bold, ' '..'z', rows 1-14). So English = ASCII, 2 letters per cell.
- Resident free space $5A70-$5FFF: 1391 of 1424 bytes used (font + code + two crew names).

## Crew name labels (tools/extras.py)
- Name list 古代/島/真田/... (33 copies) rewritten in place; Tokugawa and Analyzer live in the resident area.
- Labels are sprites; each crew member points to a 1/2/6-sprite layout. Rewritten as 3/2/4-sprite layouts
  (34 copies) so the English names show in full.

## Chapter title cards (tools/titlecards.py)
- 10 cards (chapter 4 has Part 1/Part 2). Each = 8 sectors loaded to VRAM $0000: BAT (2 sectors), 2 empty,
  tiles from tile $100 (4 sectors, max 256 tiles), uncompressed 4bpp, palette 0 (black/white/2 greys).
- English cards rendered with Liberation Sans Bold and rebuilt as tiles + BAT in the same space.

## Voice (voice_clips/, tools/export_voice.py, tools/adpcm.py)
- Story scenes: 47 ADPCM clips streamed with AD_CPLAY (16 kHz, MSM5205, high nibble first) -> sceneNN_sSSSSS.mp3.
- Battle: one shared 64 KB ADPCM bank of sound effects (sector 2783 and 16 copies), no speech.
- CD audio tracks are music only (trackNN.mp3).

## Jumping to a chapter in Geargrafx (for testing)
- Each chapter starts with a scene program 128 sectors before its title card:
  668, 3016, 6095, 9419, 11227, 13398, 15168, 17963, 25725, 30929.
- Break at $E009 after choosing CONTINUE (first load = sector 668), write the new sector to $2655/$2657 and
  to ZP $FD/$FE, continue. Some later scenes then show leftover graphics (they expect earlier scenes to have
  loaded shared tiles) - this also happens on the original disc and is not caused by the patch.

## Done / checked in Geargrafx (test G)
- Chapter 1, 2 and 9 briefings, bridge messages, side box (10 wide), name labels incl. 4-sprite Tokugawa,
  game-over screen, English title cards (Episode 1, 2).

## Not done yet
- Chapter title list, BGM/movie menu and ending credits are patched but not yet seen in game
  (need a save with cleared chapters / reaching the ending).
- Title screen logo (宇宙戦艦ヤマト) is still the Japanese logo graphic.
- Subtitles for the voiced scenes (transcripts from Subtitle Edit first).
- Credits: names from MobyGames' TurboGrafx CD credits; the cooperation list was romanized by usual readings.

## Voice subtitles (test_O, engine v3)
- English for all 47 voiced scenes: tools/voice_en.py -> tools/write_en_srt.py -> voice_clips/<scene>.en.srt and script/voice_subs.json.
- tools/subs.py (run by build_script.py). Resident hook ($5FDF, called from $40E9 in the vblank IRQ) calls $7FFC of the
  program in bank $68 when it carries 'YS' at $7FFA.
- The scenes use almost all of video memory and reload it shot by shot, so nothing is reserved: for every cue the engine
  scans the visible BAT rows (BAT size from ZP $4E, scroll from $2FD6/$2FD9) and the sprite table (base from ZP $4F/$50),
  picks 128-word pairs of cells that are all zero and not referred to, draws the cue's non-empty 32x16 sprites there
  (white text, black outline, sprite palette 15), shows it at its start frame, and clears the pairs back to zero after.
  A pair the scene writes over while shown is dropped at once.
- Our sprites take SAT entries 0..13 so they are drawn in front of the scene's own sprites; this is done after the scene's
  frame code (FRAME re-arms a jump over STZ $6F at $40ED every frame); the scene's entries there move to 63..50 and back.
- Each cue is prepared during the previous one (about 0.5 s of work, spread over frames, at most ~4500 instructions/frame).
- Code and cues sit in the FF-filled tails of the scene's loaded banks (load counts read from the game's own load calls):
  small stubs in bank $68, the engine in the largest tail (mapped at $C000 while it runs, cues at $A000), split over
  several banks where needed (scene 39). Shared variables: work RAM $3AC8-$3C27 (zero in every save state).
- tools/sim_subs2.py runs each scene's engine in the simulator with video memory from real save states (work/survey) and
  reads the text back from the sprite table; all 47 scenes pass (apart from repeated identical lines it can't tell apart).
- Seen in Geargrafx: scenes 1, 2, 18, 42, 47 from fresh boot / chapter jumps, text in front of the scene's sprites,
  no damage to the scene graphics.

## Build test_P (title logo, Pluto caption, timed countdown)
- tools/titlelogo.py: replaces the kanji title sprites (sector 568, VRAM $6000) with "SPACE BATTLESHIP / YAMATO" rendered in Lato Black Italic.
- tools/caption.py + tools/sprrle.py: the 冥王星ガミラス前線基地 caption (plane-RLE sprite block at sector 736+$BFB, metasprite at sector 672+$61D) is re-encoded as "Gamilas Forward Base, Pluto".
- tools/voice_en.py TIMED: the scene 1 countdown is split into one cue per number ("10..." to "0!"), timed from the measured voice onsets.
- Checked in Geargrafx from work/titleP.state: the logo, the caption, "Giant missile: begin launch countdown", and the countdown numbers showing one at a time.

## Engine v4 + intro/title work (test_W)
Clock: the game misses whole vsync IRQs while it streams voice from CD (CLK lost ~1.5-3%, 2 s+ by the
end of a scene). FRAME now watches System Card $22A3 (low byte of the next ADPCM-stream sector, +16 per
refill = 4.096 s of voice at the 16 kHz the clips were exported at) and moves CLK forward to the refill
mark (245.5 frames per refill, anchored at the first refill; steps not 16 or <180 frames apart re-anchor).
Measured: CLK +2011 per 2000 real frames (was +1938..1969).
Memory: never shows part of a cue. P3 pass 1 takes all-zero unreferenced pairs (from the end of the BAT,
BQ); pass 2 borrows unreferenced non-zero pairs, saving each to a 256-byte slot (leftover pages of the
scene banks, then work RAM $3D00-$3FFF; up to 16) and restoring it on release. No room at all: start over
(P0 drops a cue whose end has passed). CHECK dropping a sprite (scene took the pair) sets REDO: the showing
cue is re-prepared elsewhere. WATCH scans 4 visible BAT rows per frame for our pairs (showing + drawn next
cue); a hit (cut to a shot whose preloaded tiles we borrowed) gives every pair back at once and redraws.
P1 4 rows/frame, P3 8 tests/frame with early exit. BSS $3AC8-$3C5E.
Scene 39 (tiny scattered free space): engine split into up to 6 pieces over bank $69, $68, one far bank
and work RAM $3C60-$3FFF (copied there at START from up to 3 spaces); built without borrowing/WATCH.
Checks: sim_subs2 (all 47 scenes: every cue whole, VRAM restored) - only cues at t=0 are 15-27 frames late.
Script: back-to-back identical cues are merged; scene 43 lines 29-31 (Whisper repeats) blanked;
scene 16 lines 12-14 retimed (voice_en.RETIME). Number sequences split per spoken number (voice_en.TIMED):
scene 1 countdown, scene 2 engine output, scene 3 600..3000, scene 12 countdown, scene 47 steps.
New tools: introcredits.py (6 intro staff cards, 1-plane RLE blocks), intrologo.py (intro logo, 4-plane RLE
at $6CC27), titlecredit.py ('Translation by shadwolf-labs' on title BG row 28 via a title frame hook),
titlelogo.py boxes tightened (6 px gap). Two missed battle lines added as messages 276/277.
Not done: sector 10 'needs SUPER SYSTEM CARD' message (only shown with an old System Card).
WATCH CPU budget: rows scanned per frame by state (WROWS: PS0 4, P1 0, P2 4, P3 1, P4 2, P5 4, P6 4); a per
tile-region mask (HMASK) skips most map entries. Sim max 7300-11200 instructions/frame (scene 18 highest).
Variables now end at $3C67; scene 39's work-RAM code area is $3C70-$3FFF.
Current build: test_W (all 47 scenes pass sim_subs2; checked in Geargrafx: intro credits + logo, title
credit line + tight logo, scene 1 countdown in sync, scene 2 lines whole with a clean background).

## Voice sync on real hardware (test_AC / test_AF)
- The System Card streams each voice clip into the 64 KB ADPCM RAM. $22A4 goes 0 -> 1 the instant playback
  crosses a 32 KB half (refill requested; the buffer then holds exactly 16 sectors) and back to 0 when the
  refill has landed. $22A2/$22A3 = next sector to read. So at the 0 -> 1 edge the voice has played exactly
  (read - 16 - clip start) sectors x 15.344 frames: FRAME pulls CLK forward to that (exact, any drive speed).
  Fallback: when a refill lands, CLK >= (read - 32) x 15.344 (never ahead). Both are System Card 3.0 RAM,
  same on the JP and US cards. Same idea as Macross's CD sub-code sync, but for ADPCM.
- The clock can still lag between two syncs (about 4 s apart) when the game reads the CD with
  interrupts off: then neither the vblank nor the CPU timer runs, and even the System Card services the
  refill late. Measured: usually -1/-2 frames, worst -23 (0.4 s) for a few seconds after such a load.
  A CPU-timer clock was tried (work/subs_timer_experiment.py) and did not help for that reason; it also
  clashes with the game's timer sound driver ($5694 via $2204), so it was dropped.
- Cues show EARLY = 6 frames (0.1 s) ahead to offset the lag.
- Audit (test_AC, error in frames at ~16 s into each scene, - = subtitle late):
  1:-12 2:-2 3:-1 4:-11 5:-2 6:-1 7:-2 8:-1 9:-2 10:0 11:-2 12:-1 13:-17 14:-1 15:-1 16:-1 17:-16 18:-2
  19:-2 20:-2 21:-1 22:-2 23:-10 24:-1 25:-2 26:-1 27:-23 28:-1 29:-2 30:-1 31:-2 32:-1 33:-11 34:-18
  35:-1 36:-23 37:-2 38:-2 39:-1 40:-11 41:-1 42:-1 43:-2 44:-1 45:-2 46:-1 47:-2
- Save states carry a CRC of the boot program; a build that changes the resident code needs new states.
- work/scene25_listen_AF.state: scene 25 at ~29.3 s (US card), for the repeated-line check.

## test_AG
- Repeated lines are no longer merged: the same line spoken again (usually one character repeating
  another's order) shows twice, with a blank between (24 frames since test_AH; the first keeps at least 30 frames, else the second starts later). Consecutive identical cues are listed by
  the snippet in the chat of 2026-11-20 (scenes 3, 4, 7, 15, 16, 24, 25, 30, 31, 34, 35, 40, 42).
- CHECK now also catches a scene wiping our cells to zero (scene 25 at 30 s clears VRAM on a cut):
  one showing sprite per frame has its glyph plane read back; all zero -> REDO (drawn again).
- Split engines: if bank $69 has too little room, a 2nd try puts only the jump table there (scene 42).
- work/scene25_listen_AG.state: scene 25 at ~29.3 s.

## Builds AH–AW (Nov 21) — subtitle damage/lag fixes
- Current build: test_AW. Sim (all 47 scenes): bad 0, max ~12k instr/frame.
- Exact voice sync on the $22A4 half-buffer edge (may pull clock back) + forward-only landing sync (read-32).
- Repeated lines by two speakers: 24-frame (0.4 s) gap. "It's not moving!" / "Quiet!" split in voice_en.py TIMED.
- Damage check (CHECK) runs in POST, after the scene's own frame code. Heavy frame ($78 changed since FRAME, or IRQ1 pending)
  -> full glyph-plane check of every shown/prepared cue; otherwise quick row checks + one sprite per frame rotation.
- Reverted experiments: timer clock (AD), PRE/HIDE (AO–AT, SAT DMA race -> invisible subs), SATB entry-0 heavy test
  (AQ–AU, fired every frame), show-time full check (AV, 38k instr spikes).
- Review states (AW, paused a few seconds before each repeated line): work/review_03a, 03c, 04, 07, 15, 24, 25, 30, 31, 34, 40.state

## Cutscene jump states (work/jump/sceneNN.state)
Made by tools/make_jumps.py from work/jump_e009.state (paused at the BIOS CD_READ, $E009, during
CONTINUE). The read request (ZP $F8-$FF and the game's copy at $264E-$2658: count, bank $68, sector
hi/mid/lo, mode 6) is redirected to the scene's program sector; the count comes from the game's own
load requests on the disc (LDA #n / STA $264E ... LDA #hi STA $2655 / LDA #lo STA $2657).
The scene loads from whatever disc is in the emulator, so the states work with every build.
Scenes that run straight into the next one keep going (5->6, 7->8, ...).

## Transcribing untranscribed voice (planned; user allowed package installs on 2026-11-22)
script/voice_ja.json came from an ASR pass that failed in places: scene 16 lines 1-3 lump several speakers,
scene 16 after ~54 s and scene 18 after ~39 s are untranscribed (scene 18 lines 5-9 are hallucinated repeats).
Plan: pip install faster-whisper (needs pypi + huggingface.co on the allowlist), run model large-v3 (or medium)
on voice_clips/sceneNN_*.mp3 with word timestamps, language ja; check against work/vad.py speech segments.
Helpers: work/vad.py (speech segments of a clip), work/align.py (frame of clip t=0 in a recording),
work/cutlist.py (cuts/blacks in clip seconds), work/timeline.py (subtitle runs/cuts/sound from a recording),
work/lag.py (picture lag vs the JP recording).

## Jump states and the disc CRC
Geargrafx stores the media CRC in a state (LE at offset 1 and near the end) and refuses it on another CRC.
The resident hook change (test_EV) changed the CRC to 312A342C: tools/fixcrc.py <CRC> work/jump/*.state.

## Speech-to-text (works without pypi/huggingface)
GitHub release downloads are allowed: k2-fsa/sherpa-onnx v1.12.20 sherpa-onnx-v1.12.20-linux-x64-static.tar.bz2 and
asr-models/sherpa-onnx-whisper-turbo.tar.bz2. Run bin/sherpa-onnx-offline --whisper-encoder/decoder/tokens
--whisper-language=ja on 16 kHz mono windows; windows of 5-15 s around the speech work far better than short VAD cuts.

## Background-tile RLE (tools/mapcaption.py)
Game routine $4AD5 -> $4B7D: 4 passes (plane 0 = low bytes of tile words 0-7, 1 = high 0-7, 2 = low 8-15, 3 = high
8-15), each 256 tiles x 8 bytes; control c<$80 = c literal bytes, c>=$80 = next byte (c&$7F) times. Used for the
scene 23 galaxy map; bgencode() packs optimally (DP) - matches the original sizes exactly.

## CD-audio subtitles (test_HE)
subs.py CDDA mode: CALL_VEC $E012 (START wraps the program's CD_PLAY), no ADPCM sync; CDDA_PROGS track->program
(7: 33358, 8: 32832 plays track 8), CDDA_OFS (CD_PLAY return vs audio start, s), CDDA_LOSS (vblanks lost at
video-memory loads, by track time). Survey a scene: states every 30 frames from CLK 0 -> tools/safesurvey.py tNN trackNN 0 30.

## Save data / progress (for testing late-game screens)
- BRAM file "01ﾔﾏﾄ!!!!!!!", 2 data bytes. Progress is the 2nd byte (read into $3684 by the boot program at $820C,
  BM_READ offset 1, length 1). It is 0..16: each chapter-end program writes +1 (16 = game finished).
- BRAM checksum = -(sum of name bytes + data bytes). Progress 16: data 00 10, checksum 41 FC.
- In Geargrafx: BRAM area 10, entry at $10: "12 00 41 FC" + name + "00 10".
- Continue loads the chapter for the progress value directly (table at $851E in title program 540); there is no list.
- Title program = sector 540 (holds the chapter title strings at $60B9, 32 bytes apart). Each chapter-end
  program (e.g. 2592, 33841) contains its own copy of the title screen and the BGM/movie menu strings.
- BGM/movie menu = the bridge's Analyzer command (cursor $2805 = 8, button I -> bank $1E $8000 of each chapter
  program). Seen in test_HW, entered normally: two monitors, 2 rows x 8 letters each; all values checked
  (work/jump/ch2_bgm_menu_HW.state, ch2_bridge_free_HW.state - both reached via a forced chapter jump).
- Chapter title list: unused by the game. The 9 strings exist only in title program 540 ($60B9, 32 bytes apart);
  nothing in that program (sectors 540-659) points at them, and the code beside them (handler $61DA, text
  printer $61FE) is never installed or called. Leftover from development; our English is in place anyway.
- work/jump/title_cleared.state: main title, progress 16. work/jump/title_ch1end.state: chapter-1-end title copy.

## Cockpit monitor labels are GRAPHICS (not in the script) - found 2026-11-23
- Fighter panel (第1/2/3編隊, 発進命令/帰艦命令/目標変更): BG tiles loaded by the $4510 command list in each
  chapter program: "04 0F" (map bank +$0F) then "01 00 70 5B A1 04 00" = tile RLE to VRAM $7000, 256 tiles, from
  bank +$0F $A15B. Identical data in all 15 gameplay programs (5532, 8101, 8760, 12088, 12747, 14509, 16563, 17222,
  21950, 23460, 24215, 24970, 29329, 30084, 33841).
- Tile RLE = resident $4AD5 (list command 1): four byte-plane passes (lo w0-7, hi w0-7, lo w8-15, hi w8-15),
  8 bytes per tile per pass, same run/literal codes as sprrle. tools/tilerle.py decodes/encodes (verified against VRAM).
- Still to locate: radar monitor words (高速艇 ...), energy monitor (充填停止 ...), and the kanji the user saw on the
  first Yamato hit. Test states: work/jump/ch2_fighter_panel.state, ch2_bridge_free_HW.state (from a forced jump).

### Damage-control monitor (cockpit.damage)
Set at program offset $19043 (op 2 vram $7000 src $B043, bank +$0C; Chapter 1 program 2584 maps it differently but same offset). No slack after the set: must stay <= 1264 bytes. Kanji cells 8-14 (colour 1). Lists (count 2/3/3, attr $8A/$8B) found by pattern; English uses 32x16 + 16x16 sprites, narrow caps for DAMAGED/REPAIRING, caps drawn at cell rows 0-8 and lists moved down 4 to save bytes. Bank +$0D has 1698 bytes of FF at $D95E in most programs (only 487 in 14509) if more room is ever needed.

## VDC register shadow $4A (test_JT)
The resident IRQ exit ($40F8: LDA $4A / STA $0000) re-selects the VDC register the game last selected. Code that does
ST0 without updating $4A can have an interrupt between ST0 and its data bytes turn them into writes to another
register (scene 38: VRAM garbage). The subtitle engine's ST0s now set $4A first; FRAME/POST restore the game's value.

## Intro logo fold-in (test_KH)
- tools/introfold.py (run after intrologo.py): the logo over the ship in the attract intro swings up from flat in
  6 pre-drawn sprite frames (sprite RLE blocks at disc $6B877/$6BDE0/$6C2E9/$6C72F -> VRAM $3000-$6FFF, unpacked by
  scene code at bank $68 $69C3-$6A62). They were still the Japanese logo. Each frame row is one row of the full logo
  (ROWS table measured on the Japanese frames); we redraw them from the English logo and re-pack in place (all smaller).
  Cells $6000/$6040/$6400/$6440/$6800 in that range are the star sprites and are kept.
