# Progress

## 2026-12-20 First survey
- Read the earlier projects' guides and notes (Yamato PSX x3, Macross Plus, VF-X / VF-X2, Gatchaman, Ranma,
  Tatsunoko Fight). Copied tools/disc.py, xasplit.py, redux.py + redux/ (from Macross Plus); new tools/paths.py.
- Disc checked against the Redump DAT: exact match. All files extracted to work/disc.
- Found: story text is plain Shift-JIS in DATA.DAT scenario scripts (1,301 messages, ~24,300 characters);
  per-scene character lists; memory-card text in GRP_ADV.BIN; menus/title already English.
- Voice: 208 stage XA clips, ~95 min of speech; ~57 min is the voiced adventure text, ~36 min (~650 lines)
  has no text on screen -> voice subtitles needed. Movies: only the opening has speech; the staff roll is
  Japanese burned into the video.
- Game boots and plays in PCSX-Redux (--bios us): reached the first scenario's dialogue (captures/nav3).
- Didn't work yet: finding the glyph source (Krom2RawAdd not called directly; entry 316 is not a 12x12 font).
- The anime-whisper / kotoba venv used in Gatchaman PS2 / VF-X2 is gone: to reinstall in work/asr/venv.
- User (2026-12-20): plan agreed; no git until the end; names = English releases' spellings, "Ohta".
Next: phase 1 (identical rebuild, DATA.DAT repack, find the font drawer).

## 2026-12-20 Adventure script in English (phase 1-3)
- Finished: tools/script.py (dump/rebuild scripts), tools/font6.py + tools/insert.py (two letters per glyph,
  per-scene lists and sheets), tools/fitcheck.py, tools/plates.py (English name plates), docs/translation_brief.md.
- All 916 non-empty adventure messages translated (317 by me, 318-340 by five helpers, checked by fitcheck).
- Test disc test_t6: whole script + name plates. Checked in PCSX-Redux from power-on: scene 317 and the start of
  318 read correctly in English, long messages scroll, moved sheets load, plates look like the originals.
- Learned: save states keep the old DATA.DAT index (test from power-on); the game wraps at 19 cells.
- Didn't work: replacing all plate palettes with one (the bar strip uses them) - now colours are mapped instead.
- Not yet checked on screen: scenes 319-340 (need routes through the game), DuckStation.
- For the user: plate names and the "Sea House" choice (docs/DECISIONS.md); helpers' uncertain lines are
  listed in docs/review_notes.md.
Next: survey the remaining Japanese (laptop hub pictures, disclaimer, memory card), stage voice subtitles, movies.

## 2026-12-20 Pictures, part 1
- Surveyed every picture (type-2 VRAM blocks: tools/timview.py-like sheets in captures/t2img; type-1 TIMs:
  tools/timview.py -> captures/t1img). Japanese pictures to do are listed in NOTES.md ("Pictures with Japanese").
- Done (tools/pics.py, in test_t7): 11 episode title cards, disclaimer, save prompt (L.O.S rings),
  "SV2 DATA LIBRARY" window, the 無も無かりき無から card. Checked in Redux: disclaimer, library window, episode 0
  card. Save prompt and text card not yet seen on screen.
- Fonts copied from Macross Plus with their licences (DejaVu, Cabin) + DejaVu Serif Bold.

## 2026-12-20 Newspapers, voice clips
- Newspapers 574-585 and the assignment letter 656 redrawn (script/pictures/newspapers.json from a helper:
  115 headline boxes + English; tools/pics.py fits each headline, rotating tall columns). Not yet seen in game.
- Voice: found the XA clip tables (XADT) and the player; 1,470 clips cut exactly (work/audio/clips); 883 are
  dialogue with text, the rest play in stages without text. Whisper large-v2 on every clip running
  (work/asr/clips_v2). Stage 0 reached in Redux (captures/stg0/endstate.sstate, original disc).
- Next: in-stage voice subtitles (plan in NOTES.md "Voice clips"), then movies (MOV_P_OP narration, ROLL_S).

## 2026-12-20 Voice subtitles in stages, movies, title, results, staff roll
- In-stage voice subtitles (tools/voicesubs.py): checked in Redux and DuckStation from power-on (test label
  "[230_077]" in the stage 0 intro, test line in battle). Text still to write (script/voices.tsv; only a test row).
- Opening movie narration (tools/moviesubs.py, script/movies.json): 5 English cards, checked in Redux and
  DuckStation. Title screen: "Translation by shadwolf-labs" (Redux + DuckStation).
- Staff roll (ROLL_S): all 43 Japanese credit blocks covered by scrolling English boxes (script/roll.tsv).
  Scroll follows the movie's own frame number (exact at any CD speed): (11 x frame - 4605) / 15 lines.
  Checked in Redux (188 shots, every 40 frames: no Japanese left except faint dots) and DuckStation.
  Test-only switch PAT_MOVIETEST=4 plays the roll at power-on (never in a release build).
- Results screen labels drawn (preview only, not yet seen in a game).
- DuckStation tooling: ds_run.ps1 -KeyboardPad (the shared settings bind pad 1 to a game controller; the switch
  rebinds it to keys for the run and restores settings.ini); shots now use DuckStation's own screenshot key (the
  window can be minimised, which made window pictures blank).
- Learned: the movie's frame counter runs ~10 frames ahead of the picture on screen (7 roll lines).
- Didn't work: margins of 3 and 5 pixels (the movie's compression ripples showed); 8 does.
- For the user to check (staff roll name readings, no furigana in the game): 上石竜広 Tatsuhiro Ageishi,
  金高成起 Shigeki Kanetaka, 菅一徳 Kazunori Suga, 茂木早誉 Sayo Motegi, 石川貴芳 Takayoshi Ishikawa,
  岩品新 Arata Iwashina, 三本隆二 Ryuji Mitsumoto, 佐藤九二寿 Kunihisa Sato, 勇英理 Eri Isami,
  赤上雄太 Yuta Akagami, 市万田千恵子 Chieko Ichimanda. Others are well-known staff/actors.
- Next: write the in-stage voice subtitles (Whisper large-v2 done on ~330 of 524 clips), memory-card messages,
  mission stamps, briefing cards; results screen check in game.

## 2026-12-20 Memory-card messages
- All 24 memory-card strings in English (tools/mcard.py), drawn in 8-pixel letters (31 a line) instead of the
  16-pixel full-width ones. Checked in Redux and DuckStation on the LOAD screen ("Slot 1"/"Slot 2", "There is
  no memory card in Slot 1.", "The memory card in Slot 1 has no save data."). Save flow not seen yet.
- Test discs now: test_t12 (everything, release-like), test_t11s (voice clip labels), test_mt4 (staff roll at
  power-on). Older ones deleted.

## 2026-12-20 Stage voice subtitles, stamps, briefing captions
- Voice: anime-whisper run on all 587 stage clips without a text box (work/asr/clips_anime); inputs per table in
  work/voice_in (tools/voiceprep.py); subtitles in script/voices/TTT.tsv, checked by tools/voicecheck.py
  (widths, timing, reading speed). Done: 229-231 (me), 232-236 and 241 (helpers). 237-240: helper running.
  Unsure lines of 232-236 re-heard with kotoba-whisper (work/asr/clips_kotoba): most choices confirmed, three
  changed (233_002, 235_090, 235_096). Learned: large-v2 is good on long speeches and invents stock YouTube
  phrases on shouts; anime-whisper is the reverse; kotoba is a good tie-breaker.
- Pictures (tools/pics.py): mission stamps (sheet 294: MISSION / START / COMPLETE / SUBDUED / SECURED / PASSED /
  FAILED), results caption COLLATERAL DAMAGE (sheet 295), English place banners on the 13 briefing cards.
  Test disc test_t13 built. Maker names 篠原/菱井 on the cards left as logos (DECISIONS.md).
- Didn't work: starting a stage run from an old build's save state on the new disc crashes (the state holds
  the old program and disc index): states must be made again from power-on for every build.
- All 13 stage voice tables now have English (655 cards; script/voices/*.tsv, 0 checker problems); blocks are
  12-17 KB per table (stage 0 has 342 KB free). Uncertain lines for the user: docs/review_notes.md.
- test_t15 (everything, release-like). Checked in Redux from power-on through scene 317 into stage 0:
  "MISSION START" stamp in English (red and in the teal fade-out), stage voice subtitles show ("Well, go easy
  on me." in the intro, "Damn, you're good!" in the fight). First try had the two words touching: each stamp
  word now keeps 6 px clear on each side. The t14 state (captures/t14a/endstate.sstate) still fits t15 (only the
  stamp sheet differs): reuse it while builds change only pictures in place.
- Test discs now: test_t15 (everything), test_t11s (voice clip labels), test_mt4 (staff roll at power-on).
- Not yet seen in a game: results screen (COLLATERAL DAMAGE + labels), briefing-card banners (stage 1 onwards),
  the other stamps (COMPLETE, FAILED ...), newspapers, save-flow messages; DuckStation run of this build.
Next: play stage 0 through to its results screen (needs a better pad plan than button mashing), then the
briefing card of stage 1; DuckStation check of t15.
- Stage 0 played to the end in Redux (t15, button mashing until the clock ran out): "MISSION FAILED" stamp,
  results screen ("COLLATERAL DAMAGE", rank, labels) and "RETRY? Yes/No" all in English
  (captures/pics2/results_game.png; state captures/t15end/after.sstate = the retry question).
- Didn't work: getting past stage 0 by script (mashing never wins; DOWN on the RETRY box didn't register, so
  it retried). Stage 1+ (briefing-card banners, COMPLETE/SUBDUED/SECURED/PASSED stamps, later voice tables)
  need real play or a memory-card save from further in the game.
- For the user: a memory-card save from later in the game (or a playthrough in DuckStation of test_t15) would
  let the briefing cards and later stages be checked; review the uncertain voice lines (docs/review_notes.md).

## 2026-12-20 Babylon, maker names, reaching later stages without a save
- User: no save available; 238_001 island = Babylon (done: "Babylon Island"); maker names in English (done:
  SHINOHARA / HISHII in the card header style, pics.MAKERS). test_t16 = everything.
- New test switch PAT_JUMP=a,m,b (insert.py, TEST ONLY): scenario 317's closing command 63 (a, mode, b) is
  replaced. Scenario endings: 317 = (825, 2, 825) go to scene 318; 318 = (902, 3, 826) stage 0 then 319;
  320 = (904, 3, 828) stage 1 then 321 -> stage k is 902 + 2k (likely), the scene after it 507 + scenario.
  test_j1 (PAT_JUMP=904,3,828) goes from scene 317 straight into stage 1: checked in Redux - the briefing card
  reads "SHINOHARA AV-98T / DORFAN" in the game's own style, stage 1 voice subtitles show ("Attention, Tyrant
  pilot!", "Unit 3, there are lots of parked cars around you.", "He shows no sign of giving up.").
- test_j2 (t16 + PAT_JUMP=827,2,827: scene 317 jumps to scene 320, the story scene before stage 1). Checked in
  Redux through scene 320 (episode card "EPISODE 1 / SV2, Division 2", English dialogue) into stage 1: the
  briefing map's place banner reads "YOKOHAMA BAY BRIDGE" (the two halves join correctly), the target card
  "HISHII HL-96 / TYRANT 2000", MISSION START and the stage 1 subtitles all show (captures/pics2/j2_banner.png).
  Scene codes: 507 + scenario number (scene 320 = 827); stages: 902 + 2k probably (stage 1 = 904).
- Test discs now: test_t16 (everything), test_j2 (jump to scene 320), test_t11s, test_mt4.
Next: same jump method for later stages (other banners/cards, COMPLETE/SUBDUED/SECURED stamps need a won stage).
- test_j3 (PAT_JUMP=829,2,829: jump to scene 322 -> stage 2), checked in Redux: episode card "EPISODE 2 /
  Protect the Supply Line!", scene 322 in English, map banner "SHANGHAI-TEI RESTAURANT", stage 2 briefing voice
  subtitles (two-line cards read well), Boxer card, MISSION START (captures/pics2/j3_banner.png). test_j2 removed
  (rebuild with PAT_JUMP=827,2,827 if needed). Left as scenery: the 上海亭 shop sign on the 3D building.

## 2026-12-21 Name plates page, staff readings, fourth Whisper model
- Name plates: rendered every original plate beside ours (work/platepage, a review page for the user). Found a
  real error: plate 11 reads 警報 (ALERT), not 篠原 - our English said SHINOHARA; fixed to ALERT in plates.py
  (not yet in a test disc). Choices for the user: plates 2, 7, 10, 13, 18.
- Staff roll readings (web research): confirmed Sayo Motegi, Takayoshi Ishikawa, Ryuji Mitsumoto, Chieko
  Ichimanda (ANN / MobyGames); likely Kazunori Suga, Arata Iwashina; no source found for Tatsuhiro Ageishi (or
  Kamiishi), Shigeki Kanetaka (or Naruki), Kunihisa Sato (or Kunitoshi), Eri Isami, Yuta Akagami - kept.
  MobyGames' credits page for this game (78 people) blocks automated reading: a person in a browser could check it.
- Whisper large-v3 (fourth model) on 119 clips (all uncertain lines + every clip left without a subtitle):
  first run failed (cuBLAS, needs --compute_type float32), rerunning.
- Large-v3 done (work/asr/clips_v3, needs --compute_type float32 on this card). Four-model consensus changed:
  231_033 "Officer, respond!" (巡査、応答してください; was "Slow down!"), 239_116 "Damn! It's gone up in flames!"
  (盛大に引火), and gave subtitles to two clips we had left silent: 241_010 "Yeah! Number one!", 241_016 "Are you
  all right?". Everything else confirmed or still split one-against-three (kept). Remaining split lines, all
  short foreign-accented barks (241_020/021) or one-model-only hearings (241_003, 241_149, 239_123), stay as they are.

## 2026-12-21 Overnight (unattended): later scenes, save flow, release prep
- User: all name plates approved; go on unattended towards release, stop before release prep only if a decision
  is needed; no "unseen / not played through" remarks in the README.
- test_t17 = everything (plate 11 ALERT + four-model voice fixes come in the next build).
- Seen in Redux (jump discs): scene 324 + EPISODE 3 "The Strongest Legend" + stage 3 (AKIHABARA ELECTRIC TOWN
  banner, HISHII HL-96 / HERCULES 21 card, briefing and fight subtitles, MISSION START); scene 321 + newspaper
  575 ("BAY BRIDGE ABLAZE", all headlines English).
- Save flow checked in DuckStation with a memory card (jump disc to scene 321, Patlabor's own card backed up in
  work/mcbackup): SAVE screen, "Saving... / Do not remove the memory card.", "Save complete.", then EPISODE 2
  "Protect the Supply Line!" and scene 322 (SHANGHAI-TEI OWNER plate). Redux has no card ("There is no memory
  card in Slot 1." shown correctly).
- Release tooling: insert.build_all (shared by insert.py and release.py); release.py adapted to this one-track
  disc (Redump sums, refuses test switches, writes checksums.txt); tools/jaref.py (Japanese reference text out of
  the committed files); .gitignore; README draft (checksums filled in at release); tools/sheet.py contact sheets.
- Scene -> stage map (closing command of each scene): even scenes 318..336 and 340 start stages 0..10
  (codes 902, 904, 906, 908, 910, 912, 914, 917, 919, 921, 927); odd scenes are the aftermath (newspaper, save).
- Jump batch 1 (j6-j14, Redux): scenes 319, 323, 325, 327, 329, 331, 333, 335, 339 all seen in English up to the
  save prompt ("Save your progress so far? Yes / No"); newspapers 577/578/579/581/583/584 (headlines English).
  Redux has no memory card, so each run stopped at the SAVE screen (stages after odd scenes: batch 2 jumps to the
  even scenes).
- FOUND + FIXED: scene 339 showed stage-style voice subtitles on top of its own text box (doubled text). Cause:
  tools/voiceclips.py SCRIPT_TABLE had 339 -> 240; it is 339 -> 239 (stage 9's file serves scenes 336 and 339;
  all 27 lines checked against the clip transcripts). 28 rows removed from script/voices/239.tsv (backup
  work/239_before_fix.tsv). Four table-240 clips that had been wrongly counted as scene lines play in stage 10
  without text: subtitled (240_006, 240_009, 240_041, 240_047; large-v2 + anime agree, kotoba gave nothing).
- Not seen on screen: the assignment letter (656) - scene 327 went newspaper -> save prompt on this path.
- Jump batch 2 (j15-j21, even scenes -> stages; stopped once by the system for low memory, j21 rerun alone):
  stage 4 (SHITAYA RESIDENTIAL AREA), stage 5 (AKIHABARA), stage 7 (EPISODE 7 "Death Match on the Bridge",
  scene 332, YOKOHAMA BAY BRIDGE, SEE TYPE 7 BLOCKEN card = game's own English), stage 8 (EPISODE 8 "Shoot
  into the Dark!", scene 334, TRANS-TOKYO BAY TUNNEL, Babylon Island briefing, GANESHA card), stage 9 (scene
  336, SEUSA TYPE-M5 ABRAHAM) all with voice subtitles. Stamp test words (test only): "SUBDUED COMPLETE" and
  "SECURED PASSED" drawn cleanly in the stamp style; results screen with COLLATERAL DAMAGE again OK.
- On j15-j17 the route's laptop keys landed differently (load timing differs per build) and the game skipped to
  the stage: route317.lua now takes YM_LS (shift in seconds for the laptop keys); reruns in work/rerun.sh.
- Assignment letter 656: checked in the built data ("ORDER / You are hereby assigned
  to Division 2 ..."); its place in the game not found on the paths run (not in scene 327's path; not before 317).
- test_t18 = everything incl. the 339/240 voice fix; test_j22 = t18 + jump to scene 339 (to confirm no doubles).
- Reruns with YM_LS=4: scene 326 (EPISODE 4 "Downtown Rhapsody") + stage 4 briefing; scene 330 (EPISODE 6
  "Labor Carnival") + stage 6 (SHITAYA, SHINOHARA ASV-99 BOXER); scene 328 + stage 5. j21: scene 340 (FINAL
  EPISODE "Farewell, SV2") + stage 10 (SV2 BUILDING, SHINOHARA AV-98 INGRAM). j22 (t18 + jump to 339): no more
  doubled text in scene 339. With this every scene (317-336, 339, 340) and every stage (0-10) has been on screen.
- ds_run.ps1 -CDSpeed N (faster CD for one run). DuckStation run of t18 at 4x CD speed: running.
- FOUND + FIXED: the last stage shows its cards from short copies of the cards' top rows (type-2 438-454); two
  copies still read 篠原 (445 = ASV-99 BOXER, 454 = AV-98 INGRAM, seen as "篠原 AV-98 / INGRAM" in stage 10).
  pics.py CARD_COPIES copies our redrawn rows in (row for row where the copy equals the card). No other file or
  entry holds a Japanese card header or a copy of the other redrawn pictures (searched DATA.DAT and every disc file).
- test_t18 + 4x CD speed in DuckStation from power-on: opening movie subtitles, title credit, disclaimer, laptop,
  scene 317, EPISODE 0, scene 318, stage 0 card and voice subtitles - all fine.
- First release build (= t18, md5 c77e2031...) superseded by the card fix; to rebuild after the check of j23.
- test_t19 (= release 1.0 disc): j23 (t19 + jump to scene 340) shows "SHINOHARA AV-98 / INGRAM" in stage 10 and
  the new stage-10 subtitles ("Unit 1 is running wild under the virus's control!", "If we don't stop it fast, SV2
  will be torn apart!"); DuckStation boot of t19: opening subtitles + title credit.
- RELEASE PREP DONE (nothing pushed): work/release/ holds the patch (both file names, 4.0 MB), checksums.txt and
  check.bin (= test_t19). Patched disc CRC32 D5A6E59F, MD5 7f1fe648c905e7bbc521b4e781778ee9. README filled in,
  7 screenshots in screenshots/. tools/jaref.py split done (Japanese reference in work/jaref; run
  `jaref.py merge` before more translation work). Local git repo, first commit a7895a9 (user/email per CLAUDE.md).
- Test discs now: test_t19 (release), test_t11s (voice clip labels), test_mt4 (staff roll at power-on).
- Next (user): quick review of test_t19, then say "release": add the GitHub remote, push, create release v1.0
  with the .xdelta attached.

## 2026-12-21 User review: unsubtitled voices over the laptop
- USER FOUND: right after New Game, the laptop screen plays a voiced battle prologue (soldiers in a tank, leading
  into the anime movie) with no subtitles. Cause: scene 317's messages 0-7 are voice-only (text {5:0}, empty), and
  voiceclips.py counted every script message as "has a text box", so their clips (229_006, 017, 009, 012, 015,
  013, 011, 022) were never given subtitles. A search of all scripts for voiced messages with empty text found
  only one more: 332:32 (237_067, a grunt "うっ!" -> no subtitle, "-").
- Four Whisper models (large-v2, large-v3, anime, kotoba; work/asr/laptop_*) agree on all 8 lines; subtitles added
  to script/voices/229.tsv. test_t20: all 8 shown on the laptop in Redux (captures/laps20, black box, readable).
- Also checked on t20 (never opened before): Data Base (Labor Data / Scrap Book, "No Data" until unlocked),
  Option (+ its LOAD screen, the game's own English), Special (Movie 1 = live-action promo, music only). No
  Japanese text in any program file besides the memory-card messages (done); the Data Base pages are pictures
  covered by the picture survey.
- Not done: DuckStation check of the laptop subtitles (same drawing hook as the stages, already checked there;
  the user had DuckStation open on t19).
- Release rebuilt from t20: CRC32 D04B4B53, MD5 25b0e114822951b3310a2573be41473d; README checksums updated.
- Next (user): review test_t20, then say "release".

## 2026-12-21 RELEASED v1.0
- User reviewed test_t20 ("looks great") and said release. Pushed to github.com/shadwolf-labs/patlabor-psx1-en
  (branch main); release v1.0 with Mobile.Police.Patlabor.-.Game.Edition.Japan.English.1.0.xdelta (downloaded
  back: same MD5 4c52060d... as ours).
- Kept: release_1.0/ = patched .bin/.cue (MD5 25b0e114...), both patch names, checksums.txt (not in git).
- Deleted (user's go-ahead): test_mt4, test_t11s, test_t19, test_t20, captures/ (DuckStation settings backup moved
  to work/ds_settings_backup.ini), old voice_clips copies. work/ (extracted disc, audio, Whisper output) kept for
  rebuilding.

## 2026-12-29 - 1.0.1: subtitles on an original PlayStation (user: good; released 2026-12-29)
- Same fault as a player reported for Macross VF-X 1.0 (black bar, letters missing). Cause and fix: NOTES.md "GPU packet size".
  Changed: tools/voicesubs.py, tools/moviesubs.py. On the disc: the 13 voice tables and the movie code (15 sectors); everything else is byte-identical to 1.0.
- Checked: the old and new drawing code give the same rectangles for 609 voice texts and all 5,426 movie frames with text (opening, staff roll), and nothing is dropped.
- Played in Beetle PSX changed to lose overflowing words as a console does (opening movie: 120 screens (mission voices and staff roll not played)): 1.0 lost 400,000
  words and 24 screens differed; 1.0.1 lost none and every screen is identical to 1.0 in a normal emulator.
- Not checked: a real console; PCSX-Redux with 1.0.1.
- New: release_1.0.1/ (disc), release_1.0.1/Mobile.Police.Patlabor.-.Game.Edition.Japan.English.1.0.1.xdelta.
- User tried release_1.0.1 in DuckStation: good.

## 2026-12-30 Forum feedback: garbled text "when characters rank up", odd name spellings
- FOUND + FIXED (released in 1.0.2): the overall rating screen at the end of the game had unreadable English labels in 1.0
  and 1.0.1. Cause: pics.results_screen treated an 8-bit 640-wide picture as 16-bit 320-wide; it had only been checked
  in a preview, never in the game. Redrawn (tools/pics.py), see NOTES.md.
- Checked in PCSX-Redux on jump discs to scene 341: old picture = garbled (fault reproduced), new = clean; also with
  forced amounts of 99,999,999, 100 % and grade A (no overlap). Later checks: below.
- Not certain this is the poster's screen: ours showed broken English, not Japanese letters. No other rank or promotion
  text found in the scripts, programs or type-1 pictures. Ask for a screenshot.
- Assignment letter (656) now seen in the game: scene 319, fine.
- Names: script, voice subtitles, plates and staff roll spell the main cast one way each. The Data Base pages have the
  game's own English misspellings (HERCUIES21, TAISYO, ABRAHAM), left as they are. Ask the poster which names.
- 1.0.2 RELEASED 2026-12-30 (user OK; files in release_1.0.2/, git-ignored): disc CRC32 2C770883, MD5
  0bf1947fee40402a8fe59ee8b361edc3; patch 1.40 MB by smallpatch.py, rebuilds exactly (also with xdelta3.exe). Against 1.0.1
  32 sectors differ: the rating picture (type-2 96-105) and card 457. No movie or voice data touched.
- FOUND + FIXED: a third last-stage card copy, 457 (TAISYO), still had the maker in Japanese: now SHINOHARA ASUKA-MPL96.
- Survey for more missed Japanese: all type-1 pictures, all 198 type-2 blocks (4- and 8-bit), scripts 395-421 (empty
  mission scripts). Left on purpose: 3D scenery signs, 篠原重工 logo with English beside it.
- Rating screen: all six grades (S, A-E) in Redux; grade S in DuckStation from power-on, then save prompt and SAVE screen, fine.
- Stage 10 in Redux with the 1.0.2 content, through scene 340: scene, cards, subtitles, MISSION START, fight: fine. TAISYO card
  seen by swapping it into the INGRAM slot (test disc); its own moment in the stage not seen.
- Learned: jumping from 317 STRAIGHT into stage 10 (PAT_JUMP=927,3,848) crashes (reserved opcode at 0xB0). The original
  Japanese game with the same jump crashes too, so not ours. Use 847,2,847. redux.py hangs after a crash: use a time limit.
- Not checked: real console, a real playthrough to the ending, saving to a card after the rating screen.
- Delta Patcher (the real program) on a copy of the original disc: result identical to the 1.0.2 disc. The UI script
  (Cosmowarrior Zero/tools/deltapatcher_test.ps1) does not notice the "Patch successfully applied!" box here and waits on:
  look at the window and compare the files directly.
- All test discs deleted (user OK).
- Next: if the poster answers (which screen, which names; screenshot), check that; otherwise nothing open.
