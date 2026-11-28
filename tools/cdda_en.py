"""English subtitles for the CD audio tracks that carry voice (intro narration, ending dialogue).
Times are seconds from the start of the track. Intro (tracks 5/6) retimed against a run from boot (test_KU,
work/boot_5012.state): jump-state pictures run up to ~1 s apart from boot.
Times are seconds from the start of the track (from the user's Whisper .srt, voice_clips/trackNN.srt).
Whisper misreadings corrected: 遊星爆弾 (planet bombs), 大マゼラン星雲, 干上がった, 佐渡先生, ヤマト捕捉, デスラー砲,
回避失敗, まっしぐら. Dropped: "ご視聴ありがとうございました" (Whisper's stock line over music at track ends) and the
lines marked ?? below until confirmed by ear."""
CDDA = {
 5: [(6.80, 10.45, "The endless universe:_a silent world of light."),   # voice 6.80/10.10; black 10.71-12.56
     (13.40, 15.95, "Some stars die,_while others are born."),
     (17.70, 19.60, "The universe is alive."),
     (25.25, 28.95, "Our galaxy, home to our sun,_is teeming with life too."),   # (voice 24.35: black 23.22-24.41)
     (30.25, 31.90, "But now, the Earth"),                 # black 32.13
     (33.70, 35.00, "faced its final days."),            # boot: black 33.21-33.59 (galaxy -> planet)
     (38.45, 39.75, "The oceans had boiled away,"),     # boot: black 37.88-38.33, red surface 38.35         # (voice 37.35: black 36.50-36.97)
     (39.85, 41.60, "and all life on the surface_had perished."),   # (oceans shows from ~38.8: no prep during the load)
     (42.40, 45.00, "The few surviving humans_had fled underground,"),
     (45.10, 48.10, "barely clinging to life."),
     (62.95, 64.70, "The year is 2199."),                # boot: black 62.17-62.86
     (65.50, 68.90, "From the Large Magellanic_Cloud beyond our galaxy,"),
     (69.00, 72.80, "the Gamilas set up_a forward base on Pluto"),
     (73.50, 77.90, "and attacked Earth at random_with planet bombs."),       # black 78.58
     (80.45, 82.45, "Humanity went underground_and fought desperately,"),   # boot: black 79.96-80.36, cut 80.37     # (voice 78.95)
     (82.90, 85.05, "but the Gamilas attacked_without mercy,"),   # boot: explosion shot 85.23 (clears ~0.15 s after the end)
     (85.50, 87.45, "demanding that the people_of Earth become slaves."),     # load at 88.1-88.9; was to 87.80: blinked off at ~87.5 and came back onto the mushroom cloud (user)
     (91.65, 94.10, "As the Earth Defense Force_lost its strength,"),   # boot: mushroom cloud to ~94.7 (user: went too quickly)         # cut 93.2, black 93.56-94.91
     (96.65, 99.20, "its last hope was_the Earth Defense Fleet."),   # boot: black 95.00-96.56
     (99.65, 102.30, "But before the mighty_Gamilas fleet,"),
     (102.65, 107.30, "the fleet was driven to the_brink of annihilation.")],
 6: [(1.50, 5.90, "The planet bombs' radiation_had polluted the surface,"),
     (6.00, 8.40, "and was seeping underground."),
     (9.40, 11.90, "No healthy land_remained on Earth."),
     (12.00, 15.30, "Humanity could only_wait for extinction."),       # black 15.58
     (19.20, 21.15, "Then, from planet Iscandar,"),                    # (voice 18.55 "Then": black 18.17); load 21.75
     (22.90, 25.20, "in the same Magellanic Cloud_as Gamilas,"),
     (25.30, 27.10, "Queen Starsha sent humanity_a message of salvation."),   # black 27.34
     (29.65, 31.35, "A radiation remover,_the Cosmo DNA,"),           # cut 31.46
     (31.65, 34.95, "awaited them on Iscandar."),                      # black 35.2
     (37.10, 41.10, "Using Iscandar's plans for_a Wave-Motion Engine,"),   # cut 41.27
     (42.10, 45.00, "the Defense Force began work_on a final space battleship."),   # boot: load at 41.36 drew over a line shown before ~42.0 (fragments + blink)   # black 45.28
     (46.40, 49.85, "On the seabed off Kyushu,_drained by the planet bombs,"),
     (50.20, 54.95, "the battleship Yamato became_the Space Battleship Yamato,"),   # cut (load) 55.29
     (57.75, 60.00, "bound for Iscandar,_148,000 light-years away."),  # (voice 54.6: black 56.09-56.92)
     (67.60, 71.30, "Hearing of this, Gamilas_sought to destroy the Yamato"),   # black 71.57
     (72.75, 74.80, "before it could move,_and sent a fast carrier.")],
 7: [(2.34, 8.30, "Dr. Sado, would you leave_me alone for a while?"),     # ends before the black at 8.59
     (9.70, 12.16, "Thank you, Dr. Sado."),           # (voice 9.51: nothing prepared during the black at 8.59)
     (17.48, 19.40, "Earth..."),                       # window shot
     (19.70, 20.95, "Everything..."),                  # ends before the cut to Okita's close-up at 21.16
     (21.25, 22.40, "how I miss it all...")],
     # ?? 44.26-48.32 "私は彼らを忘れられない… 私は彼らを失った" - looks like Whisper over music; confirm by ear
 8: [(4.90, 5.45, "It's Earth!"),                        # shot cuts (track s): 5.81 6.07 10.55 16.26 21.47 24.15 28.42 31.84 35.05 36.23 ...
     (7.46, 8.46, "It's Earth!"),
     (8.52, 9.72, "Earth is coming into view!"),
     (19.66, 21.25, "Yamato sighted, 100,000 km ahead!"),   # bridge shot ends 21.47
     (22.06, 23.84, "Good. Ready the Dessler Cannon."),
     (24.25, 25.08, "Sir!"),                               # after the cut at 24.15
     (32.66, 33.90, "Feel my wrath, Yamato!"),             # (voice 32.18: nothing may be prepared during the black at 31.64)
     (34.10, 34.75, "The one who laughs last_will be me!"),   # ends before the black at 35.05; the next shot is too short
     (41.94, 43.25, "Huh?! Powerful energy_incoming!"),   # radar shot 41.09-43.49 ("Huh!" + the next line)
     (44.66, 45.55, "It's the enemy's Wave-Motion Gun!"),  # beam shot ends 45.78
     (48.36, 48.95, "Full-speed evasion!"),               # (voice 47.74: black at 47.25)
     (49.24, 50.05, "Evasion failed!"),                    # shot ends 50.34
     (52.86, 55.45, "Energy wave, 10,000 km away!_We can't avoid it!"),   # one shot 52.51-55.72
     # (Whisper's 66-74 s line is music: checked by ASR)
     (78.68, 79.56, "We did it!"),
     (79.58, 80.94, "The Dessler Cannon exploded!"),
     (81.34, 81.95, "But how?"),                           # shot ends 82.21
     (83.30, 86.50, "The Gamilas reflector gun_on Pluto gave me a hint,"),
     (86.50, 89.80, "so I secretly built space_magnetic plating. It worked!"),
     (90.40, 92.25, "And the engine room repairs are done too."),   # (a short gap before the next line: ended part-drawn at 92.44)
     (92.68, 94.15, "Shima, pick up the pace,_straight for Earth!"),     # shot ends 94.41
     (95.36, 96.78, "Full speed ahead, to Earth!")],     # (voice 95.04: black at 94.41)
 9: [(19.05, 21.20, "The Space Battleship Yamato_set out on a journey"),   # (voice 18.12: black 17.94-18.19)
     (21.30, 23.30, "no one had ever made before:"),
     (23.40, 25.40, "a round trip of_296,000 light-years."),
     (25.86, 28.20, "With humanity's future_at stake,"),
     (28.30, 31.00, "the Space Battleship Yamato_heads for Iscandar."),
     (31.64, 34.30, "But the time left is limited."),
     (34.88, 36.90, "The fate of Earth:_only 363 days remain."),
     (37.10, 42.25, "Only 363 days remain until_Earth's destruction.")],   # box over the picture's caption 地球滅亡まであと363日 (fades in 37.1, out by 42.4; the voice repeats "363 days" at 38.84)
}
