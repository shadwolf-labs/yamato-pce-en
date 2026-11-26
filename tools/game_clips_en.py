"""English subtitles for the two voice clips played during gameplay (the Wave-Motion Gun firing sequences).
Not story scenes: the gameplay program plays them through the resident sound routine ($4417, sound 6), so
subs.py hooks that call (GAME_CLIPS). Times: seconds from the start of the clip. Wording from Whisper
(sherpa-onnx turbo, ja) on 3-7 s windows - to be checked by ear (marked ??)."""
# Episode 8, 2nd gameplay section (program 30084): after "FOUND IT!! UNDERSEA VOLCANIC VEIN!"
# clip sector 30839, 90 sectors (23.0 s). Speech bursts (0.1 s): 0-3.2, 10.1-12.6, 13.6-17.2, 18.2-19.0
EP8 = [(0.00, 3.40, "Energy charge 100%!_All hands, clear the area!"),     # エネルギー充填100%！ 全員退避よし！ ??
       (9.90, 12.80, "Energy charge 110%... 120%!"),                       # ??
       (13.40, 17.40, "Correcting for target..."),                         # 目標(誤差)修正 ... ??
       (18.00, 19.80, "Fire!")]
# Episode 6, 2nd gameplay section (program 17222): clip sector 17881, 82 sectors (21.0 s)
EP6 = [(0.00, 2.40, "Target dead ahead, 8,000 meters!"),                   # 目標前方8000メートル ??
       (2.50, 6.00, "Energy charge 120%!_Energy charge ready!"),          # エネルギー充填120%！ エネルギー充填よし！
       (6.10, 8.10, "Right! 10 seconds to firing!"),                       # よし！ 発射10秒前！
       (8.20, 10.60, "Brace for shock and flash!"),                        # 対ショック、対閃光防御！ ??
       (12.90, 13.60, "5..."), (13.60, 14.40, "4..."), (14.40, 15.20, "3..."),
       (15.20, 16.00, "2..."), (16.00, 16.80, "1..."),
       (16.80, 18.40, "Fire!")]
GAME = {30084: EP8, 17222: EP6}
