# Cinematic review log

Status: ALL 47 voiced scenes and the CD-audio tracks reviewed and approved. Released as v1.0 (build test_KK, 2026-11-26).

Naming: "scene N" = the Nth voiced clip, in the order the game plays them (01-47). One cinematic on screen can
run through several scenes back to back; those are grouped below as we find them.
CD-audio voice tracks 5, 6, 7, 8, 9 (intro narration, prologue, ending): subtitled (tools/cdda_en.py, players per
program, timed from the track start); the two held-back Whisper lines (track 7 ~0:44, track 8 ~1:06) were
checked by ear and resolved (see the track 7 / track 8 entries below).
No theme-song lyric subtitles or title card (decided).

Cinematic groups found so far: scenes 03+04 (count, "Quiet!", "We did it!", "Let's go!", then "Prepare to launch/fire").

| Scene | Clip | Status | Notes |
|---|---|---|---|
| 01 | scene01_s00804 | APPROVED (test_BU) | 2nd "But, Leader" removed; "Struggle as they may" reworded; countdown moved 2 s earlier; "flustered" and "Don't panic" end at the cut |
| 02 | scene02_s01253 | APPROVED (test_BU) | Okita line damaged by his shot -> cells marked taken; redraw rule split (cut vs mid-shot) |
| 03 | scene03_s01641 | APPROVED (with 04), test_BJ | count retimed, "2900" ends at the cut, "Oh! We did it!" merged, 2nd "Yeah!" fixed, "Quiet!" earlier, "Yeah!" added, colour/sprite-layer/mouth-box fixes |
| 04 | scene04_s02073 | APPROVED (with 03), test_BJ | lines shown earlier by measured clock lag; fake end "Lift off!" removed |
| 05 | scene05_s03152 | APPROVED (Nov 21-22 viewings; 1-6 re-confirmed on test_IN) |  |
| 06 | scene06_s04072 | APPROVED (Nov 21-22 viewings; 1-6 re-confirmed on test_IN) |  |
| 07 | scene07_s04548 | APPROVED (Nov 21-22 viewings; 1-6 re-confirmed on test_IN) |  |
| 08 | scene08_s05166 | APPROVED (Nov 21-22 viewings; 1-6 re-confirmed on test_IN) |  |
| 09 | scene09_s06231 | APPROVED (Nov 21-22 viewings; 1-6 re-confirmed on test_IN) |  |
| 10 | scene10_s06589 | APPROVED (test_ED) |  |
| 11 | scene11_s07103 | APPROVED (test_ED) |  |
| 12 | scene12_s07461 | APPROVED (test_ER) |  |
| 13 | scene13_s07752 | APPROVED (test_ER) |  |
| 14 | scene14_s09555 | APPROVED (test_ER) |  |
| 15 | scene15_s10117 | APPROVED (test_FL) |  |
| 16 | scene16_s10546 | APPROVED (test_FL) |  |
| 17 | scene17_s10988 | APPROVED (test_FL) |  |
| 18 | scene18_s11363 | APPROVED (test_FL) |  |
| 19 | scene19_s11772 | APPROVED (test_FN) |  |
| 20 | scene20_s13534 | APPROVED (test_FN) |  |
| 21 | scene21_s14044 | APPROVED (test_FN) |  |
| 22 | scene22_s14396 | APPROVED (test_FU) |  |
| 23 | scene23_s15304 | APPROVED (test_FU) |  |
| 24 | scene24_s15731 | APPROVED (test_FU) |  |
| 25 | scene25_s16026 | APPROVED (test_FU) |  |
| 26 | scene26_s16361 | APPROVED (test_FY) |  |
| 27 | scene27_s18099 | APPROVED (test_FY) |  |
| 28 | scene28_s18345 | APPROVED (test_FY) |  |
| 29 | scene29_s18893 | APPROVED (test_FY) |  |
| 30 | scene30_s19349 | APPROVED (test_FY) |  |
| 31 | scene31_s19854 | APPROVED (test_FZ) |  |
| 32 | scene32_s20147 | APPROVED (test_FZ) |  |
| 33 | scene33_s20436 | APPROVED (test_GB) |  |
| 34 | scene34_s20656 | APPROVED (test_GB) |  |
| 35 | scene35_s21013 | APPROVED (test_GQ) |  |
| 36 | scene36_s21490 | APPROVED (test_GQ) |  |
| 37 | scene37_s25861 | APPROVED (test_GQ) |  |
| 38 | scene38_s26107 | APPROVED (test_GQ) |  |
| 39 | scene39_s26827 | APPROVED (test_GQ) |  |
| 40 | scene40_s27305 | APPROVED (test_GT / test_GV) |  |
| 41 | scene41_s27696 | APPROVED (test_GT / test_GV) |  |
| 42 | scene42_s28070 | APPROVED (test_GX) |  |
| 43 | scene43_s28671 | APPROVED (test_GX) |  |
| 44 | scene44_s31065 | APPROVED (test_HA) |  |
| 45 | scene45_s31495 | APPROVED (test_HA) |  |
| 46 | scene46_s31929 | APPROVED (test_HA) |  |
| 47 | scene47_s32273 | APPROVED (test_HB) |  |

## test_BO (Nov 21)
- Survey build (SUBSURVEY=1, test_SV / test_S9 for scene 39) logged, per scene, every 16x16 cell the visible
  screen shows as a blank tile (all zero, BAT tile & 2 == 0, seen in a whole 1-row-per-frame pass over the
  visible window from the scroll at $2FD6/$2FD9). Results: work/blankmask/sceneNN.txt (64 REF bytes).
- Engine: START (and the REF reset) marks those cells used (MSKAPP; list after the stub in bank $68), so
  cues never draw where a later shot expects blank tiles (the "corruption by Tokugawa's leg").
- WATCH only maps borrowed pairs (scene graphics saved away); it used to drop a cue whenever the hidden
  half of the BAT pointed at our cells (Okita's "Wave-Motion Engine" line flashing and vanishing).
- Scene 39 (no room) has no blank-cell list.
- Checked in Geargrafx: scene 2 Okita lines show on time and stay. Sim not run (too slow here).

## test_BR (Nov 21)
- test_BO froze scene 2 after "Energy 120%" (black screen, game stuck): the blank-cell list was stored in bank $68
  after the stub. Moved to the end of the roomiest cue space (MSKAPP maps its bank). No freeze in BQ/BR.
- Tokugawa seat shot corruption: the cut loads the new shot after the cue's pairs were picked; WATCH maps all our
  pairs again, but scans only the 33 visible columns (scroll $2FD6) and ignores plane-2/3 tiles. P4 re-checks a
  free pair is still zero before drawing it (not in LITE). Verified clean frame by frame.
- Scene 2: "Tokugawa, give it all you've got." (was "inject all you can"), ends at the cut (RETIME (2,11)).
- All 47 scenes build (scene 39 LITE, with its list).

## test_BU (Nov 21)
- Okita's beard during "The Wave-Motion Engine...": the talking-mouth sprite's pattern block held our (once blank)
  pairs. POST (SCHK, not LITE): a scene sprite whose 8-cell block holds a showing pair is hidden (those cells were
  blank in the game) and the block is never used again; one holding a pair being drawn restarts that cue.
- Scene 2 line 16 split at the measured pause: "Energy 120%." 51.94-53.70, "Shima, start the auxiliary engine."
  55.80-57.30 (TIMED). Regenerate script/voice_subs.json with tools/write_en_srt.py after editing voice_en.py.

## test_BV (Nov 21)
- Scenes 01-02 APPROVED by the user on test_BU ("huge improvement"; tiny nitpicks let go: faint flicker near
  Tokugawa's leg). Timing tweaks in BV: (2,8) "Captain, if we dawdle..." from 20.70; (2,17) "Yes, sir." 57.55-59.25.
- Next: scene 05.

## test_CB (Nov 21)
- Tokugawa seat-shot corruption (scene 2), traced with a VRAM breakpoint: our engine *borrowed* pairs holding the
  Tokugawa shot's preloaded tiles (used-but-unreferenced) for Okita's next line; the cut showed our letters there
  until WATCH gave them back. Now P3, before borrowing, clears REF back to the blank-cell list and looks for
  all-zero pairs once more (TRY, once per cue). Verified clean frame by frame (3-frame steps).
- Also: CUTCHK (16-word BAT signature, no scroll) -> full WATCH pass + 24-frame HOLD of preparation after a cut;
  ZAPOLD at START clears pairs the previous scene left; FRAME's ON check restored (lost in the survey edit).
- WBASE now $3C55 (BSS grew: WCOL, SIG, HOLD, K2, TRY).

## test_CC .. test_CN (Nov 21)
- User on CB: scenes 1-2 worse (late/short Wave-Motion line, flashes on Kodai/Tokugawa lines, missing
  "Message from Earth Command", character flicker on "Tell them to wait", Energy/Shima timing). CB's TRY/CUTCHK/
  HOLD pass removed (CC); CC's full-height BAT scan left no room during Tokugawa's shot (prep restarted until the cut).
- New: per-cue SAFE PAIRS from the ORIGINAL disc. tools/safesurvey.py reads save states of the JP disc taken
  every 90 frames through a scene (work/survey/u02_NNN.state, state 0 = scene clock -1.35 s) and writes
  work/safepairs/sceneNN.json (refs per state over every scroll position the scene uses, changes between states,
  blank pairs, screen width). subs.py: each cue entry carries a list (count + pairs, max 32) of pairs the
  scene neither shows nor loads into during the cue's window (load spans fill blank gaps up to 32 pairs; if too
  few for the cue, pairs a load only overwrites are added - a black-screen load then wipes the line and CHECK
  redraws it). The engine sets REF to "all used" except the list at P0. Scenes without a survey: old method.
- Engine fixes found on the way: WATCH set the VRAM read address high byte first (VDC reads on the high byte
  write) -> it read stale addresses and dropped lines for nothing (likely the flashes). WATCH and P1 scan only the
  columns on screen (survey width). A WATCH hit must repeat on the next pass (a cut changes the two scrolls a
  frame apart). SCHK compares the sprite's own pairs, not a 4-pair block (it hid character sprites).
- Cue data must stay in one bank for scene 2: with 48-pair lists it spilled into bank $7F's tail and the game
  hung at the 9.7 s black screen (test_CI). SAFE_MAX = 32.
- test_CN scene 2 run with drop breakpoints: no WATCH/SCHK/NDROP hits; drops only at the three black-screen loads
  (9.7 s Wait!, 25.4 s Is that all right?, 57.7 s Yes, sir.), redrawn after. Only scene 2 has a survey so far.
- Next: user watches 1-2 on test_CN; if good, survey scenes 1, 3, 4 (and on) the same way.

## test_CR (Nov 21)
- STATE WARNING: work/review_01start.state (Episode 1 card) already holds scene 1's cue data in RAM, so scene 1
  played from it shows the build that made the state, not the loaded disc. Use work/newgame_start.state (made by
  booting test_CR and pressing START; scene 1 loads from the disc after it). Rebuild it by booting if the
  resident patch changes. Scene 2 onwards load from the disc either way.
- Scene 1: "Do it!" ends 29.68 (was back on the next shot after the cut to black at ~CLK 1786);
  line 13+14 merged as "Thank you, Leader Dessler." 30.26-32.28 (Star Blazers wording; 14 was 「ですが、総統」).
- Name: Dessler everywhere (cdda_en "Desler Cannon" fixed).

## test_CS (Nov 21)
- Black-screen loads rewrite even "safe" pairs (same tile data back, so the survey cannot see it): a line can't
  survive one; time lines around them instead. Scene 2: "Yes, sir." (2,17) now 57.95 (after the 57.7 black; the
  voice's "hai" is at ~57.95); "Engine output 100..." 61.90 (after the black at ~61.7, CLK 3690-3705).
- Engine: a dropped line is redrawn whenever 40+ frames are left (was: 120 after a shot change), and if the next
  line is already prepared it is given back (NDROP) and prepared again after - before, "Yes, sir." stayed down.
- Verified on screen: Yes sir at CLK 3471 right after the black; Engine output 100 at 3710 after the black (no
  flash); 200 at 3803, 300 at 3869 (voice beats measured at 63.55 / 64.6 s).

## test_CU (Nov 21)
- Scene 3 end, shots (CLK): Kodai ~3800-3849 | black | Shima 3863-~3970 | black | Tokugawa ~3986-4108 | black | Okita.
  "Oh! We did it!" 63.36-64.10 (Kodai only); "It's moving!!" 65.30-66.15 (Shima); line 6 was a Whisper repeat
  of 動いたぞ - user's WhisperWeb pass: アドウオンエッジにしと = 波動エンジンにシフト -> "Wave-Motion Engine started!" (user: Star Blazers wording; was "Switching to the
  Wave-Motion Engine!" 67.00-68.30 (Tokugawa). Clips: voice_clips/CHECK_scene03_its_moving(_slow).mp3.

## test_CV / test_CW (Nov 21)
- Scene 3 line 6 wording: "Wave-Motion Engine started!" (Star Blazers; user).
- Scene 4: "Yamato, launch!" (4,6) 16.55-17.68 (was 16.26 with LAG 9 -> showed on the back-view shot just before
  the cut to black at CLK ~965-968, then again on Okita's close-up). Verified: nothing at 965, shows at 1000.

## Scene 05 review start (Nov 21)
- work/review_05start.state = Episode 2 card, made by booting test_CW, CONTINUE, break at $E009 and writing
  ZP $F8 = 73 00 68 00 00 0B C8 06 and $264E = 73 00 00 68 00 00 00 0B 00 C8 (sector 3016). Scene 5's cues are
  already in RAM at the card, so it only tests test_CW: for a new build, jump again from a fresh boot.
- Disk cleanup: old test_* builds and _to_delete removed (only test_CW kept).

## test_DD (scenes 5-6)
- Scene 6 radar (Yuki's console): letters/garbage flashed on the radar for single frames. Cause: subtitle lines waiting to be shown were drawn into video memory the radar blips use when they flash on. Scene 6 no longer borrows any in-use video memory (tools/subs.py NOBORROW). Checked every distinct frame of the radar sequence (recording + contact sheets): clean.
- "Unidentified object, strong radar contact! Switch video panel!" was paged with "panel!" alone on a third row; now two timed lines split at the pause in the audio (56.32-59.00 / 59.40-60.70).
- All scene 6 lines checked present in the recording.

## test_DE / test_DF (scene 6, user review)
- Removed "Yes, sir." over the Gamilas ship shot (no voice there; the transcript's "はい" was music/effects).
- "But we can't simply rely on the Leader's kind words." -> "We can't simply rely on the Leader's kind words."

## test_DG (scene 7, user review)
- Cutscene jump states added: work/jump/sceneNN.state (tools/make_jumps.py, see NOTES.md).
- "My life is in your hands." ended at 21.08 s, past the cut to black, so it came back for a moment after the black: now ends 20.75 s.
- "Switch on!" (29.16-33.38 s) hung over the cut to Kodai: now ends 31.60 s, gone before the cut.
- Removed the last three "Switch on!" lines (79 s, 95 s, 124 s): the transcriber heard them in the music.
  The 79 s one was on screen across a black load, which froze the game (black screen, PC looping at $4103) -
  the same freeze as the old scene 5 one. Scene 7 now plays through the warp into scene 8.

## test_DL (scenes 8-9, user review)
- Scene 8: "But if they can't even do that, how do they think they'll reach Iscandar?" was 3 rows, so it was
  paged and its first page came back after the cut to black. Now two lines split at the black:
  "But if they can't even do that," / "how do they think they'll reach Iscandar?".
- Scene 8: "The small warp test..." now starts 71.75 s (narration starts there; was 72.80).
- Scene 8: last line "Hurry, Yamato! / Only 362 days left." (the picture's own caption reads "362 days until
  Earth's destruction"); shown at the TOP of the screen so it clears that caption, until the fade (91.75 s).
  ("There are only 362 days left." did not fit: the second row lost its end.)
- Scene 9: "But a Gamilas forward base..." now starts 40.55 s ("ところが" - the transcript started after it).
- Scene 9: the ground on the first shot and the explosion shot are game SPRITES; the hardware shows only 16
  sprite cells per scanline, so our subtitle sprites made the ground vanish on the text rows (blue bands).
  New engine feature: a line marked '^' in voice_en.py is drawn at the top of the screen (subs.py Y_TOP);
  '_' in a line sets its line break by hand. Scene 9 lines 1 and 6 use '^'.
- New check tools: tools/vcompare.py (frame-by-frame against the original disc, flags graphics our
  subtitles disturb), tools/shotlag.py, tools/subtrack.py, tools/bandsheet.py, work/jump_jp/ (jump states
  for the original disc).

## test_DM - subtitles stay in the normal place (user: no lines at the top of the screen)
- The '^' (top of screen) marks were removed again; the engine keeps the feature, unused.

## TO REVIEW LATER
- Scene 9, first shot (Yamato on the rocks) and the explosion shot near the end: the ground/explosions are
  game sprites that already fill the 16-cells-per-scanline limit, so on the subtitle rows most of them drop
  out (blue bands across the width). Left as is for now (user); options discussed: full-width black bar
  behind the text on such shots, or accept it. Decide if more scenes turn out to have this.
- Compare scenes 1-8 against the original disc with tools/vcompare.py (with the scenes 1-4 recheck,
  once the subtitle engine has settled).

## test_DU - black box behind lines over the "N days left" captions (user)
- New engine feature: a line marked '#' in voice_en.py is drawn on an opaque black box as wide as the
  subtitle area (both rows), so the game's own caption under it is hidden. Box units use a blank filler
  letter ('{', past the font) so every column is drawn; letters are white on black.
- PCHK ("scene wiped our cells") now looks at the outline plane instead of the letter plane (a box cell can
  have no letters). Reading both planes made the frame handler slower and scene 17 froze on a load -
  so extra work in the frame handler can stall CD loads; keep it lean.
- The original's caption "地球(の)滅亡まであと N日" appears at the end of scenes 8 (362), 13 (361),
  17 (356) and 26 (253). Lines over it now use the box, and the last line of each is held until the fade
  so the caption is never seen alone: scene 8 to 91.88 s, 13 "361 days to go." to 94.70 s, 17 lines 5-8
  joined with no gaps and the last to 60.20 s, 26 lines 4-5 joined and the last to 50.05 s.
  Checked on recordings: box steady, caption hidden, line gone at the black, next episode plays.

## test_DY - "days left" endings (user wording) and the full search for the caption
- Scene 13: lines 12-13 -> one line "Hurry, Yamato! / Only 361 days left." (79.14-94.70 s, box).
- Scene 26: lines 4-5 -> one line "Hurry, Yamato! / Only 253 days left." (41.44-50.05 s, box).
- Searched the original disc for the caption (tools/capscan.py: template of its first two glyphs) in every
  episode ending and every scene from 27 to 47: found only in scene 22 ("338 days", no voice for it).
  Scene 22: "Until that day." now on the box (the caption comes up with it) and a new box line
  "Hurry, Yamato! / Only 338 days left." 25.10-27.00 s, to the fade.
- So the caption is in scenes 8, 13, 17, 22 and 26 only. All checked on recordings.
- Then searched every remaining scene (1-3, 5-7, 9-12, 14-16, 18, 20-21, 23-25): none. All 47 scenes searched.

## test_DZ
- Scene 17: last two lines -> one line "Hurry, Yamato! / Only 356 days left." (49.86-60.20 s, box), matching 8/13/22/26 (user).

## test_EA (scene 9, user review)
- Narration 2 started 11.55 s (transcript said 14.38) and ran over the cut: now three timed parts, "With an energy conduit broken, the crippled Yamato" (11.55-15.90, ends at the cut), "was caught by Jupiter's gravity and dragged" (16.10-18.75, new shot), "into a dense sea of methane." (19.40-22.00).
- Narration 3 ("Just as it seemed...") starts 23.65 s (was 25.06), ends 33.10.

## Plan (user)
- Frame-by-frame comparisons against the original disc (tools/vcompare.py): only when the user says to run them overnight. Viewings go straight to the user.

## test_EB / test_EC (viewing 2 notes, scenes 10-11)
- Scene 10 "Wait, isn't the gun too dangerous...": Shima's body vanished while the line showed. Cause: the line was
  prepared before he walked in, in blank video memory his sprites ($7000-$77FF, $7C00-$7DFF) use later; the check
  that hides a game sprite holding our letters then hid him. Fix: new RESERVE table in tools/subs.py (merged into
  the scene's blank-cell list), scene10 reserves $7000-$7DFF. Verified on recording: body stays whole.
  Same symptom elsewhere (a character's parts disappearing under a line) -> add a RESERVE entry for that scene.
- Scene 10 "Still, Captain... Sanada, let's give it a try." split at the black: 45.15-46.15 / 46.45-48.24.
- Scene 10 "Every test the Yamato needs must be done now, while we can." -> "...must be done while we can."
  (was 3 pages; the last, "can.", ran onto the next shot).
- Scene 11 "Gun chamber pressure rising." ends 28.20 (was running past the black into the next shot).
- Scene 11 the "ni" after "Pressure... zero." (JA "2位" at the start of the next line): "...two. Final safety released."
  Shows when the new shot is up; it can't start sooner because "Pressure... zero." holds until the black.
- test_ED: "...two." removed again on the user's call (unclear "ni" left unsubtitled): "Final safety released."

## Scenes 10-11 APPROVED by the user on test_ED ("those scenes look great!"). Next: viewing 3, scenes 12-13-14.

## test_EO (viewing 3 notes, scene 13) - engine changes
Cause of the scene 13 flicker/lag: our POST overran the frame in the Yamato slow shot. The game then skipped
vblanks, CHECK saw "a vblank came during the frame" and checked every piece in full (more than a frame by itself),
which overran again - a loop. The picture fell up to 6.4 s behind the voice (JP slow shot 648 frames; ours 1030),
the sprite table was sent to the screen half-built (subtitle on every other frame, pieces missing), and lines
spilled over cuts. Measured against the JP disc (work/rec_s13_JP.avi, tools/shotlag.py): now within 3 frames.
- tools/subs.py SLOW = {'scene13'}: no CHECK escalation; quick check every other frame; one full piece check every
  4th frame; prepared-line check every 4th frame; no SCHK in the sprite move; clock counts the game's vblank
  counter $78 (catches up skipped vblanks); SATB DMA one-shot, asked for in SPOST after our sprites are in.
  Stub slot +18 bytes for SLOW scenes.
- NOBORROW += scene13 (garbage blocks above the ship were borrowed cells shown by a game sprite).
- ALL scenes (latent bug, found as a scene 14 hang): START now copies its work-RAM code BEFORE ZAPOLD (ZAPOLD ran
  the previous scene's leftover work-RAM code, overwrote the stacked AD_CPLAY result, the game retried the voice
  forever). START's variable clear now stops at WBASE (it used to clear into the work-RAM code area).
  -> worth a recheck of scenes that run part of the engine from work RAM when the overnight comparison is run.
- Script: "But we've learned that misused, / it becomes a terrible weapon of destruction." split (53.255-55.20 /
  55.30-57.24); "...given only one year." 68.14-70.15; ending now two box lines: "Only 361 days remain until /
  the day of mankind's end." (79.14-84.55) and "Hurry, Yamato! / Only 361 days left." (84.67-87.15, fade ~87.3 s;
  the game itself cuts the narrator's second "361 days" short at the fade).
- Open: scenes 17 and 26 endings have the same structure (narration line + repeat, one box line) - ask the user.
- Other scenes may have slow shots too: the overnight comparison (when asked) will show picture lag; add to SLOW.

## test_EP (viewing 3, second pass)
- Scene 13 "...given only one year." held to 71.95 (until the next line).
- Scene 13 box "Hurry, Yamato! / Only 361 days left." to 87.45: holds to the fade (5448; fade 5451), covers the
  picture's caption. Scene 14 starts fine.
- Scene 14 "But if the Yamato doesn't take the bait and charge in..." 87.95-90.76: the voice starts after the black;
  it now shows once, after the black (~0.8 s after he starts: the shot change wipes the prepared line).
- Scenes 17 and 26 endings (user: yes, like scene 13): 17 "#Only 356 days remain until_mankind's end." 49.86-55.40,
  "#Hurry, Yamato!_Only 356 days left." 55.50-60.20; 26 "#Only 253 days remain until_the day of mankind's end."
  41.44-46.80, "#Hurry, Yamato!_Only 253 days left." 46.90-50.05. Not yet viewed/recorded.

## test_EQ
- Scene 14 "But if the Yamato doesn't take the bait...": was ~0.8 s late after the black. Cause: the line was
  prepared before the black in pairs $D2-$DF; the next shot's load writes the block $C0-$DF (zeros in its gaps
  too), so CHECK dropped the line the moment it showed and it was prepared again after the load. Fix: RESERVE
  scene14 $6000-$6FFF (found by comparing JP states before/after the black: work/jp14_preblack.state,
  work/jp14_after.state; VRAM sits raw in a state file, found by pattern). Now shows 2 frames after the shot
  comes up, with the voice. Every other scene-14 line unchanged (compared on recordings). A wider reservation
  ($1000-$2FFF too) made "We can't stand by..." 25 frames late: keep reservations tight.
  Method for the same symptom elsewhere: find the pairs the load writes, RESERVE that block for the scene.

## test_ER (scene 14)
- "But if the Yamato won't take_the bait and charge in..." (was 3 rows: "in..." paged alone and was cut short by
  "Don't worry."), held to the black: 87.95-90.92.
- "Don't worry." 91.35-92.10: after the black, with the voice (it had started before the black).
- "We'll rain giant missiles_and make them obey." (was 3 rows: "wish." would page alone).

## Scenes 12-14 APPROVED by the user on test_ER ("Perfect"). Next: viewing 4, scenes 15-16-17-18.

## Viewing 4 fixes (scenes 15-18) - builds test_EV .. test_EY
- Scene 15: Gamilas "Fire!" repeat and line 11 removed; Yuki's line, "We're hit!", "surface" and the rocket anchor retimed (EV).
- Scene 16: "Aaaah!" (no voice) and the late "Reflector satellite computer / select / Target the Yamato" lines removed;
  the lumped opening line split by voice: "What a weapon... A terrifying enemy." (18.54) / "Kodai, if we stop here,_won't we
  be sitting ducks?" (20.28, ends before the cut at 22.24) / "Don't worry. We've circled_around behind their base" (23.33) (EY).
- Scene 17: "Struck directly..." and "She splashed down..." split and retimed; box lines retimed; beam corruption fixed:
  the Reflex Gun beam flips between two frame banks ($5000-$7FFF) and our line was drawn in the idle bank, so the
  sprite check hid half the beam. RESERVE scene17 $5000-$7FFF (verified on rec_s15_EW: beam whole under the line).
- Scene 18: opening narration split in three; "But the Gamilas..." split; "to destroy..." now 17.95 and "an assault
  team..." 28.30, both after their blacks (verified EW); "However..." removed.
- Still to do: untranscribed dialogue in scene 16 (10.9-17.8 s, after ~54 s) and scene 18 (39.5-68 s) -> Whisper.
- Verified test_EY (rec_s16_EY): the three scene 16 opening lines show on two rows each, Kodai line ends before the cut.

## test_EZ - Whisper transcription of the gaps in scenes 16 and 18
- Speech-to-text: sherpa-onnx (static Linux build) + Whisper large-v3-turbo int8, both downloaded from the sherpa-onnx
  GitHub releases into Claude's cloud workspace (pip/huggingface still blocked); voice clips staged there and cut by VAD.
- Scene 16: new "Damn! I thought we were done for." (Shima, 10.85, before the cut at 12.91). "What a weapon..." moved to
  Kodai's own close-up (14.45-16.50; it had been shown on the next shot); "Kodai, if we stop here..." from 17.60 (Yuki,
  after the black). New Gamilas "Fire!" (66.10-66.75, his mouth moves, before the black). Nothing else after 54 s is
  speech (music / effects / screams).
- Scene 18: new "Oxygen generator damaged!" / "Aihara, contact Kodai!" (Okita shot), "Destroy that base within eight
  hours, or else we..." (Okita), "Leader, the Yamato says her oxygen generator's been hit!" and "If the Reflex Gun's not
  gone in 8 hours, she'll attack!" (pilot). Kodai's "What?!" (69.6) is spoken after the cut, into the black: left out.
- Verified on rec_s16_EZ / rec_s18_EZ: every new line shows on two rows at most, on its speaker's shot, cleared before
  each black.

## test_FA
- Scene 18 pilot line reworded (user wanted the desperation): "If we fail in 8 hours,_she'll go down fighting!" (checked on screen).

## test_FB .. test_FD (user notes on test_EY; checked on the full chained run rec_s15_FC)
- Scene 15: Yuki's "A powerful beam of energy..." showed with a word missing, vanished, came back: the black at ~42.4 s
  loads zeros into $5200-$5FFF where the line was prepared. RESERVE scene15 $5200-$5FFF -> shows once, whole (FC).
  FD: starts 42.85 instead of 43.10 (it showed ~0.4 s after her voice) - not yet recorded (emulator lost its BIOS again).
- Scene 16: "What a weapon..." from 13.20 (Kodai starts speaking ~13.4); new Gamilas operator line "The Yamato has gone
  around to Pluto's far side." (30.35, was unsubtitled); "so they can't see us" moved onto its voice (27.50).
  "Target: the Yamato." is said twice in the Japanese (46.4 and 49.8): two cues on purpose.
- Scene 17: "Struck directly by the Reflex Gun," from 2.88 (right as the picture comes up from black; voice 2.42).
- Scene 18: "Oxygen generator damaged!" from 43.00 (the report starts under the explosion, not at 44.9).
  Pilot line now "If the Reflex Gun's not gone_in 8 hours, they'll ram it." (user's wording, FE).
- Items in the user's notes already fixed in EZ+ (they watched EY): Shima's line, Kodai's lines, "Fire!", the late
  "Reflector satellite computer / select / Target" lines (gone).
- test_FE checked: pilot line on screen; Yuki line shows once, whole, at 43.44 (voice 43.11; SLOW-mode redraw after the black, ~0.3 s). Staged at scene 15 for the user.

## test_FF .. test_FI (user review of test_FE, full 15-18 chain rec_s15_FF / rec_s15_FH)
- Scene 15: "Starboard..." end 66.45 (black 66.48); "Yes, sir!" ends 69.24 (crossed the black 69.44, came back) - fixed.
- Scene 16: "open reflectors" ends 45.46 (crossed the black 45.66, came back) - fixed; "Reflector satellite computer:
  select." 51.55-54.50 (shows ~0.5 s into the shot: lines after a black come up late in SLOW scenes); "Fire!" 66.30-66.90,
  only on the commander's shot.
- Scene 17: box split in three: "#Will the Yamato sink again" (38.70, before the black) / "#to the bottom of the sea,"
  (40.06) / "#betraying mankind's hope..."; the kanji caption still shows ~0.8 s after the black before our box.
  RESERVE scene17 adds $2000-$2FFF (the sinking ship's sprites). OPEN: in the splash shot (~10 s) some red debris
  of the original is missing in every build since EV: the game's load into $7380-$7BFF never happens with subtitles on
  (JP loads it). Not the reserve; SLOW for scene 17 did not help (reverted). To investigate.
- Scene 18: "But the Gamilas sent..." to 16.99; "to destroy..." 17.85-19.55 (from the shot start); Aihara to 48.07;
  "Destroy that base" 51.20-55.63; "Leader..." 57.80-63.70; pilot line 2 to 67.37; Kodai "What?!" 68.45-69.15 (shown on
  his shot, mouth open). SLOW scenes still clear a line ~0.5 s before a black whatever its end time (FF and FH ended
  on the same frames) - the engine clears before the game's load.
- "Hurry, Yamato! Only N days left." -> "Only N days remain." everywhere (scenes 6?, 13, 17, 26 + the 338-day card).
- Pilot line: "If the Reflex Gun's not gone_in 8 hours, they'll ram it." (user).

## test_FJ .. test_FL (user on FI: splash graphics fixed; "and seemed" late/short; box split across the black)
- FI's full $2000-$2FFF reserve left the wave shot (12.2-14.9 s, waves are 32x64 sprites at $4000-$4FFF) almost no
  room: "and seemed..." came up at ~14.0 with letters in the sky (FH). Narrower reserves (FJ) and a per-cue survey of
  the JP disc (FK, work/safepairs_off/scene17.json, tools/safesurvey.py u17 states every 90 frames) left it never shown.
- FL: RESERVE scene17 = $2400-$2BFF (hull sprites) + $5000-$7FFF: splash hull intact, "and seemed" at ~12.98 (black ends
  12.23, voice 12.14; lines after a black come up late). A dark band shows behind it (the waves' own sprites can't
  all draw on the subtitle rows: 16 sprites per line) - was there in FC too.
- Box: "#Will the Yamato sink again" 38.70-39.75 holds to the fade (OK). "#to the bottom of the sea," 40.55: came up
  at 41.4 in the 16->17 run (kanji caption 1.3 s) but at 39.6 (before the black) with 40.06 in the 15->17 run (FH):
  the post-black delay varies by run. Not settled.
- The user started the emulator during my 15->18 recording of FL (stopped at frame 5839); FL not staged.
- FL checked on the full 15->17 chain (rec_s15_FL2): hull intact in the splash; "and seemed..." from 12.79 (black
  ends 12.23) to its black; "#Will the Yamato sink again" holds to the fade; "#to the bottom of the sea," comes up at
  41.2 (black ends 40.05): the kanji caption shows ~1.1 s. Any line wanted right after a black is redrawn ~1.1 s
  after it (the load wipes the prepared line; FH showed it before the black instead). Needs an engine change
  (faster redraw after a load) - affects every scene. Staged at the scene 17 jump state for the user.

## Scenes 15-18 APPROVED by the user on test_FL ("we're calling this section good"). Known limit: "#to the bottom of the sea," ~1.1 s after the black. Next: viewing 5 from scene 19.

## Viewing 5 (scene 19+) - test_FM
- User: scene 19, a whole section unsubtitled from the Dessler/Hyss shot (46.8 s). It was never transcribed (only "Thanks to
  you, you may not return to Gamilas." - a misreading). Whisper turbo: Hyss "Pluto forward base wiped out" / Dessler
  "Wiped out?" / "Yes. Schulz and Ganz escaped with the surviving ships." / "Escaped?" / "So they abandoned the base.
  Unthinkable." / "They are not to return to Gamilas." then the existing "Tell them to fight and die." Verified on
  rec_s19_FM (on the one static shot after the black at 46.8). 0-46 s of scene 19 is music only.

## test_FN (viewing 5 notes on scenes 19-20) - NOT YET VERIFIED (emulator lost its BIOS again)
- Scene 19: "The Pluto forward base has been wiped out." from 47.00 (showed in the shot before the black at 46.82).
- Scene 20 (SLOW added for the flicker; NOT NOBORROW): narration split at every black/cut from the JP cut list
  (rec_s20_JP, clip 0 = frame 592.8) with Whisper for where each part is spoken: 0.05-8.86 | 9.03-15.04 | Dessler
  15.37-20.89 | 22.76-25.26 | 25.60-28.68 (scroll) | 29.13-35.84 | 36.21-41.96 | 41.96-44.10 | 44.33-58.36 | 58.63-63.40
  | 63.40-68.12 | 68.30-77.55 | 77.86-81.89 | 81.89-83.59. "That's why it looks like that." moved after the black.
- FOUND A HANG: test_FM from work/jump/scene20.state froze at the black at 8.86 s (CR=$0180: vblank IRQ off, main
  loop at $4103 waiting on $264B forever). JP from jump_jp/scene20 plays on. The old auto-split put a line end right
  at that black (clearing during a load - the known freeze). FN ends that piece at 8.45. Must re-test from the jump
  state; if it still hangs, find who writes CR (trace vdc.registers from work/s20_prehang... - not saved).
- After "Begin the attack!" (82 s) the clip has only music/effects (Whisper): a moving mouth with no voice is likely
  the original's; to check on the JP disc.
- FN VERIFIED (rec_s20_FN from work/jump/scene20.state, US card): no hang - plays through into scene 21. Every split
  shows on its shot, no flicker seen in the sheets; "plan into action." runs over the cut at 41.98 (still spoken).
- "Mouth moving, no voice" after "Begin the attack!": JP disc and FN both play scene 21's "Damn it, and we can't
  even fight back..." over Kodai's close-up (Whisper on both recordings: same audio). Nothing missing on FN; asked the
  user to say if it recurs. Staged scene 19 jump state on test_FN.

## Scenes 19-20 APPROVED by the user on test_FN. Next: viewing 6 from scene 21.
- Scene 21 plays chained after 20 and ends in gameplay: the user watched it with 19-20 (approved with them). Next: scene 22.

## Viewing 6 (scene 22+) notes - test_FO
- Scene 23 opening narration flickers -> SLOW for scene23 (as in 13/15/16/18/20). Not yet recorded (user watching).
- New engine feature (FP-FR): SPLIT cue '^#' = row 0 at the top (a label, box behind its letters), row 1 at the
  bottom on a full box raised 12 px (box on y 195-210 = the picture's caption line). YF bit 1. Used for scene 23's
  labelled montage: Dessler Mines / Balanodon / Space Fortress / Alpha Star / Magellanic Stream / Octopus Star Cluster /
  Planet Balan / Balan Base (user: label at the top). The two-line "Magellanic Stream" caption keeps its upper line.
- Scene 23 narration split per shot (rewritten to one row per montage shot), Domel lines split at the voice pauses.
- "Halt on Domel": not reproduced - FR played 22 -> 23 -> 24 -> gameplay without stopping (rec_s22_FR), and FP from
  the scene 23 jump state too. (User's stop was at PC $4103 with the voice finished; cause unknown.)
- Scene 24 (FS): "the Yamato headed there to destroy it." was shown over the black at 20.84 - split before it;
  "Prepare to fire missiles!" (said twice) one cue to 33.70, before the black at 34.10. 34.5-40 s is effects only.
- test_FS staged at the scene 23 jump state (plays on into 24 and gameplay).
- User approved scene 23-24 on FS ("Excellent job"); asked for the galaxy map's labels in English.
- tools/mapcaption.py (FT/FU): the map (scene 23, ~17-25 s) is background tiles unpacked by the game's BG RLE
  ($4AD5/$4B7D, 4 byte-planes x 256 tiles, c<$80 literal / repeat) to VRAM $1000/$2000 from one stream (bank $6E
  $A000 and $B1A6). 銀河系 -> "Milky Way", バラン星 -> "Balan", 大マゼラン雲 -> "Magellanic Cloud" (hand 5x7 pixel font,
  colour 15, dark outline), re-packed with an optimal RLE packer in the same space (4452/4518, 4439/4532 bytes).
  "Magellanic Cloud" moved 6 px up so the two-row subtitle doesn't cover it. Checked in Geargrafx. Staged scene 23.

## Scenes 22-24 APPROVED by the user on test_FU ("calling this section good"). Next: viewing 7 from scene 25.
- Scene 25 APPROVED (no corrections). Next: scene 26.

## Viewing 7 notes (scenes 26-30) - test_FV .. test_FX (checked on rec_s26_FX, 26 -> 30 chained)
- 26: opening narration from 22.45 (right after the black; was 24.2).
- 27: all three narration lines split at the blacks/cuts (Domel... / and lost the forward base... / was sentenced... ;
  But Dessler overturned... / and ordered Domel to fight the Yamato one last time. ; Burning... / Domel issued...).
- 28 (SLOW): Domel's letter split at its blacks ("Just as you seek..." / "so we desire the Earth."; "If you insist..." /
  "you must defeat..."; "Seven days from today," / "I propose a decisive battle at the Rainbow Nebula."); "So even when
  handed a challenge" from 64.92; "We must win and reach Iscandar." only on the crew shot after the black.
- 30 (SLOW + NOBORROW): autopilot line ends before its black, "Yes, sir." from 7.30, "Yuki, gather everyone in the
  observation room." from 10.85 (two rows), "Men, ... is near." / "Judging by ... utterly determined." no third row,
  "But of course," / "no one knows who wins a battle until it's fought." split at the black; "The rat is in the bag."
  is said once (Whisper) - the second, voiceless copy removed. Okita salute-shot corruption (borrowed sprite cells)
  not seen with NOBORROW.
- Several long lines in 28/30 still page within one shot (not reported). Staged at scene 26.
- FY: "We must win and reach Iscandar." still flashed on Okita for a frame before the black in the chained run (FX frame 11760: shown ~0.5 s before its start - the scene clock runs ahead there). Start moved to 103.45: now only on the crew shot (rec_s28end_FY). Staged scene 28.

## Scenes 26-30 APPROVED by the user on test_FY. Next: viewing 8 from scene 31.

## Viewing 8 (scene 31+) - test_FZ
- Scene 31: the four "Did you hear the explosions?" lines (31.9-42.3 s) removed - no such voice (user).
- "Halt" after scene 31: the bridge screen waits at PC $4106 - the ORIGINAL disc stops on the same screen (rec_s31_JP), i.e. it is gameplay waiting for input, not our bug. (Emulator lost its BIOS while testing a button press.)
- Buttons (I, II, Run, d-pad) do nothing on that screen; the original from jump_jp/scene31 stops identically. Most likely an artifact of starting from a jump state (the battle state before scene 31 was never set up), not a translation bug. Staged scene 32 on test_FZ.
- Scene 31 approved; scene 32 NOT yet watched (user did not recall it) - re-staged. rec_s32_FZ: all 4 lines on their shots, ends in the battle gameplay ("Squadron 3 reports in!").
- Scene 32 approved. After it the battle screen shows planes crossing the window (FZ and JP alike), then waits for play. Next: scene 33, staged on test_FZ.
- test_GA (scenes 33-34): "Time to finish them at last..." / "Signal the battle carrier!" split at the blacks (carrier
  line only on the carrier shot); "Heavy bombers," / "launch!" split at the black; "Go!" ends before the black at 2.48
  (no second appearance); "15 minutes until that missile explodes." kept inside Domel's shot. Checked on rec_s33_GA /
  rec_s34_GA. Staged scene 33.
- "Signal the..." / "battle carrier!" split (GB); the red patch on "the" is Domel's insignia sprite (original, drawn in front) - user OK. test_GC (dots removed) discarded.

## Scenes 33-34 APPROVED by the user on test_GB. Next: scene 35.

## Viewing 9: scenes 35-39 (user notes on test_GB) -> test_GD
Cuts from rec_s35_GB (chained from jump/scene35, clip t=0 frames: s35 210, s36 5641, s37 13143, s38 15040, s39 24258).
Voice placed by speech-band envelope + Whisper (scene 38 105-145 s, scene 39 0-90 s, scene 37).
- s35: "Understood." ends before the black 5.66; "I'll give them that!" shown once after the black 10.88-11.14 (it is
  spoken on it); "Reverse successful! Pull out!" one cue (Pull out was spoken on the black 18.97); "We did it!" ends
  before the black 25.29; the second "We did it!" (41.4) removed - not in the audio; "Does it mean to ram us?" ends before 61.43.
- s37: "And on Gamilas..." starts with the voice at 18.0 (was 19.7) and splits at the cut 22.31.
- s38: "Activate the battle plan!" is said ONCE (control-room shot, 2.4-4.4); the noise after the cut is the crowd
  cheering - so it now ends at the cut 3.89, no second copy. "Volcanoes..." flashed then came back because the lava
  shot redraws over it for its first second: starts 76.85. "This has affected the seas..." starts after the black 86.34,
  3 pieces. Ferrite passage was misaligned (JP srt 2-5 s late): "The Yamato is already held..." 106.25 / "in a cloud of
  ferromagnetic ferrite." after the black 110.68; "This ferrite cuts off..." 115.8 (was 120.1, 3 pieces); "it wraps the
  Yamato..." 125.56; "Then we lure..." split at the black 134.90; "Plus, the coastal batteries will drop depth charges."
  trimmed and moved onto the battery shot (137.6-138.95).
- s39: "What... what is this?! / Wh-what's happening?!" one cue before the black 5.19; "Ugh..." ends before 13.08;
  "Full power!" removed (no voice); Kodai's exchange retimed - voice starts 40.5 (was one block from 44.8):
  40.30 / 44.75 / 46.80 / 49.55 / 50.55. Later lines (Analysis complete...) checked against Whisper: on time.
- test_GD checked on rec_s35_GD (chained). Found: "I'll give them that!" landed on Kodai's shot (it is Domel's line) ->
  merged into "The Yamato did well! / I'll give them that!" on Domel's shot; "It's turning!" crossed the black 15.85 -> ends
  before it. Scenes 37-39: the subtitle clock runs AHEAD of the voice (cues show ~0.5 s early around 20 s, ~1.0-1.15 s
  early from ~100 s in scene 38 and ~40 s in scene 39; measured with work/subchg.py vs the voice aligned in the recording,
  work/align3.py). Cues near cuts are now set to (wanted screen time + measured lead). Not an engine fix - logged.
- test_GE/GF/GG/GI: "Volcanoes..." - the lava shot leaves no free VRAM; the line borrows the lava's sprite frames and,
  prepared on Dessler's shot, loses them the moment it shows (3-frame flash), redrawn ~0.7 s later. Reserving $6D00-$7FFF
  (GF) or an invisible cue before it (GI, new '<blank>' cue type in subs.py) made it never show. Kept the flash version.
- test_GJ: all of the above. Verified chained (rec_s35_GG for 35-39, rec_s37_GJ for the volcano line):
  every changed line inside its shot; Kodai's exchange 40.4 / 44.4 / 47.1 / 49.6 / 50.5 on screen.
- Staged scene 35 on test_GJ (paused).

## User notes on test_GJ -> test_GK
- "Dive into that dark nebula!" ends before the black 69.09 (was on the next shot ~0.5 s).
- "Activate the battle plan!" was a mistranscription: Whisper on 2.3-11.4 hears the same shout twice
  ('Desura soto banzai' - officer, then the crowd). Now "Long live Leader Dessler!" on the control room, again on
  Dessler's podium (chant) and on the crowd shot.
- "The hollow between crust..." voice from 54.8: was showing ~0.9 s late. Line 12 ends before the black 53.83.
- "and use pressure converters" very late: the converters phrase is spoken before the black 134.81 and the line waited
  for the shot after it. Now "make low pressure with the pressure converters," before the black, "and raise an acid
  storm." after it. Same fix for "This ferrite..." (voice 115.5, cut 117.0): "This ferrite cuts off" / "all communications,".
- Checked: a normal-speed chained recording (rec_s35_GJ_1x) gives the same timings as the 3x ones, so the measured
  subtitle lead in scenes 38-39 is real (not a fast-forward artifact). Jump-state runs differ by ~0.4-0.55 s - only
  chained runs count.
- Verified test_GK chained (rec_s35_GK): "Dive..." gone 3 frames before the black (GL ends it 0.3 s earlier);
  Dessler shout 2.25-3.60 / 4.65-7.79 / 8.22-9.47 inside its three shots; "The hollow..." 54.82 with the voice;
  "This ferrite cuts off" 115.55-116.80, "all communications," 117.20; "make low pressure..." 132.96-134.40 before the
  black, "and raise an acid storm." 135.25. Staged scene 35 on test_GL for a replay of 35-39.

## User notes on test_GL (from scene 36) -> test_GP
- Dessler's face blanked (~0.5 s, "Gentlemen, the Yamato has finally come."): our line borrowed the face tiles.
- After "rapidly turning to sulfur" no subtitles for ~12 s: "Volcanoes..." never showed in any chained run (GJ's one
  success was luck). Debugged live (engine PS/CLK at $3ABC): the cue looped P1/P3 and never got ready - the lava shot
  has almost no blank video memory, so a line there must borrow, and scene 38 has only ~9 save slots (cue data fills
  its banks) - too few for a two-row line (14 sprites).
- Fixes: JP-disc survey of scene 38 (work/survey/u38_000-104, every 90 frames from jump_jp/scene38; t mapped to the
  chained clock: voice - 0.56 + lead) -> work/safepairs/scene38.json (per-cue safe pairs: fixes the face);
  "Volcanoes spew toxic gas" / "and flow with sulfuric lava." and "Now the seas of Gamilas" / "are dense sulfuric
  acid," as one-row cues (7 sprites fit the slots). Tried and dropped: SLOW mode for scene 38 (GN).
- Verified chained from 35 (rec_s35_GP): volcano 76.84-77.73 / 77.98-79.63, "Now the seas..." 87.92 / 88.79, face
  present throughout 13-19 s, all other scene 38/39 lines as on GK. Staged scene 36 on test_GP.

## User notes on test_GP (from 35) -> test_GQ
- "That I cannot do." showed briefly on Domel's close-up after the black 56.29: now 54.76-55.90 (gone at 55.6, chained).
- Domel's face on the comm screen still flickered/blanked (scene 36, e.g. "I am honored to have met a warrior like
  you." - in rec_s35_GP his face was missing for the whole line): scene 36 now has its own JP survey
  (work/survey/u36_000-082 from jump_jp/scene36, t = voice - 0.13 + lead 0.3+0.004t) -> work/safepairs/scene36.json.
  rec_s35_GQ: face intact on every Domel comm shot (64-80 s checked frame sheets), all scene 36 lines at GP times.
- Staged scene 35 on test_GQ.

## Scenes 35-39 APPROVED by the user on test_GQ. Next: scene 40.
- Scene 40 jump on test_GQ came up black (audio only): the state load hadn't taken (PC $4106, not $E009). Reloading the disc first, then the state, works: scene 40 plays ('Leader, the battle goes in our favor.' at ~10 s). Restaged.
- SCENE 40 HANG (user: picture black from ~5 s into the Yamato shot after "silly drink", audio goes on). Every build
  since GB did it from jump/scene40 (rec_s40_GB/GQ); the JP disc goes on to the bridge (rec_s40_JP). Game idles at
  $4103 with palette all 0 after the black at 27.6. Build with no scene 40 cues (GS) plays fine -> our engine.
  Moving "Don't disturb..." / "Submarine navigation?!" off the blacks (GR) did NOT help. What did (GT): nothing being
  prepared during the black load at 27.6 - "What? Submarine navigation?!" merged into one cue at 29.25-29.75 (prep starts
  1.5 s before a cue). rec_s40_GT: scene 40 plays through to the gameplay after it.
  Lesson: like scene 20, a cue PREPARED across a black-screen load can stop the scene; check 41-47 for it.
- Staged scene 40 on test_GT.
- test_GU: "Full emergency repairs are done." ends before the black 42.92 (came back 0.3 s after it - user). rec_s40_GU OK.
- Scene 41 (checked ahead on GU vs JP: plays through, no hang): both lines came back after their blacks (49.09, 54.86)
  -> test_GV ends them before (rec_s41_GV: 47.46-48.69, 52.31-54.20). Staged scene 41 on test_GV.
- User: from now on at most TWO scenes per viewing (40-41, 42-43, 44-45, 46-47).

## User notes on scenes 42-43 (test_GV) -> test_GX
- 42: "What?" ends before the black 30.56; "Return fire!" before the black 60.37; "Let's go!" before the cut 73.00;
  both "Into the enemy's heart!" (104.7, 120.1) removed - no voice (ASR repeats; Kodai's "We're plunging into the
  enemy's heart." / "Let's go!" at 70.7/72.5 stay).
- 42 CORRUPTION when Dessler fires (striped background + Dessler from ~46 s on, even after our line was gone): a JP
  survey (u42 -> work/safepairs/scene42.json) did NOT fix it (GW). Cause: our engine being active (preparing "Fire!",
  paging "Make peace...") during the white-flash shot load at 45.7-46.1. GX: "Make peace..." ends 44.70, "Fire!"
  47.70-48.55 (prep starts after the load) -> rec_s42_GX clean. "Fire!" now shows ~1.2 s after the voice.
- 43: "There was no city there." ends before the black 3.03; "On the utterly destroyed surface there was no sound," /
  "and nothing moved." split at the black 10.43; "This planet was finished" / "either way." split at the black 67.67.
  Verified chained 42->43 (rec_s42_GW; 43 unchanged in GX).
- Staged scene 42 on test_GX (it runs on into 43).

## Scenes 42-43 APPROVED by the user on test_GX. Next: 44.

## User notes on scene 44 (test_GX) -> test_GZ
- "Cosmo Cleaner D" -> "Cosmo DNA" (Star Blazers), in scene 44 and in tools/cdda_en.py (the CD-audio narration line).
- Long voice with no subtitle before "The plan had been...": the JP-srt timings were up to 6 s late. Whisper placed
  line 2 ~10.0, line 3 ~25.5, line 4 ~35.6 (was 41.4), line 5 ~45.6, line 6 ~65.5. All five narration lines split at
  their blacks/cuts (rec_s44_GX: blacks 16.05, 26.03, 47.25, 69.47; cuts 31.50, 41.25); pieces after a black are not
  prepared across it. GY had three rows over 28 chars with '_' (paged onto a third screen) -> reworded in GZ.
  Checked: no TIMED piece left with a '_' row over 28 characters anywhere.
- rec_s44_GZ (from jump/scene44): every piece on its own shot, no paging. Staged scene 44 on test_GZ.

## User notes on 45 (+46, +start of 47) (test_GZ) -> test_HA
- 45: "All right, once we pass this, we warp immediately." ends before the black 20.94 (came back 0.1 s after it);
  the second "Dessler Cannon, fire!" (60-66 s) removed - no voice.
- 46: "What is that?!" 16.75-17.80 (voice 16.7-17.5; it ran 6.5 s across two cuts and a black and "reappeared").
- 47 opening (0-30 s) had NO subtitles - never transcribed. Whisper: Yuki "Kodai-kun!", Kodai "Stay back!", "It's gas!",
  "Without a helmet, it'll get you!", "Who's there?!", "That hateful voice...", "I am Dessler, Leader of Gamilas.",
  "Dessler?!", "Did you think I was dead?", "Gamilas will never die, not while Dessler lives." - added as TIMED pieces
  in front of line 1, each inside its shot (rec_s46_HA: 2.98 / 4.28 / 7.82 / 10.52 / 17.25 / 18.98 / 20.90 / 23.69 /
  24.75 / 26.71, then line 1 at 30.58). 45 and 46 checked on rec_s45_HA / rec_s46_HA (from jump states).
- Lesson: load a state only while the emulator is PAUSED (a load while running silently didn't take: rec_s46_GZ).
- Staged scene 45 on test_HA.

## Scenes 44-46 APPROVED by the user on test_HA (45/46 watched in my recordings). Next: 47 (staged, test_HA).
- 47: "It's gas!" at 8 s had no voice (user): the gas line is all one sentence at ~10.8-13.8 -> merged as "It's gas! Get a helmet on / or it'll get you!" (source only; not built yet - user still watching 47).
- test_HB: "It's gas! Get a helmet on / or it'll get you!" 10.66-13.70 on the helmet shot; "But the real contest starts now." ends before the cut 37.05 (rec_s47_HB). Staged scene 47 on test_HB.

## Scene 47 APPROVED by the user on test_HB. ALL 47 voiced scenes reviewed. Current build: test_HB.
Open: scenes 1-4 not re-checked since the engine changes; CD-audio narration line now says 'Cosmo DNA' (not re-watched);
the CD-audio ending dialogue (after the last gameplay) not reviewed in this pass; overnight frame-by-frame vs JP only on request.
- User: overnight frame-by-frame comparison no longer needed. Scenes 1-4: user will check on a full replay.
- Next: review the CD-audio subtitle sections (tools/cdda_en.py).

## CD-audio subtitles: track 7 (Okita alone, ending) — build test_HE (2026-11-23)
- New: CD-audio subtitle mode in tools/subs.py. The engine wraps the program's CD_PLAY ($E012) instead of the
  voice call; CLK counts vblanks from CD_PLAY (no ADPCM sync). CDDA_PROGS = {7: 33358}; cues from tools/cdda_en.py.
- Measured (test_HC/HD): CD_PLAY returns 0.23 s before the track audio (CDDA_OFS 7: 0.23). The scene loads
  video memory at its two shot changes with interrupts off and loses 16 + 15 vblanks (CDDA_LOSS); this is CPU work,
  not CD reads, so it is the same on hardware. Safe pairs from a survey of test_HB (work/survey/t07_*, work/safepairs/track07.json).
- Lines (track s): 2.34-8.30 "Dr. Sado, would you leave / me alone for a while?" (ends before the black at 8.59);
  9.51-12.16 "Thank you, Dr. Sado."; "Earth..." 17.48-19.40 (window shot); "Everything..." 19.70-20.95 (ends before the cut at 21.16);
  "how I miss it all..." 21.25-22.40 (close-up). Whisper's 44-48 s line is music (checked by ASR).
- Checked in rec_t7_HE: every line whole and within ~10 frames of its spot. Staged paused at work/jump/end_okita_t7.state.
- Jump states also made: work/jump/end_battle_t8.state (track 8, final battle), end_after_34596.state.

## Ending card + credits fix — build test_HF (2026-11-23)
- User: after the Okita scene a Japanese card appears (西暦二二〇〇年九月五日 宇宙戦艦ヤマト帰還！そして地球はもとの青さをとり戻した),
  then an animation with music, then the cast credits. Also the credits row "RecordingAvaco Creative Studio" ran together.
- tools/endtext.py: the card is a 13-sprite metasprite whose patterns are two plane-RLE blocks in program 33358 (bank $77
  $CDF1/$D2E0). Redrawn as six centred lines: "September 5, 2200 / The Space Battleship / Yamato returns! / / And the Earth /
  was blue once more." (Caladea Bold 16, white like the original; an outline did not fit the space). Checked in Geargrafx
  (work/endtext_HF.state).
- tools/extras.py: "Recording" on its own row, "Avaco Creative Studio" on the blank row after it. Checked in the credits.
- Staged paused at work/jump/end_okita_t7.state (test_HF); the card comes ~95 s in.

## CD-audio subtitles: track 8 (final battle) — build test_HI (2026-11-23)
- Program 32832 plays track 8 (CDDA_PROGS). 21 black-screen shot loads, no CD reads (breakpoint on $E009 never hit);
  vblanks lost per load measured from CLK every 200 frames (CDDA_LOSS 8), CD_PLAY offset 0.23 s as track 7.
- HANG on test_HH (user saw the black screen): froze at the black at 31.64 with CLK stopped - "Feel my wrath" was being
  prepared during the load (same freeze as scenes 20/40). Fix: subs.py now refuses (build problem) any CDDA cue that is
  prepared, shown or cleared during a black (CDDA_BLACKS), and CDDA scenes prepare 40 frames ahead (CDDA_LEAD) instead of 90.
  Lines moved for it: "Feel my wrath" 32.66 (voice 32.18), "Full-speed evasion!" 48.36 (47.74), "Full speed ahead" 95.36 (95.04);
  track 7 "Thank you, Dr. Sado." 9.70 (9.51).
- Lines kept inside their shots: "It's Earth!" 4.90-5.45; "Yamato sighted" ends 21.25; "Sir!" 24.25; "The one who laughs last /
  will be me!" 34.10-34.75 (the beam shot after is too short); "Huh?! Powerful energy / incoming!" 41.94-43.25 (radar shot);
  "Energy wave, 10,000 km away! / We can't avoid it!" one cue; Sanada's explanation reworded into two 2-row cues.
  Whisper's 66-74 s line is music (ASR).
- rec_t8_HI: plays through into track 7 and the ending; every line on its shot at its time (sheet work/t8_HI_sheet.png).
- Staged paused at work/jump/end_battle_t8.state (test_HI).

## CD-audio subtitles: track 9 (departure narration) — build test_HM (2026-11-23)
- Program 2292 plays track 9 (loaded from 1945 and 2593); jump state work/jump/depart_t9.state (count 22, CRC fixed).
- One black load at 17.94 (14 vblanks lost); narration starts 18.12, so the first line shows at 19.05.
- Lines: "The Space Battleship Yamato / set out on a journey" | "no one had ever made before:" | "a round trip of /
  296,000 light-years." | "With humanity's future / at stake," | "the Space Battleship Yamato / heads for Iscandar." |
  "But the time left is limited." | "The fate of Earth: / only 363 days remain." | box "Only 363 days remain until /
  Earth's destruction." 37.10-42.25 over the picture's caption 地球滅亡まであと363日 (user noticed it; it fades in 37.1-37.5,
  out 42.2-42.4) - same box treatment as scenes 13/17/26.
- BUG FOUND (test_HJ/HK): lines were drawn but thrown away again and again (HJ: first line 1.7 s late; HK with a
  survey: none shown). This scene runs raster (RCR) interrupts; one landing inside POST's VDC access corrupted the
  read-back check (PCHK), which then judged the prepared line damaged. Fix: POST runs with interrupts off for the
  scenes in POST_SEI (track09). Survey for safe pairs: work/survey/t09_* -> work/safepairs/track09.json (times patched).
- rec_t9_HM: every line at its time, box over the caption, plays on into the next scene. Staged paused (test_HM).

## Track 9 roll fix — build test_HO (2026-11-23)
- User: the sun picture "rolls" (a horizontal tear) on test_HM. Cause: the scene's raster interrupt splits the picture
  line by line; HM ran all of POST with interrupts off, and on some frames POST ran past the first split line.
  Measured with work/seam.py (frames with a tear): HI (no subtitles) 0, HJ/HK 0-1, HM 27 (18.5-19.0 s), HO 1.
- Tried: keeping interrupts on and mirroring our VDC register selections in the game's shadow $4A (test_HN) - lines
  ~0.3 s late again: the raster handler also writes the shared data latch $0002/$0003, so a low/high pair can still
  be split. Back to POST with interrupts off (RCR_SAFE), made short: no full checks on "heavy" frames, no 64-entry
  sprite look while no line shows, no check of the prepared line in POST (no shot loads while lines show here).
- rec_t9_HO3: lines on time (same as HM); one torn frame left, at 18.97 s (the frame the first line appears).

## CD-audio subtitles: tracks 5 + 6 (intro narration) — build test_HR (2026-11-23)
- Programs 284 (track 5) and 412 (track 6; the intro runs straight on). Jump state work/jump/intro_t5.state (count 75;
  intro_t6.state count 116 also made). All five CD-audio tracks now subtitled.
- Narration timed from the audio (speech segments + ASR per segment): the user's SRT start times were up to 1.8 s off.
- Loads measured with the game's vblank counter $78 every 200 frames on the unsubtitled build (CDDA_LOSS 5/6). Two
  extra findings: (1) the intro's frame code overruns, so FRAME misses vblanks the game still counts: tracks 5/6 use
  the $78 clock (SLOW_CLK); (2) track 6 is played right after 5, and its audio starts 0.45 s after CD_PLAY returns
  (CDDA_OFS 6) - from a jump state it would be different.
- Lines split at the blacks/loads; first line after a load starts ~0.8 s after it (prepare 40 frames, never during a load).
  Shown late by design: "Some stars die" 13.40 (13.30), "Our galaxy" 25.25 (24.35), "faced its final days" 33.05,
  "The oceans" 37.80 (37.35), "Humanity went underground" 79.85 (78.95), "Then, from planet Iscandar" 19.20 (18.55),
  "bound for Iscandar, 148,000 light-years away" 57.75 (54.60).
- rec_t5_HR (chained 5->6): every line within 0.05 s of plan except 3 that come 0.25-0.47 s late (after a load: prep);
  no new picture tears (seam count = unsubtitled run). Staged paused at intro_t5.state.

## Scene 17 splash debris (test_HT)
- Cause: the PC Engine sprite-per-scanline limit. Our two subtitle rows pushed the splash debris sprites off
  their scanlines. It was not a missing load; the earlier note compared jump states built on different bases.
- Fix: the line now ends at 10.00, before the splash ("She splashed down in Pluto's sea" / "and seemed to have
  escaped, but just then"). A recording chained from scene 16 matches the Japanese release.

## "Needs the Super System Card" warning (test_HV)
- tools/warntext.py: English text as ASCII pairs (via yfont NEWGET), 16-px cells, lines centred, black outline
  (plane 1, palette colour 2) from data at $9800 in the boot program's free tail, hook at $833A.
- Checked in Geargrafx by forcing the warning path: break at $600B, set $264A = 0.

## BGM/movie menu (test_HW)
- Each monitor is 2 rows x 8 letters: items now split top/bottom ("BGM/Select", "Enemy/Sortie", "Fleet/Assembly",
  "Damage/Movies", "Movies/On" ...). Seen via Analyzer on the Chapter 2 bridge; every value cycled, all clean.

## Missed messages (test_HX)
- User saw kanji in a hit message. A disc-wide scan of the patched data for remaining Japanese message strings found 7 the
  first extraction missed: Main gun 2/3 hit, Sub gun 1 hit (15 copies each), Main gun 2/3 / Sub gun 1 wrecked (2 each),
  and Analyzer's "SEARCHING. PLEASE KEEP QUIET." (1). Added as messages 278-284. Re-scan now finds no Japanese
  message strings left (the rest are the boot sector's Hudson notice and non-text data).
- Cockpit monitor labels (fighter / energy / radar) are graphics: still to do (see NOTES.md).

## Cockpit monitors (test_IB) - tools/cockpit.py
- Fighter (Nambu): #1/#2/#3 WING, LAUNCH / RECALL / RETARGET (BG tiles, 15 identical copies; shared tiles kept).
- Energy (Tokugawa): CHARGING, CHARGE/STOPPED, CHARGE/COMPLETE (sprite cells, 32x16 sprites; target marker cell 31 kept -
  the first try drew over it, which showed as "OP" in the sky).
- Radar (Mori): enemy names per chapter, e.g. FAST CARRIER, FAST BOAT, DESTROYER, MISSILE SHIP, INTERCEPT MISSILE,
  GIANT MISSILE, CRUISER, SUBMARINE, SCHULZ'S SHIP, NEW DESTROYER, DIVE BOMBER, TORP BOMBER, 3-DECK CARRIER 1-3,
  BATTLE CARRIER, DOMEL'S FLAGSHIP, COASTAL BATTERY, DEPTH CHG, DESSLER'S SHIP, GAMILAS FIGHTER. The radar set now
  starts right after the (slightly larger) energy set; its pointer in each chapter's load list is updated.
- Seen in Chapter 2: fighter labels, CHARGE STOPPED, CHARGING, FAST BOAT. The other chapters' names are not yet seen
  on screen.
- test_ID: right fighter labels keep their own colours 1/2/3 (white / green / blue state, as in the Japanese);
  torpedo bomber shown as TORP / BOMBER.

## Numbers in messages (test_IE) - tools/numfix.py
- The game wrote run-time numbers (squadron, fighters left, hull %) as full-width digits -> big BIOS-font glyphs.
  The digit routine ($60F0 in all 16 programs) now writes ASCII, right-aligned, no leading zero, so they use the
  narrow font. Checked in a simulator (3 -> " 3", 95 -> "  95", 5 -> "   5"); not yet seen in the game.
- Layouts adjusted: "BT Squad 3 returning!", "Squadron 3 is hit!", "Hull integrity  95%", "Hull remaining:  95%".

## test_IF — disc-wide graphics sweep
- Unpacked every RLE image set on the disc (82 programs, 331 unique sets; work/sweep/). Sets with Japanese lettering:
  - Damage-control monitor set (17 copies, program offset $19043, VRAM $7000): 破損 / 修理中 / 充填中 -> DAMAGED / REPAIRING / CHARGING (cockpit.damage). Same size as the original (1264 bytes). Set loading checked in VRAM on the test_IF bridge (Chapter 2); the words on screen during real damage NOT yet seen in game (preview work/damage_labels_preview.png).
  - Fighter / energy / radar monitor sets: already done; now also patched in program 2584 (Chapter 1) and 22705 (radar DESTROYER).
  - Energy word "CHARGE COMPLETE" became "CHARGE DONE": the Chapter 1 copy has no room for the longer word.
  - ヤマト brush logo + logo pieces in program 540: hidden debug screen only; left alone.
  - Debug sound-test font: already English.
- Not covered: dense multi-colour BG art (hard to read automatically; includes the scenes where we put black boxes over Japanese captions), raw (uncompressed) graphics, op-3 data.

## test_IG — FULLY CHARGED, Chapter 1 energy fix, font search for uncompressed lettering
- Energy word 3 = "FULLY / CHARGED" (user's choice). Chapter 1 (2584) has 747 bytes of FF after its energy set, so it may grow there.
- BUG FIXED (was in test_IF): in Chapter 1 (no radar names) the energy word lists were not rewritten, so the monitor
  showed scrambled letters. Now every program gets its lists; checked all 17 copies in work/energy_words_all.png.
- Font search (work/sweep2/fontscan.py): the game's pictured kanji are copies of the System Card font, so every 16x16
  System Card glyph was searched for across the whole data track (raw, tile and sprite layouts, compressed literals
  too). Real hits: the monitor sets (done); program 2292 + scene 08 (地球滅亡まであとxxx日 caption) and program 15168
  (scene 23 montage captions) - all already under our black boxes. Sectors 0-1 = System Card boot code (not text).
  Would NOT catch hand-drawn/stylised lettering that isn't the System Card font.
- Op 3 of the $4510 list ($4D79) = compressed screen-map writer (tile numbers into the BAT), no pictures of its own.
- Only 10 direct CD->VRAM loads (mode $FE) exist: the chapter title cards (done).
- Staged: work/jump/ch2_gameplay_start_IG.state (forced Chapter 2 jump).

- Scene review states for the current always-loaded code: work/jump_IG/scene01-04.state (from work/jump_e009_IG.state, request at ZP $F8 31 00 68 00 00 78 D1 06). Old work/jump/sceneNN.state carry stale resident RAM - regenerate from jump_e009_IG for later scenes.

## test_IH — user review of scenes 1-4 on IG
- Scene 3 "Yeah!" ran past the black at 71.36 and was redrawn on the radar shot: RETIME (3, 8) = 70.85-71.30.
- Scene 4 second "Prepare to fire!" (echo, 10.66-11.70) landed after the black at 9.39 on Kodai/the lever shot: dropped
  (user). voice_en.py S(4) line 5 = "".
- Checked on rec_s03_IH.avi (scene03 state -> scene 4, 3x fast-forward): Yeah! only on Okita, radar shot clean;
  "Prepare to fire!" only on Okita, Kodai and lever shots clean.

## test_II — correction from the user
- Kodai's "Prepare to fire!" (scene 4, 10.66) IS spoken and must show; only its copy redrawn on the lever shot after the
  black at 11.44 was wrong. Restored the line, RETIME (4, 5) = 10.66-11.36. Checked rec_s03_II.avi: on Kodai 10.6-11.3,
  gone before the black, lever shot clean. Scene 3 "Yeah!" fix from IH kept.

## test_IJ .. test_IM — user review of scenes 5-6 (on II)
- Chain: 5 -> 6 -> gameplay (5532) -> 7 -> 8 -> scene 9 (chapter 3).
- Scene 5 "Leave it be." ran over the black at 46.45 and came back on the next Dessler shot: RETIME (5, 2) = 45.80-46.40.
- FOUND A FREEZE: scene 6 from its jump state hung at $4103 at the black load 50.47 ("Everyone, steel yourselves..."
  48.08-51.20 held across it; the chained run happened to survive). RETIME (6, 12) = 48.075-50.40. Jump run now passes.
- Scene 6 radar ring (user asked if original): the original always draws the full big ring (rec_s06_JP, cyan-pixel counts
  37/120/177). Ours lost its top/bottom arcs while the 2-row "Unidentified object, / strong radar contact!" showed: the
  line borrowed sprite cells the bigger rings use ($7680-$77FF etc; ring sprites patterns $1C6-$1EF). Fix: RESERVE scene06
  $7000-$7BFF, and the line split into two one-row cues (56.32-57.62 / 57.70-59.00) - as one 2-row line it no longer fit.
  Verified rec_s06_IM: ring counts identical to the JP recording, all 22 scene 6 cues on screen, scene 5 "Leave it be"
  only before the black (rec_s05_IM). Note: sim_subs2 for scene 6 reports garbage on IJ as well (stale survey) - not a check.
- New jump states for every scene on the current resident code: work/jump_IG/sceneNN.state (from work/jump_e009_IG.state).

## test_IN — user review of scene 7 (on IM); user approved scenes 1-6
- Scene 7 "Switch on!" (end 31.60) stayed ~2 frames on Kodai after the cut at 31.94 (subtitle clock ~0.37 s behind the
  voice here). RETIME (7, 10) = 29.16-31.40. rec_s07_IN: on Shima's shot until ~31.8, Kodai's shot clean from the cut.

## test_IO .. test_IP — user review of scene 9 (opening narration)
- "With an energy conduit broken, the crippled Yamato" ran into the black at 15.88 and came back: ends 15.50.
- "Dodging a direct hit... floating continent." was paged and page 2 straddled the black 55.94: now two cues, one per
  shot: 53.20-55.60 / 56.35-57.96 (52.85 showed 1 frame before the black 52.6 - the clock runs ahead there).
- Same fix done unasked for the other two paged lines that carried page 2 across a black: "Repaired after the warp
  test..." (2.42-6.30 / 6.45-8.70, black 9.16) and "But a Gamilas forward base..." (41.00-45.70 / 45.85-48.15, black 48.58).
- rec_s09_IP: no subtitle on the frames next to any black; all six new cues on their shots.
- test_IQ: "Just as it seemed she would sink..." was paged with "the Yamato." alone on page 3, which ran ~2 frames past the
  cut at 33.0. Now three 2-row cues on the continent shot: 23.65-26.45 / 26.55-28.90 / 29.00-32.80. rec_s09_IQ: off at
  32.80, cut 33.00, the landed-Yamato shot clean; blacks still clean.
- test_IR: scene 9 first narration starts 0.26 s (VAD; transcript said 2.42 - user: "very late"): 0.30-6.00 / 6.10-8.70.
  rec_s09_IR: shown from ~0.52 (first frames after the fade-in), second part ends 8.80, black 9.16 clean.
- User re-noticed the blue bands behind the text on scene 9's first shot (ground = game sprites at the 16-per-line limit,
  see TO REVIEW LATER). Still open: black bar behind the text on such shots, or accept.
- test_IS: the explosion shot (48.8-52.5) had no subtitle after the IP split (voice runs to 50.81, "Dodging" starts 51.96
  but can't fit before the black 52.52). "and it showered the stranded Yamato" 45.85-48.15 + "with missiles." 49.10-50.90
  on the explosion shot. rec_s09_IS: shown ~49.4-50.8, blacks clean.

## test_IT — scene 11 (user)
- Chain checked: 10 -> gameplay; 11 -> gameplay; 12 -> 13 -> 14 -> gameplay (chapter 4).
- "Regulating injector, activate." (調整注入器、作動): 作動 is said after the black 32.26-32.68, on the bridge shot, which
  had no subtitle. Now "Regulating injector," 31.54-32.15 / "activate." 32.85-33.45. rec_s11_IT: "activate." from the
  first frame after the black to 33.50, then "Wave-Motion Gun, safety off." 33.53.
- test_IU: scene 12 "Target scope, open!" stayed to 3.24 past the cut to the scope at 3.09: RETIME (12, 1) = 1.24-2.85.
  rec_s12_IU: gone by 2.99, scope shot clean.
- test_IW: scene 14 Okita's "There is." (his shot is only 45.90-46.93, after a black) showed ~46.6-46.9. RETIME (14, 17) =
  45.85-46.75: rec_s14_IW shows it ~46.2-46.9 (lines after a black come up ~0.3 s late; can't start sooner).
- test_IX: scene 14 "It's a planet bomb." (voice across the black 37.85-38.19) showed before the black and again after.
  RETIME (14, 15) = 38.35-39.30: rec_s14_IX shows it only on the planet-bomb shot, ~38.57-39.57.
- test_IZ: scene 12 "Flash protection!" was 1/3 s on Okita, then back after the black 15.07-15.53 on Kodai. RETIME
  (12, 5) = 15.55-16.95: rec_s12_IZ shows it only on Kodai's goggles shot, ~16.0-16.95, off before the black 17.27.

## test_JB — scenes 19-21 (user), scene 20
- User approved scenes 12-18 viewing (with the IU-IZ fixes); chain 15 -> 16 -> 17 -> 18 -> gameplay confirmed.
- Scene 20 "That's why it looks like that." (Schulz, voice 77.54 starts as the shot changes, black 77.56-77.88): the
  subtitle clock runs ~0.55 s ahead here, so it came up on the previous shot before the black and was redrawn after it.
  RETIME (20, 10) = 78.45-79.10 (old 77.95-78.75 entry overridden). rec_s20_JB: previous shot clean, shown on Schulz
  ~78.36-79.05, then "Good!..." 79.16.
- test_JC: scene 22 box lines flashed twice: (1) 24.50 the box dropped for a frame (the picture's caption 地球滅亡まであと338日
  loads its tiles $1B4-$1C3/$24B-$255 there, which the box had borrowed) -> RESERVE scene22 $1B00-$1C7F, $2480-$25FF;
  (2) 24.93 the swap between the two box cues showed the caption for 2 frames -> one box cue 24.08-27.00
  "Until then, hurry, Yamato! / Only 338 days remain." rec_s22_JC: box steady 23.95-27.02, caption never visible.
- test_JE: scene 23 montage — each game caption (sprites, palette 1) showed 0.2-0.8 s before our '^#' box after every
  black and ~0.5 s after it. Found the caption sprite sets in program 15168 (breakpoint on the sprite unpacker $496F /
  SAT -> VRAM -> tools-free search work/sweep2/findset.py): glyph-pair set $234AC (VRAM $5000), デスラー機雷 $27A15 and
  マゼラニック ストリーム $2388F (VRAM $6000). tools/s23captions.py rewrites all three as blank sets (build step).
  rec_s23_JE: no Japanese at the start or end of any montage shot; boxes/labels unchanged; map and Domel shot fine.
  (The same approach could replace the boxes over the "N days" captions in scenes 8/13/17/22/26 and track 9.)

## "N days until Earth's destruction" captions removed, boxes dropped — builds test_JF / test_JG (2026-11-25)
- User: remove the game's 地球滅亡まであとN日 captions in scenes 8/13/17/22/26 (and the CD-audio track 9 departure scene)
  like scene 23, then drop the black boxes under those subtitles; scene 23 keeps its top labels without boxes.
- New build step tools/daycaptions.py (patches precomputed by work/sweep2/mkdaycap.py into tools/daycaptions.json,
  each checked against the original bytes; every identical copy of a set in the program is patched):
  - scene 8 (prog 5038): sprite set 0x3250D (dst $3000, 64 cells) is only the caption -> all cells blank.
  - track 9 (prog 2292): sprite set 0xA012 (dst $4000) cells 32-37, 48-53 blank (rest of the set kept).
  - scene 13 (7624) BG set 0x35E7D ($3000); scene 26 (16233) 0x168ED/0x188ED ($1000): text colour 11 pixels in BAT rows
    22-23 in-painted from the neighbours (starfield).
  - scene 17 (10860): caption baked into the three swirl animation frames (sets $1000-$6000: 0x28000, 0x292A1, 0x299B9,
    0x2AC7F, 0x2C000/0x2E000, 0x2D2F9/0x2F2F9); text colour 5 in-painted from the surrounding sea.
  - scene 22 (14268): set 0x9A70 ($5000) caption tiles filled with the surrounding space tile (index 2).
  Sets were found from caption-time VRAM (work/sweep2/s*cap.state; VRAM at state offset 298087) matched against decodes.
- '#' removed from those cues (voice_en.py, cdda_en.py track 9, scene 17's narration too); scene 23 '^#' -> '^'.
  subs.py: '^' without '#' is now a plain SPLIT (row 0 at the top, row 1 at the normal bottom position, no box);
  '^#' unchanged. NOTE: cue text comes from script/voice_subs.json -> rerun tools/write_en_srt.py after voice_en edits
  (test_JF missed this; test_JG has it).
- rec_JG_s08/s13/s17/s22/s23/s26/t09: no Japanese caption, no boxes, labels at the top in 23, no hang.

## Scene 23 flashes after blacks — builds test_JH / test_JI (2026-11-25)
- User (JG): "Planet Balan / she survived, nearing Balan." first came up partial ("she survived"), blinked off, then
  showed in full. rec_JG_s23b: shown partial 52.54-52.81, off 24 frames, full from 53.23. It was prepared during the
  black load 52.23-52.53 (previous cue cleared at 51.56), the load damaged it, and the engine redrew it.
  Same pattern, smaller, on "Space Fortress / in her path to Iscandar." (3 frames on, 6 off after the black ending 34.03).
- Fix: an invisible '<blank>' cue just after each black so the line is prepared after the load:
  (52.65 blank, line 53.05-55.15) and (34.10 blank, line 34.50-37.85). rec_JI_s23: both show once and stay
  (34.57, 53.50); no other blink in scene 23. Scanned rec_JG s08/s13/s17/s22/s26/t09 for the same blink: none.
- test_JI regression (user): a stray "ne:" (a second copy of the last cell of "And Gamilas was not alone:") above the line.
  Caused by the '<blank>' before "Space Fortress"; reverted that one (test_JJ). rec_JJ_s23: Alpha Star line back to
  normal (same pixel counts as JG), Planet Balan still clean. Known leftover: "Space Fortress / in her path to Iscandar."
  shows 3 frames, off 6, then stays (34.02-34.17), as before.
- User (JJ): "Space Fortress / in her path to Iscandar." came up 2-3 frames early over the Balanodon picture. The
  Balanodon picture stays to 34.07, black 34.07-34.17, fortress from 34.17; the line showed 34.02-34.07 and the black
  hid it. Start 34.2 -> 34.35 (test_JK). rec_JK_s23: shown from 34.22 on the fortress, steady; rest of 23 unchanged.

## Scene 28 "We must win and reach Iscandar." — builds test_JL / test_JM (2026-11-25)
- User: abrupt; he speaks from the start of the crew shot (voice 102.45-105.16, black 102.49-102.87, fade 104.96).
- JL (102.95-104.70): showed 3 frames on the previous shot before the black (clock ahead before the load).
- JM (103.30-104.70): rec_JM_s28 shows it 103.39-~104.87 on the crew shot only (was ~103.6-104.6). About 0.5 s after the
  shot appears is as early as it can go: any earlier start shows it on the previous shot before the black.

## Scene 29 chant — builds test_JN / test_JO (2026-11-25)
- User: time "Hail the Leader!" to the crowd's chant. Was one cue 34.74-42.66; now one per chant (voice 34.82-36.90,
  37.79-40.04, 40.81-42.94). JN kept the third over the black 41.28-41.68 (must not); JO shows it after the black only.
- rec_JO_s29: 34.62-36.89, 37.59-40.03, 42.10-43.28, each followed by a clear gap; rest of the scene unchanged.

## Scene 38 "I will explain the plan." — build test_JP (2026-11-25)
- User: shown on two shots. It was 28.36-30.53: on the crowd shot, held through the black 28.96-29.28 (freeze risk)
  and on into the planet. Voice 28.74-29.60. Now 29.40-30.60 -> rec_JP_s38: 29.54-30.93 on the planet shot only.

## Scene 38 lava shot: dotted sky + flashing "Volcanoes..." — engine fix, build test_JT (2026-11-25)
- User: "Volcanoes spew toxic gas" flashes; screenshot also showed orange dots all over the dark sky. The original game
  (jump_jp/scene38, JP disc) has a plain sky; with no cue there (test_JS) ours was plain too.
- Cause (trace log): our engine set a VDC address with ST0 #1 + two data bytes; the scene's raster (RCR) interrupt
  landed between the bytes and on exit re-selected the register held in the game's shadow $4A (VWR), so our second
  byte became a VRAM write at the game's write address ($1000 = the sky tile $100).
- Fix (tools/subs.py, every scene): each ST0 in the engine first sets $4A to the same register (STZ/SMB, A kept);
  FRAME and POST save/restore $4A around themselves. The 'scene38' RESERVE of $1000-$107F (test_JR try) kept;
  "Volcanoes..." back at 76.70/78.60.
- rec_JT_s38: sky plain, both volcano lines steady (76.49-78.17, 78.19-80.08), scene runs into 39. rec_JT_t09 fine.
  Other scenes not re-recorded yet on JT.
- User (JT): "As you know, Gamilas does / not have long left to live" showed a few frames on the hollow-planet shot
  before the black 64.91-65.11. Start 65.16 -> 65.50 (two pages kept). rec_JU_s38: first shows 65.63 on Dessler's
  shot only; "as a planet." 68.33-69.75; rest unchanged (build test_JU).
- User (JU): "Plus, the coastal batteries / will drop depth charges." drops too soon. End 139.75 -> 140.15 (test_JV):
  rec_JV_s38 shows it 138.07-139.64 (was to 139.24); the battery shot ends at the black 139.92, so ~0.3 s of margin.

## Scene 42 "Fire!" — build test_JW (2026-11-25)
- User: does anyone say "Fire!" when the gun is fired? Whisper (sherpa-onnx turbo, cloud workspace /root/asr) on
  38-49 s: "...話し合いによる地球との共存の道を、どうぞ! ぐっ、ぐっ!" - the どうぞ ends Hyss's plea; then only his
  grunts. "Fire!" removed; Hyss's line now ends "..., I beg you!". rec_JW_s42: plea 40.32-44.64 (two pages), no
  "Fire!", gunshot flash 45.98.

## Scene 43 "Come on, let's go. To Iscandar." — build test_JX (2026-11-25)
- User: shows on the black before its shot. It came up during the black 110.29-110.91 (also a freeze risk).
  RETIME (43,26) = (111.55, 112.90). rec_JX_s43: on the Kodai/Yuki shot only (~111.1-112.9), off before the black 113.04.
- User: "Main engine, forward and up!" on two shots - said twice? Whisper: said once ("…全速発進、メインエンジン…前進上昇"),
  starting at the end of Kodai's close-up and finishing on the bridge. It was held across the black 116.23-116.48.
  RETIME (43,28) = (116.85, 118.76) (test_JY): rec_JY_s43 shows it on the bridge shot only.

## Scene 47 "Did you think I was dead?" — build test_JZ (2026-11-25)
- User: a couple of frames early. It showed 8 frames on Kodai's shot before the cut 25.05. 25.05 -> 25.35 (end 26.70):
  rec_JZ_s47 shows it from 25.21 on Dessler's shot; voice 25.90.
- User: "What?" sits on Kodai's shot and Dessler's. It was held across the black 38.04-38.21. RETIME (47,4) =
  (37.30, 37.70) (test_KA): rec_KA_s47 shows it 37.12-37.94 on Kodai's shot only (cut 38.02).

## Ending credits layout — build test_KB (2026-11-25)
- User: credits lines all over the place. Rows were role on the left and name pushed right against the edge, so the
  names' left edges wandered; "Recording" and "Avaco Creative Studio" sat on two rows; Miyauchi showed before Sound FX.
- tools/extras.py: names left-aligned in one column (cast: role col 0, name col 15; staff: role col 0, name col 13);
  "Recording  Avaco Creative / Studio" and "Supervision  West Cape / Corporation" wrap onto the game's gapless next
  row; the scroll's line table (224 words before the credits) now shows Sound FX (row 35) before Miyauchi (row 36).
- rec_KB_cred: columns line up through the whole scroll. Still Japanese: the closing 完 ("The End") graphic.
- Credits spacing: the big gaps around CAST / STAFF come from the game's own scroll table (unchanged); left as-is.

## "The End" under 完 — build test_KC (2026-11-25)
- User: keep the kanji, add an English "The End" under it. tools/theend.py: the screen comes from the $4510 list at
  program 34596 $7055 (op 3 map $8851, op 1 tiles $8910 -> VRAM $5000). New tiles ($531-$54D, "The End" in Caladea
  Bold 22, colour 1 like the kanji) and a new map are written to the program's blank space at bank $69 $8C80 and the
  list's two pointers moved there. Checked in Geargrafx (test_KC): 完 with "The End" centred below.

## Intro flicker after the $4A change — build test_KD (2026-11-25)
- User: many intro lines flicker (test_KC). Compared with rec_t5_HR (before the $4A change): KC 525 on/off changes and
  129 blinks (one stretch on/off every frame ~28-32 s), HR 60 changes / 4 short gaps. The engine-wide st0_shadow
  (test_JT) caused it.
- Fix: subs.SHADOW = {'scene38', 'scene39'}: only those engines keep $4A (st0_shadow + FRAME/POST save/restore);
  every other scene is back to the pre-JT engine. rec_KD_intro: 55 changes, the same 4 short gaps as HR (all of them
  changes between two lines, not blinks within one).
- User (KD): intro "demanding that the people / of Earth become slaves." shows on the planet-bomb shot, blinks off at
  the white flash and comes back on the mushroom cloud. cdda_en track 5 end 87.80 -> 87.25 (test_KE): rec_KE_intro
  shows it to ~87.4 only, nothing on the mushroom cloud.
- test_KE trim (end 87.25) -> user: mushroom-cloud sky full of dots, "As the Earth Defense Force..." blinked once and
  never came back. Same race as scene 38 (tile $100 got SAT-address words), hit by the changed timing.
- test_KF: address sets with interrupts off in the intro (SEIADDR) cured the dots but the pictures fell ~1.5 s behind
  the narration around 80-95 s -> dropped (SEIADDR empty).
- test_KG: end 87.45. rec_KG_intro: the line ends on the white flash, nothing on the mushroom cloud, the sky clean,
  "As the Earth Defense Force" steady; 70-odd on/off changes over the intro (line changes only).
  NOTE: the intro's raster race is timing luck; any retime around 85-95 s needs a recording check.
- test_KH: intro logo fold-in redrawn in English (tools/introfold.py). rec_KH_fold: "SPACE BATTLESHIP / YAMATO" swings
  up through all 6 frames and settles; no Japanese frames left. Title screen untouched (its blinds reveal was already English).

## Mission 3 blank page + "Fighters left: ??!" — build test_KI (2026-11-25)
- Msg 84 (Kodai: 艦長！あんな艦隊、いっきに{P}たたきつぶしてやりましょう！！) had its whole English on page 1 and a blank
  page 2 -> empty box. Now "Captain! That fleet..." / "Let's crush it|in one go!!".
- "Fighters left: ??!" (msg 50) and two other numbers were never filled in: the game writes them by calling the digit
  routine at +$0B ($60FB, or $6100 in the two programs where it sits at $60F5) to reuse the number it just converted.
  numfix.py's replacement had no code at +$0B, so those calls ran from the middle of an instruction and wrote stray
  bytes. The new routine (45 bytes) has a proper second entry at +$0B (X = cells-1, digits kept in $04/$05).
  Checked in the simulator (0 / 3 / 12 then the +$0B call). Not yet seen in the game.

## Analyzer direction words — build test_KJ (2026-11-26)
- User (Episode 8, 2nd mission): analyzer showed 西 / 北西 in "?? DIRECTION: SIGNAL DETECTED." The direction is copied
  at run time from a table of 8 Shift-JIS words in program 30084 ($87D5 pointers, $87E5 strings, copy $880D).
- tools/bearing.py: words -> N/NE/E/SE/S/SW/W/NW (4 bytes each, same table space); copy target moved from the
  message start to its placeholder ($8798/$879C immediates: $BE8D -> $BEAE). Message 249 now
  "SIGNAL DETECTED. / BEARING: ??" (translations.MOVED lets the placeholder move). Checked on the disc image;
  not yet seen in the game.
- Same build: msg 284 (analyzer "SEARCHING. PLEASE KEEP QUIET.") was laid out for a 12-cell box (no padding in the
  Japanese to tell) but shows in the 10-cell side box, so it broke mid-word. W_OVERRIDE 284 = 10, lines
  "...................." / "SEARCHING." / "PLEASE KEEP QUIET.". 44 other messages also had no padding to tell the
  box width (defaulted to 12); not changed - flag any that break mid-word.

## Gameplay voice clips subtitled — build test_KK (2026-11-26)
- Two Wave-Motion Gun firing clips are played by gameplay programs, not scenes: program 30084 (Episode 8, 2nd
  section; sector 30839, 90 sectors) and 17222 (Episode 6, 2nd section; sector 17881, 82 sectors), both as sound 6
  through the resident sound routine $4417 (LDA #6 / JSR $4417 at $8361 / $9710). Found from the sound tables.
- subs.py GAME_CLIPS: the scene engine (LITE, no borrowing) wraps that JSR. The stub calls $4417 before mapping our
  banks (the routine reads its table through $A000/$C000; with our banks mapped it retried AD_CPLAY forever).
  Variables at $3C00-$3DFF (GAMEBSS); banks limited to card RAM $68-$7E (the CD-RAM banks are reused). Y 112 (over
  the bulkhead band). Cues in tools/game_clips_en.py (Whisper wording, to be checked by ear).
- Checked: Episode 8 (rec_KK_ep8b, from the user's state with the KK program patched in): all 4 lines on the bulkhead,
  in time, gone before the firing cutscene, which then plays normally. Episode 6: built, NOT seen.
- Same build: gameplay-clip lines moved to the cutscene subtitle height (Y_GAME = Y_SCREEN, user) and centred for
  the 256-px gameplay screen (sprite x +16; cutscenes are 224 px). User: "looks outstanding". Episode 6 still unseen.

## Intro mushroom-cloud sky corruption after v1.0 — build test_KR (2026-11-27)
- User (v1.0 / test_KK, played from boot): mushroom-cloud shot with a grid of "fire" tiles over the sky
  (state: test_KK/corrupted mushroom cloud.state). Sky tile $100 held $57E0 $0FE0 $0FD4 $0FD4 $0F80 $0F80 $0F2C: our
  SAT-entry addresses (SATB $0F00 + 4n) written as pixel data.
- Cause: the intro's frame code overruns into the next vblank. That nested IRQ ($6F set) takes the skip path and
  leaves through $40F8 LDA $4A / STA $0000, re-selecting the game's VDC register (2). POST runs after the game's CLI, so
  landing between our ST0 #0 and the two address bytes made them VRAM writes at the game's write address. KG's retime
  only dodged it on the jump-state timing.
- Tried (recorded from work/intro_t5_KK.state = jump/intro_t5 with KK's CRC; pictures compared with rec_KK_intro):
  KL interrupts off around each address set + $4A=2 in POST -> pictures 3.7 s late; KM $4A=2 only -> same timing;
  KN interrupts off only -> late; KO same cycles without SEI -> late (it is cycle cost, not the masking: the intro
  has no spare time); KP PC-checking hook on $40FA -> 0.8 s late.
- Fix (tools/subs.py POSTREG = {'track05','track06'}): for the duration of POST the skip path's STA $0000 becomes
  STA $2100 (one byte, $40FC = $21 / back to $00), so a nested IRQ leaves our selected register alone. That path
  writes no VDC register itself (palette fades $4600/$46AC/$47ED/$48EE, random $5260, sound $8AC5).
- rec_KR_intro vs rec_KK_intro: every shot change within 1 frame, 72 vs 73 subtitle changes.
- Stress test (env STRESS=1: a ~1000-cycle delay inside every address set, so nested IRQs land in them all the time):
  test_KS (no fix) -> dashed lines over the Gamilas planet, blocks on the city shot, subtitle engine broken;
  test_KT (fix) -> planet, red surface, city, Earth all clean, subtitles shown.
- User asked about lines on the left buildings of the city shot: JP disc (jump_jp/intro_t5.state, new) frame vs KR:
  0 pixels differ - original art.

## Intro retimed for a run from boot — build test_KW (2026-11-27)
- User (on KR, from boot): "faced its final days." over the galaxy fade and the planet; "The oceans had boiled away,"
  over the planet and the red surface. Same in v1.0/KK from boot (rec_KK_bootintro = rec_KR_bootintro frame for frame):
  the intro had been timed on jump states (work/jump/intro_t5), where the pictures fall up to ~1 s apart from a boot.
- New: work/boot_5012.state (KR booted, run+run, 5012 frames: the attract credits, before the narration program loads;
  the narration starts by itself after the title idles). work/boot_scan.py maps the shown lines and the blacks/cuts of
  a recording to track time (origins: t5 19.38 s, t6 136.62 s into a recording from boot_5012); work/flash_scan.py
  lists anything in the subtitle band for under 0.25 s.
- cdda_en (track s): t5 "faced its final days." 33.70-35.00 (black 33.21-33.59); "The oceans had boiled away," 38.45-39.75
  (shows from ~38.8: no prep during the load) and "and all life..." 39.85-41.60; "The year is 2199." 62.95-64.70;
  "Humanity went underground..." 80.45-82.45 (cut 80.37); "but the Gamilas..." ends 85.05 (explosion shot 85.23, a
  line clears ~0.15 s after its end); "its last hope..." 96.65 (black 95.00-96.56; it blinked in the black on KR).
  t6 "awaited them on Iscandar." 31.65 (cut 31.55); "the Defense Force began work..." 42.10 (the load at 41.36 drew over
  it: fragments + blink on KR/v1.0).
- rec_KW_bootfull: every line on its own shot (contact sheets checked), flash_scan: none. The white-flash shots (planet
  bomb 83.7-85.2, Iscandar's light t6 20.7-21.8) are one shot fading to white: lines left across them.

## Mushroom cloud replaced by a slid picture; KR's fix incomplete — build test_KY (2026-11-27)
- User (KW, from boot): after the mushroom cloud a "fried" picture (orange arc, blue disc, pink blob, rocks) with lines
  through it; "As the Earth Defense Force lost its strength," too short. JP from boot (jump_jp/boot_5012.state, new;
  rec_JP_bootfull2): mushroom cloud to the black, then the fleet - that picture is never shown. KR/KW from boot: BXR
  (VDC $07) = $0311 instead of $0010: the screen slid 768 px onto an old picture's tiles. Jump-state runs never show it
  (all earlier intro checks were on jump states).
- Cause: the mushroom shot runs a raster IRQ on every line (CR $CC: bit 2; shadow $4B) - the shimmer: $4E69 sets RCR,
  writes BXR's LOW byte only, leaves through $40F8 (LDA $4A / STA $0000). KR skipped that re-select during POST, so
  BXR stayed selected and our next high byte became BXR's. In v1.0 the re-select (to 2) landed in our address sets:
  the dotted sky the user first reported (reproduced from boot: KK at 6700 frames from boot_5012).
- Fix (subs.py POST wrapper for track05/06): if $4B bit 2 (raster on) POST runs with interrupts off (as track 9);
  otherwise the KR one-byte change (only the vblank skip path can come in, and it touches no VDC register).
- CDDA_BLACKS track 5 / track 6 (to 72 s) replaced with values from boot (the build check now warns on the prepare
  window of several lines near blacks - the same as v1.0's lines on a boot run; runtime clean).
- cdda_en t5 "As the Earth Defense Force..." 91.65-94.10 (user: too quick; the mushroom shows to ~94.7 from boot).
- New check work/vs_jp.py: every frame of ours (picture rows, subtitle band out) must have a near-identical JP frame
  within +-1.5 s. rec_KW_bootfull: frames 6624-6849 flagged (the slid picture); rec_KY_bootfull: 13000/13000 matched;
  flash_scan none. Mushroom shot vs JP: same picture, shimmer phase slightly different (late raster lines while POST
  has interrupts off), no tears.
