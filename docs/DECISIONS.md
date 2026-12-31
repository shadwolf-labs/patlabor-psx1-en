# Decisions taken without the user

Decisions made while working unattended, each with how to reverse it. Decisions the user made are in docs/PLAN.md.

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-12-20 | Emulators, BIOS, ffmpeg, Whisper used from D:\Claude\Space Griffon\tools\ext and D:\Claude\SubtitleEdit-Windows-x64, not copied | as in the earlier projects | tools/paths.py |
| 2026-12-20 | Disc verified with the libretro mirror of the Redump DAT | redump.org's pages return an error page to scripted requests | re-check on redump.org by hand |
| 2026-12-20 | Helpers translated scenes 318-340 from docs/translation_brief.md; I did 317 | speed; all checked by tools/fitcheck.py | redo files in script/en |
| 2026-12-20 | 海の家 (the eco-terror group) = "the Sea House" in all files (helpers had Sea House / Beach House / Umi no Ie) | most used; an English name reads better | sed over script/en |
| 2026-12-20 | Midori's surname read Soratani (空谷) | Whisper large-v3 heard そらたに, large-v2 そらたぎ; check with anime-whisper later | change the plate/script text |
| 2026-12-20 | Name plates in capitals; 公安の刑事 = "PS DETECTIVE", 上海亭の親父 = "SHANGHAI-TEI OWNER", 医者の伯父さん = "MIDORI'S UNCLE", 米軍指揮官 = "US COMMANDER", 犯人 = "CULPRIT", ヘラクレス仮面 = "HERCULES MASK" | fit the plate image; match the script | NAMES in tools/plates.py |

## 2026-12-20 In-stage voice subtitles stored with the voice tables
- The subtitle code/text is appended to each voice table entry in DATA.DAT (loaded and freed with the table by
  the game itself) instead of a fixed memory area: no RAM is permanently taken from the game, and nothing is used
  in scenes without voice. Cost: ~11-15 KB of the game's memory pool while a table is loaded (stage 0 has 342 KB
  free). The DrawOTag hook lives in libgpu MoveImage, which the game never calls.
- Position: centred, box bottom at y 169 (above the pilot portrait and gauges). Reverse: voicesubs.BOTTOM.
- Only clips not used by a message box get subtitles (message clips already show their English text).

## 2026-12-20 Movie subtitles and staff roll
- Movie subtitle code lives at 0x800B0000 (free space after GRP_ADV's variables, in title/adventure/movie modes):
  GRP_ADV.BIN is padded to it (297 KB) and moved to the spare area of the disc. Reverse: drop '/GRP_ADV.BIN'
  from insert.py's files.
- Opening narration: centred cards, box bottom at y 170 (above the copyright strip). moviesubs.BOTTOM.
- Staff roll: every Japanese credit block gets a black box with the English that scrolls with the roll (rule:
  "English on a black box over the Japanese"). Text: script/roll.tsv; positions: script/roll_geom.json
  (tools/rollgeom.py). Blocks already in English (CAST, STAFF, logos, copyright) are left alone; the movie title
  line inside "Bonus Video" is repeated in our box. Cast lines read "Character - Actor".
- Name readings without furigana are my best guesses (docs/progress.md lists them for the user).

## 2026-12-20 Memory-card messages in 8-pixel letters
- The game drew English letters full-width (16 px). Our messages use the adventure font's 6x12 letters in
  8-pixel cells, plain (without the game's bold copy, which blurs thin letters). Wording shortened slightly so
  every message fits in its old place. Reverse: drop mcard.patch from moviesubs.grp_adv.

## Stage pictures: stamps, damage caption, briefing captions (2026-12-20)
- Mission stamps (sheet 294): 任務 MISSION, 開始 START, 完了 COMPLETE, 鎮圧 SUBDUED, 確保 SECURED, 合格 PASSED,
  失敗 FAILED, drawn in the same 80x32 cells (condensed font, letters colour 1, shadow colour 2). The game puts two
  cells side by side ("MISSION START"). Reverse: drop `stamps(arc)` from pics.build.
- Results caption 周辺被害総額 (sheet 295) -> "COLLATERAL DAMAGE" in the same red with a dark outline.
- Briefing-card place banners (cards 308-428): English place names (SV2 BUILDING, YOKOHAMA BAY BRIDGE,
  SHANGHAI-TEI RESTAURANT, AKIHABARA ELECTRIC TOWN, SHITAYA RESIDENTIAL AREA, TRANS-TOKYO BAY TUNNEL).
  Reverse/edit: pics.CAPTIONS.
- Maker names on the cards (user, 2026-12-20: "english somehow in a way that makes sense"): 篠原 -> SHINOHARA,
  菱井 -> HISHII, written like the cards that already name their maker in English ("SEUSA TYPE-M5"): the whole
  top line is redrawn in the same wide slanted capitals ("SHINOHARA AV-98T"), slightly narrower to fit.
  Edit/reverse: pics.MAKERS.
- 238_001: the island at the tunnel's end is "Babylon Island" (two models hear バビ*ン島; the Babylon Project is the
  series' Tokyo Bay reclamation scheme and our script already uses that name) - user, 2026-12-20.
- Stage voice clips: one file per voice table in script/voices/TTT.tsv (translated by helpers from large-v2 +
  anime-whisper transcripts, checked by tools/voicecheck.py). Pure grunts/screams/noise get no subtitle ("-").

## Name plates approved (user, 2026-12-21)
- All plate wordings approved as shown on the review page: SHANGHAI-TEI OWNER, PS DETECTIVE, CULPRIT,
  MIDORI'S UNCLE, US COMMANDER, and the corrected plate 11 = ALERT (警報; was wrongly SHINOHARA). NAMES in tools/plates.py.

## Repository without game text (2026-12-21, unattended)
- The git repository holds only English text and tools. script/ja and the xlsx are ignored; the Japanese
  reference column of script/voices/*.tsv and the "ja" fields of script/pictures/newspapers.json are moved to
  work/jaref/jaref.json by `tools/jaref.py split` before committing (the build never reads them).
  Reverse: `tools/jaref.py merge` puts them back.
- Test-only switches, refused by tools/release.py: PAT_JUMP (scene jump), PAT_STAMPTEST=i,j (draws stamp words i, j
  in the MISSION / START cells, to see the words only shown after a won stage), PAT_SUBTEST (voice clip labels).

## Last-stage card copies (2026-12-21, unattended)
- Type-2 entries 445 and 454 (short copies of cards 328/368 and 428 used in the final stage) get the same English
  maker line as their cards (pics.py CARD_COPIES). Reverse: empty CARD_COPIES.

## 2026-12-21 Laptop battle prologue subtitles (229_006 ... 229_022)
- お客さん (soldier slang for enemy contacts) kept as "company" ("Company at ten o'clock!", "Hey, that's way too
  much company!"); ATMランチャー as "Anti-tank launcher". 237_067 (a grunt) left without a subtitle, like other shouts.
- Reverse: edit or delete the rows in script/voices/229.tsv / 237.tsv and rebuild.

## 2026-12-30 TAISYO card in the last stage (type-2 457)
- Maker line written as "SHINOHARA ASUKA-MPL96" (was 篠原 + model). Reverse: remove 457 from MAKERS in tools/pics.py.
