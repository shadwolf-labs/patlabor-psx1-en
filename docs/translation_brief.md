# Translation brief (adventure script) - for helpers and for reference

Game: *Mobile Police Patlabor - Game Edition* (PS1, 2000, Bandai Visual / Production I.G). Set in the Patlabor
universe (Special Vehicles Section 2, Division 2 of the Tokyo Metropolitan Police: "SV2"), around the time of the
OVA / TV series. The player is a NEW trainee pilot; the story mixes training under Ohta, Labor crimes, a hacked
Labor OS network ("Labor OS" update service attacked by terrorists), unmanned Labors, and the regular SV2 cast.
Every line is voiced; the text box is its subtitle.
Work folder: `C:\Users\Tim\Downloads\claude\Patlabor PSX`. Only write your own `script\en\NNN.tsv` files.
No git, no emulators, no disc builds, don't touch other files.

## Input
`script\ja\NNN.tsv` (one file per scene, in story order 317 -> 340). Columns: `ID<TAB>portrait<TAB>voice<TAB>Japanese`.
- ID like `320:12`. `|` = a line break in the original (usually a pause / a new sentence in the same speech).
- `portrait` = which face is shown (numbers differ per scene; use them only to see who speaks when, e.g. the
  same number = the same person in that scene). Work out the speaker from the content.
- Tags like `{8:2}` at the start are speed codes: ignore them (the tools keep them). `{=20}` = a skipped space.
- Rows whose Japanese is only `{5:0}` are empty (no text): skip them.

## Output
`script\en\NNN.tsv`, UTF-8, one row per non-empty message: `ID<TAB>English`. Lines starting with # are comments.
- Keep the `|` structure: put a `|` where the Japanese has one (same number of segments) unless the English
  reads clearly better otherwise. The tools word-wrap each segment at 38 letters.
- Length: the box shows 3 lines of 38 letters (~114 letters) and then pages by itself. A message must not take
  more lines than max(3, the Japanese's own line count; 19 Japanese characters = 1 line). Rephrase rather than
  overflow; the checker counts this for you.
- Only plain ASCII: A-Z a-z 0-9 space and . , ' " ! ? - : ; ( ) % & / + = * # etc. Write "..." for ・・・ and
  ……, "--" for a dash, plain quotes for 「」『』. No accents, no curly quotes, no Japanese characters.

## Names and terms (the user's decisions: the English releases' spellings)
- Noa Izumi (泉野明 / 野明), Asuma Shinohara (篠原遊馬 / 遊馬), Isao Ohta (太田功 / 太田 - with the h), Captain
  Kiichi Goto (後藤喜一 / 後藤隊長 = "Captain Goto"), Takeo Kumagami (熊耳武緒 / 熊耳さん), Shige / Shigeo Shiba
  (シバシゲオ / シゲさん = "Shige"), Hiromi Yamazaki (山崎ひろみ), Mikiyasu Shinshi (進士幹泰), Captain Shinobu
  Nagumo (南雲しのぶ), Chief Mechanic Seitaro Sakaki (榊清太郎 / 榊班長 = "Chief Sakaki" / "the Old Man" when
  mechanics speak of him), Detective Matsui (松井刑事).
- This game's own characters: Midori Soratani (空谷みどり, the player's fellow trainee; reading checked by ear),
  Higayama (日我山), Krishna Amarnath (クリシュナ・アマルナート), Instructor Sakuma (佐久間教官), the owner of
  the Shanghai-tei (上海亭, the Chinese restaurant SV2 orders from), the Hercules unit (ヘラクレス戦隊).
- Labor (レイバー), Patlabor, Ingram (イングラム), Unit 1 / Unit 2 / Unit 3 (一号機 ...), SV2 / Section 2
  (特車二課 = "Special Vehicles Section 2", shorten to "SV2" or "Section 2"), 第二小隊 = Division 2, 第一小隊 =
  Division 1, 指揮者 / 指揮車 = commander / command car, フォワード = forward (the pilot), バックアップ = backup,
  隊長 = Captain, 教官 = Instructor, 班長 = Chief, 整備班 = the maintenance crew, 訓練生 = trainee, 巡査 =
  Officer, 警視庁 = Metropolitan Police (MPD), 本庁 = HQ, 公安 = Public Security, 米軍 = the US military,
  レイバーOS = Labor OS, ウィルス = virus, ハッカー = hacker, ファイヤーウォール = firewall, 無人レイバー = unmanned
  Labor, リボルバーカノン = revolver cannon, スタンスティック = stun stick, 埋立地 = the landfill, 湾岸 = the bay area.
- Keep each character's voice: Ohta loud, military, insulting ("Maggots!", "Ten laps around the field!");
  Noa cheerful and earnest; Asuma casual and sardonic; Goto lazy-sounding but sharp; Kumagami calm and
  precise; Shige a chatty tech geek; Hiromi gentle and slow; Shinshi nervous and polite; Midori bright and
  friendly. Natural, concise, 1990s anime-subtitle English.

## When done
Run `python -X utf8 -I tools\fitcheck.py script\en\NNN.tsv` for each of your files until it reports 0 problems.
Report: messages translated per file, and any lines you were unsure of (ID, Japanese, your choice) - short.
