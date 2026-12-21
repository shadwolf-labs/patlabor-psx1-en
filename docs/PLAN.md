# Plan

Each phase ends with something you can see in the emulator (a test disc plus jumps or save states).
Test discs are always new copies; the original .bin/.cue is never changed.

## Phases (proposed 2026-12-20, to agree with the user)
1. **Tooling**: rebuilt disc identical to the original; DATA.DAT unpack/repack identical; find how the dialogue
   font is drawn and put English letters in it (Yamato-style letter pairs or a narrow font); first English line
   on screen in scenario 317.
2. **Script dump**: all 1,301 adventure messages + memory-card text into script/Patlabor_script.xlsx; every
   voice line (stage XA, opening movie) transcribed and checked (several Whisper models incl. anime-whisper).
3. **Adventure scenes** (26 scenario scripts) in English, reviewed two scenes at a time; scene jumps for review.
4. **Voice subtitles**: find how stage XA clips are started (file, channel, start, length) and draw English for
   the ~650 voice lines that have no on-screen text (stage radio, training, battle chatter).
5. **Movies**: opening narration subtitles; staff roll (ROLL_S) English caption cards on a black box.
6. **Pictures**: disclaimer card, laptop windows, name plates, anything else in a full picture survey; memory-card
   messages; "Translation by shadwolf-labs" on the title screen.
7. **Whole-game checks**: memory, 1x/2x CD speed, DuckStation + Redux, play-through.
8. **Release**: disc checked against Redump (done for the source), xdelta patch, README with screenshots, public
   repo github.com/shadwolf-labs/patlabor-psx1-en, v1.0 - when you say the game is done.

## Decisions made by the user
1. Release repository: https://github.com/shadwolf-labs/patlabor-psx1-en (publish only when the user says so).
2. Uncertain voice lines: several Whisper models including an anime-trained one (2026-12-20).
3. The phases above are agreed (2026-12-20).
4. No git repo for now: everything is pushed to GitHub at the end (2026-12-20).

5. Names (2026-12-20): the English releases' spellings (Central Park Media / Maiden Japan): Noa Izumi, Asuma
   Shinohara, Kiichi Goto, Shige (Shigeo Shiba), Takeo Kumagami, and **Isao Ohta** (with the h). Terms: Labor,
   Patlabor, Ingram, Special Vehicles Section 2 (特車二課 / 特科車両二課).

## Open decisions (for the user)
- Readings of this game's own characters (空谷 みどり, 日我山 = Higayama, クリシュナ・アマルナート = Krishna Amarnath,
  松井刑事 = Detective Matsui ...): taken from the voice audio, listed for the user to check.
