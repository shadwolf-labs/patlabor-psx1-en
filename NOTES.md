# Mobile Police Patlabor - Game Edition (PS1, Japan, SLPS-02239) - technical notes

To be translated the same way as the earlier PSX projects in D:\Claude (text: Yamato PSX Iscandar / Saraba;
voice + movie subtitles: Macross Plus PSX, Macross VFX2, Yamato PSX Game 3).
Original disc (read-only, never modified): `Mobile Police Patlabor - Game Edition (Japan).bin/.cue`, ONE track
(MODE2/2352 data, 231,951 sectors, no CD audio). (c) 2000 Headgear/Emotion/TFC/Shogakukan, (c) 2000 Bandai
Visual / Production I.G (boot card and title).

## The dump - Redump-verified 2026-12-20
- size 545,548,752, CRC32 B7B7F329, MD5 3baeeee0fa9a3800f30f4ebc51478094, SHA-1 ce1368899fa237805dd6194d19e98a4a976509bf
  = Redump "Mobile Police Patlabor - Game Edition (Japan)" (libretro mirror of the Redump DAT; redump.org's search
  pages answer scripts with an error page).
- Not to confuse with "Patlabor - The Game - Taikenban Ver. 1.0" (SLPS-01804, a demo).

## Disc files (tools/disc.py list, 2026-12-20)
- SYSTEM.CNF boots SLPS_022.39 (PS-X EXE, load $80010000, size $54000, entry $8003389C, stack $801FFFF0).
- Files are opened BY NAME (libds DsSearchFile; names in the program: DATA.DAT, GRP_STG/GRP_ADV/TITLE/ADV/STGxx.BIN,
  \XA\STGxx.XA, MUSIC.XA). STR names not found as plain strings yet (built at run time?) - to check before moving files.
- Layout: SLPS (24) GRP_ADV (193) GRP_STG (288) TITLE (443) ADV + STG00-10 (459-475) DATA.DAT (476, 21,083 sectors,
  no slack) XA/ (21559-139063) STR/ (139064-216296) NULL.DAT (216297, 31.7 MB = 15,504 sectors of padding at the
  end = room for grown/moved files, as Yamato's ZZZZ3MIN.BIN).
- GRP_ADV.BIN / GRP_STG.BIN = code overlays (adventure part / stage part). ADV.BIN, STGxx.BIN = small overlays or
  tables (code; no text).

## DATA.DAT archive (43 MB)
- Header 'IG' $0001, u32 1163 = number of entries, then per-type info and a size table; TOC at $2238..$4690:
  1163 x {u16 type, u16 id, u32 byte offset} (types: 1 = 656 entries, 2 = 506, 3 = 1). Entries start on 2 KB
  boundaries. Must find whether sizes come from the header table or from the next offset before repacking.
- Pictures: TIMs (493 TIM-looking headers; e.g. entry 1/1 at $4800 = 16-bit 320x224 background).

## Story text = real Shift-JIS (unlike Macross Plus / VF-X / Tatsunoko: like Yamato)
- Adventure scenario scripts = DATA.DAT type 1 entries 317-342 (26 files, 2-18 KB each). Header: u32 $14, u32 $14
  (code start), u32 A, u32 B (text start), u32 text length. Bytecode = 8-byte cells {u16 kind, u16 tag ($FFFF
  value, $C0FF/$80FF command), u32 value}; then NUL-terminated SJIS strings ($06 = line break, $05 seen as a
  marker before the first string). No speaker names in the strings: the name plate 【シゲ】 is separate (picture?).
- 1,301 messages, ~24,300 Japanese characters, 1,079 different characters (entries 337, 338, 341, 342 have none).
  Slack in each entry's last sector: 140-2,000 bytes; English will outgrow some -> repack DATA.DAT (into NULL.DAT
  space or by rebuilding the disc layout).
- Character tables: entry 315 = master list of 3,343 SJIS codes (u32 $C, u32 count, u16 codes); entries 343-365
  = one list per scenario (the characters it uses: 93-451). Suggests the font is prepared per scene from these
  lists -> English needs its own lists (letters / letter pairs, Yamato-style). Where the glyph pictures come from
  is not found yet: Krom2RawAdd (BIOS kanji ROM, B0:$51) is linked at $80041AA0 but nothing calls it directly;
  entry 316 (64 KB) read as 12x12 1-bit does not give glyphs. Next: breakpoint on the text draw in the emulator.
- On screen (captures/nav3): dialogue box at the bottom with portrait, name plate, "NEXT"; text ~12 px glyphs,
  ~22 full-width characters per line, up to 3 lines; typed out.
- Memory-card messages: plain SJIS in GRP_ADV.BIN ($47C-$9C9, ~25 strings, with %s for the slot name), plus the
  save title 機動警察パトレイバー　ゲームエディション.

## Game flow (PCSX-Redux --bios us, captures/boot, nav1-3)
- Boot: Sony, PlayStation, NOW LOADING + copyright, EMOTION / Bandai Visual card, Production I.G, attract movie
  (MOV_P_OP), title "PUSH START BUTTON" (English), MAIN MENU (New Game / Continue / Data Base / Option / Special,
  English). NEW GAME: disclaimer card (Japanese picture, 3 lines), then the hub = a laptop "desktop" (Shin Ohta Ward,
  LABOR SYSTEM, TYRANT 2000 ... mostly English, but some windows are Japanese pictures, e.g. 特科車両二課 データ
  ライブラリ), a PASS WORD box, the anime movie, then scenario 317 (Shige and Asuma, voiced, text in the box).
- Keys from boot: title at ~F4300 (YM_T0=76): START, CIRCLE = New Game, CIRCLE ... (captures/nav1, nav2, nav3).

## Voice (Whisper large-v2, work/audio/stgja, 2026-12-20)
- XA/STG00-10.XA, STG_BTL.XA, STG_OP.XA: 16 channels each, 37.8 kHz mono, ONE clip per channel (6-50 s) holding
  many lines back to back (the game must play parts of a channel = start sector + length, table to find).
  208 clips, ~95 minutes of speech, ~1,690 lines.
  - ~934 lines (57 min) match a script line = the voiced adventure scenes: their text box is the subtitle.
  - ~650 lines (36 min) match NO script text: stage radio, training instructor, battle chatter, STG_OP narration
    -> need voice subtitles drawn by our code (as Macross Plus missions / VF-X2 / Eiyuu no Kiseki battles), unless
    the stage part shows text from somewhere not found yet (check in a stage).
  - ~110 short shouts (STG_BTL: うわっ!, いてっ!) - no subtitle (as in Macross Plus).
  Whisper misses names (レーバー = レイバー, 試作銃霊); every no-text line to re-hear with several models incl.
  anime-whisper (user rule).
- XA/MUSIC.XA: 8 stereo channels = music.

## Movies (STR, 320x224 15 fps, MDEC + 37.8 kHz stereo XA)
- MOV_P_OP (36 s): opening narration "レイバー、それは産業用に開発されたロボットの総称である..." (4 lines) -> subtitles.
- MOV_P_1A (113 s), MOV_P_3A (34 s): anime clips, music only (Whisper hallucinated). MOV_P_2A (113 s): Digital
  Engine Lab promo for "Patlabor - The Live Action Movie", music only, English logo.
- ROLL_S (219 s): staff roll with Japanese credits burned into the video (roles + names, cast with character
  names) -> English caption cards on a black box, timed by frame (as Yamato END00).

## Pictures with Japanese (seen so far, full survey to do)
- Disclaimer card (NEW GAME), laptop windows (特科車両二課 データ ライブラリ ...), dialogue name plates (【シゲ】【遊馬】).
- Already English: title, main menu, copyright, most laptop decoration.

## Adventure text (phase 1, 2026-12-20, all checked in Redux)
- DATA.DAT: header 'IG', 3 types {count, record size, offset}; TOC at 0x2238 {u16 type, u16 id, u32 offset}.
  Type 1 (656): files with u32 sizes at 0x34. Type 2 (506): raw VRAM blocks, 12-byte records at 0xA74 =
  {u32 ?, u16 x, u16 y, u16 w, u16 h} (halfwords). Type 3: 1 record. tools/datadat.py.
  The game reads the whole index into RAM at boot (0x801F4184 sizes, TOC 0x801F6388): a save state made on another
  disc keeps the OLD index - test changed entries from power-on (route317.lua with YM_OFS=0).
- Entries that grow are moved past the end of DATA.DAT into the NULL.DAT padding (tools/build_disc.py): checked,
  the game loads them from there (scene 318's sheet).
- Scripts = type-1 317-342 (tools/script.py). Every message = one string operand ($FFFF0004 off) in a call
  0x26(portrait, voice, text). Rebuild with new strings: offsets rewritten, identical rebuild = original bytes.
  925 messages (script/ja/NNN.tsv), 9 of them empty ({5:0} only).
- Font: per script N, character list = entry N+26 {u32 advance 12, u32 count, u16 codes}, glyph sheet = N+52
  (4-bit TIM at VRAM (960,256), 21 cells of 12x12 per 252-px row, glyph i = cell i>>2, bit plane i&3; palette row
  (960,379) shows one plane each). Code lookup = linear search of the list. Line spacing = advance = 12.
- English: two 6x12 letters per glyph (pair codes $8940..., tools/insert.py, tools/font6.py, misc-fixed 6x12 public
  domain). The game wraps after 19 cells: lines are word-wrapped at 38 letters; >3 lines scroll on by themselves.
  Biggest scene = 462 pairs = 6 sheet rows (72 px) = same as the game's biggest sheet: no VRAM growth.
  Leading speed codes {8:n}/{4:n} of the Japanese are copied in front of the English automatically.
- Name plates: type-2 505 (4-bit 256x106 at (896,256)); palettes type-2 506 (64x7 at (896,505)), one per plate;
  table in SLPS_022.39 at 0x8005BEE8 (file 0x4C6E8), 21 x {u, v, box w, 16, tpage 30, clut, drawn w, 0} indexed by
  speaker. Next to a plate the game draws a bar strip from the same image (x 168-255 of row 32, right ends of rows
  48-80) with the plate's palette: keep those pixels and the palettes. tools/plates.py redraws all plates in
  English capitals (Ohta's bracket ends, colours mapped to each plate's palette) and rewrites the table.

## Pictures with Japanese (full survey, 2026-12-20)
- Type-1 TIMs (8-bit unless noted): 45 save prompt; 476 disclaimer (640x480); 478 text card 無も無かりき無から;
  487 SV2 data library window; 574-585 newspapers (関東新聞, 640x448); 645-655 episode cards (第N話 title);
  656 assignment letter 辞令 (4-bit). Option screens 5/6/44 carry 篠原重工株式会社 with English under it (kept).
- Type-2 VRAM blocks: 96-105 stage results (総合評価, 射撃命中率 ...); 294 mission stamps (任務開始/完了,
  鎮圧確保, 合格, 失敗); 295 rank screen; briefing cards 308/318/328/338/348/358/368/378/388/398/408/418/428 = target
  Labor (maker in kanji: 篠原, 菱井) + location captions (特車二課棟, 秋葉原 電気街, 下谷 住宅街, 上海亭 中華料理,
  横浜ベイブリッジ, 東京湾横断トンネル); 505 name plates (done).
- In-world 3D textures (shop signs, 警視庁 on Labors, road markings): kept, as in the earlier projects.
- Speaker plates and pictures go through tools/plates.py and tools/pics.py (called by tools/insert.py).

## Voice clips (2026-12-20, tools/voiceclips.py)
- DATA.DAT type-1 229-242 = "XADT" tables {u32 'XADT', u32 n, n x {u16 channel, u16 length in channel sectors,
  u32 LBA (0 on disc, filled at load)}}: 229 = STG_OP, 230-240 = STG00-STG10, 241 = STG_BTL, 242 = MUSIC.
  Clips follow each other inside a channel: start = file + 16 x the earlier lengths. 1,470 voice clips.
- Player: 0x800184B0(id): index = id & 0x7FFF; bit 15 clear = table pointer at 0x8005AD3C, set = 0x8005AD30
  (state block 0x8005AD2C: +4/+16 tables, +8/+20 counts, +0x1C LBA, +0x20 length, +0x28 index). Seek+play =
  0x80018750(lba) (CdIntToPos 0x80037548, commands queued, sent by 0x80034F68 -> 0x80035078 -> 0x80039294).
  In stage 0: Setfilter(1, 7), Setloc 28:30:04 = STG_BTL clip, ReadS; music table = st+4, BTL table = st+16.
- Script messages 0x26(portrait, voice, text): voice = clip id. A message whose text is only {5:0} is VOICE-ONLY (no text box): 317:0-7
  (battle prologue over the laptop, 229_006 ... 229_022) and 332:32 (a grunt). voiceclips.py skips them in used_by. Scripts -> tables: 317 -> 229 (STG_OP), 318/319
  -> 230, 320/321 -> 231 ... 339/340 -> 240 (two scripts per stage file). Ids with bit 15 use the other table
  (to identify). 883 clips are used by messages; the rest (incl. all 194 STG_BTL clips) play in stages without
  text -> voice subtitles. work/voice_clips.tsv lists all; work/audio/clips/T_III.wav cut exactly.
- Stage RAM (stage 0 dump): zero blocks 0x80158700 (324 KB), 0x801B8D00 (89 KB), 0x801DD700 (62 KB),
  0x800B0200 (28 KB) - to check in every stage before using. VRAM in stages is nearly full -> subtitles as GPU
  rectangles (Cosmowarrior Zero tools/voicesubs.py design).
- Program memory map: code+data 0x80010000-0x80064000, BSS 0x80063D40-0x8006A4E8 (cleared at start 0x8003389C),
  heap InitHeap(0x8006A4E8, to the stack at 0x80200000). Pattern test (captures/pat2, tools/redux/plans/
  route317.lua YM_PAT): 320 KB at 0x80158800-0x801A8800 untouched from the title through the laptop, movie,
  scenes 317/318 and stage 0; 0x800B0400 block is used (overwritten). Stage tables sit at 0x801A9AA8+ (top-down).
- DrawOTag = 0x80042588 (debug-print branch 0x800425A8-0x800425C0 is dead when the debug level < 2: room for a hook).
- (Superseded, see "Voice subtitles (in stages)") Voice subtitle plan: new DATA.DAT entry (code + texts) loaded to 0x80180000 by a hook right after the stage
  loads its voice table; DrawOTag hook draws only while that table pointer is unchanged (Cosmowarrior design:
  black box + letters as GPU rectangles, no VRAM). To check the region in every stage.

## Voice subtitles (in stages) - tools/voicesubs.py
- Voice slots at 0x8005AD2C + 12*k: {table ptr ('XADT'), entries ptr, index in the list at 0x8005AC84}. Slot 0 =
  music table (type-1 242, MUSIC.XA); slot 1 = voice table (type-1 229-241; in stage 0 it is 241 = STG_BTL).
  List records (12 bytes): {name ptr, XA file LBA, DATA.DAT id (1-based TOC index, 0x164 = type-1 229), 16}.
- Play 0x800184B0(id): slot = (id >> 15) ^ 1, so script voices with bit 15 play from the MUSIC table (music cues,
  not speech). State: +0x1C clip start LBA (file LBA + 16 x sectors of that channel before it), +0x20 length in
  frames, +0x24 frames since the sound started (counted in the VBlank interrupt), +0x28 index, +0x2A channel,
  +0x2E flags (2 = starting, 4 = playing).
- Game memory pool: state at 0x8005AA64; blocks 'ML' (used) / 'MF' (free) {tag, used, size}; allocation takes from
  the end of the last free block. Pool start = 0x8006A4E8 + 0x4D35C (GRP_x overlay area) + mode overlay size
  (TITLE/ADV/STGxx, table at 0x8005AE34), end 0x801F4160. Free in stage 0: 342 KB; in the adventure: 437-893 KB.
- Our block is appended to each voice table entry (after 8 + 8 x count bytes), so it is loaded and freed with the
  table. Hook: DrawOTag (0x80042588) -> `j 0x80044888` (MoveImage, unused: no calls in the program or any
  overlay). DrawSync = 0x80041F94. Block = position-independent code (assembled at 0x80000000, only label
  differences used) + Cabin Condensed rectangle font + clip list {lba, channel, cards} + cards {start, end frame,
  text} + pair-packed texts + 7 KB packet space: ~11.4 KB + texts per table.
- Stage screen: 320x224. Pilot portrait bottom centre (y ~172-215), gauges y ~188-215: subtitles end at y 169.
- Test mode: PAT_SUBTEST=1 python -X utf8 tools/insert.py NAME labels every clip without a text box with its
  number ("[241_086]") - to see which clips play where.

## Movie subtitles - tools/moviesubs.py (2026-12-20)
- Player in GRP_ADV.BIN (loaded at 0x8006A4E8, also in title mode): start 0x80070C8C(n); table 0x800803FC (40 bytes:
  name, ?, ?, ?, +0x10 last frame, ..., 320x224); current record 0x800804D0; decoder state 0x80094918 (+0x10/+0x14
  strip buffers, +0x30 strip rect, +0x48 frame number from the stream). Movies 0 OP, 1 3A, 2 1A, 3 2A, 4 ROLL_S.
- 16-bit 320x224, 16-pixel column strips uploaded by the MDEC callback (LoadImage at 0x8007144C, interrupt
  context). Main loop calls DecDCTin (0x8007E95C) at 0x80070FFC once per frame.
- GRP_ADV variables reach ~0x800AF980 (t3 dump); 0x800AF980-0x800B7844 is free in title and adventure modes. Our
  block sits at 0x800B0000: GRP_ADV.BIN is padded to it (297 KB) and moved to the spare disc area (build_disc).
- After the last strip of a frame our chain (DR_AREA/DR_OFFSET for that buffer + box + letters) is queued with
  DrawOTag. Checked in Redux and DuckStation (software renderer): MOV_P_OP narration readable, above the
  copyright strip (box bottom y 170).
- Title screen: background = type-2 1-3 (8-bit 320x224 in 64-halfword strips at x 320/384/448), palette type-2 9
  row 2 (VRAM y 511). Credit line drawn at y 182 (tools/pics.py title_credit).
- Overall rating screen (end of game only: script command 3e, scene 341, after the staff roll and a newspaper; code
  GRP_ADV 0x80075CC0 load, 0x80075F48 draw): type-2 96-105 = ONE 8-bit 640x500 picture at VRAM (640,0), palette =
  second row of type-2 106. NOT 16-bit 320x500 as first noted (that made our 1.0 / 1.0.1 labels unreadable). The game
  draws the grade at (224,150) and the amounts right-aligned to x 608. Record 0x8005A9DC: grade, damage hi/lo,
  repair hi/lo (4 digits each), accuracy. The results after each stage are another screen (sheet 295).
- Assignment letter 656 is shown in scene 319 (after MSG10), whole picture.
- Last-stage card copies with a maker line: type-2 445, 454, 457 (TAISYO; palette 458). Scripts 395-421: empty mission scripts.
- Test jump to stage 10: PAT_JUMP=847,2,847 (scene 340 first). 927,3,848 (direct) crashes, on the original game too.
- Test jump to the ending: PAT_JUMP=848,2,848 (scene 341). Poke 0x800804AC (last frame of movie 4) = 90 cuts the roll.
- Mission stamps 294 / rank 295: 4-bit sprite sheets (palettes type-2 292); need the stage code's sprite rects.
- Memory-card messages: GRP_ADV 0x47C-0x9C9, drawn with the BIOS kanji font (Krom2RawAdd 0x80041A98); single
  bytes are converted to full-width by 0x80077680 (table), each letter 16 px. Not seen on screen yet.
- DuckStation: tools/ds_run.ps1 -KeyboardPad (the shared settings bind pad 1 to a game controller; the switch
  rebinds it to keys for the run and restores settings.ini).

## Staff roll (ROLL_S) - moviesubs.py ROLL, tools/rollgeom.py
- Movie 4, 30 frames a second, 320x224; the credits scroll up 11 lines every 15 frames, steadily: the line at the
  top of the screen = (11 x frame - 4605) / 15, 0..3480 (frame = decoder +0x48; the picture shown is ~10 frames
  behind that counter). 45 text blocks (roll_geom.json: lines with y0, y1, x0, x1 in roll lines).
- Each frame MOVFRAME finds the boxes on screen; when the set changes it rebuilds the chain (all of them, relative
  to the first box's top, RENDER with APPV/BOXV/TOPV/CX2V/LHV); otherwise only SCV (scroll relative to the chain)
  changes and MOVSLICE puts it into the drawing offset (E5). Drawing area clips to the frame.
- Worst moment: 1,731 rectangles on screen (the cast); packet space 1,816.
- Margins 8 lines/pixels round each block: the movie's compression ripples reach ~7 pixels from the letters.

## Memory-card messages - tools/mcard.py
- Strings at GRP_ADV 0x46C-0x9FF (+ the "Loading" one at 0x904 after a jump table 0x758-0x903), drawn by
  0x80077764 (line -> 4-bit texture, 16 pixels a 2-byte character, width = bytes x 8) via the line splitter
  0x8007A56C (tab = centre the line, newline, max 3 lines of 32 bytes, kinsoku with 。). %s = slot name from the
  table at 0x80093964 ("Slot 1"/"Slot 2", also drawn as the slot headings on the LOAD/SAVE screens).
- Single bytes are now kept (converter 0x80077680), copied by the splitter (MYSPLIT) and drawn by MYASCII in
  8-pixel cells from font6 letters, plain in the text colour. The game's glyph routines (0x80077940 / 0x80077b70)
  add a near-white copy 1-2 pixels right and below ("bold"), which ruins thin letters: not used for ours.
- All English fits in the Japanese strings' own space; nothing had to move (the relocation code is there).
- Seen: LOAD screen (Redux: no card; DuckStation: "has no save data"). Not yet seen: save flow, Yes/No, format.

## GPU packet size (1.0.1, 2026-12-29)
- A display-list packet may hold at most 16 words, the GPU's command buffer. While the GPU is busy (our black box) a real
  console loses the words beyond it; PCSX-Redux and DuckStation forgive this. 1.0 packed up to 252 words (84 rectangles)
  into one packet, so on an original PlayStation much of the text could be missing. EMIT now closes a packet after 15 words
  (5 rectangles). That needs one more word per 5 rectangles; EMIT silently drops letters when the packet space is full, so
  check the busiest text after any change.
- Staff roll: 1,731 rectangles now need 22,160 bytes; the space was 21,964. TXT (one unpacked text) went from 512 to 256
  bytes to make room (22,220).
