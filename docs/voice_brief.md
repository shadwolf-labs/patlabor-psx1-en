# Voice subtitle brief (stage voice clips) - for helpers and for reference

These are the voiced lines that play during the stages (Labor missions and training) with NO text on screen:
the instructor's briefings, radio chatter from the command car, battle taunts from criminals, Ohta/Asuma/Goto
remarks during fights. Our subtitles show them at the bottom of the screen. Same game, names and tone as the
adventure script: read `docs/translation_brief.md` first (names, terms, voices). Work folder:
`C:\Users\Tim\Downloads\claude\Patlabor PSX`. Only write your own `script\voices\TTT.tsv` files. No git, no
emulators, no disc builds, don't touch other files.

## Input
`work\voice_in\TTT.tsv`, one row per clip: `clip<TAB>length_s<TAB>v2: ...<TAB>anime: ...[<TAB>kotoba: ...]`.
Each model's transcript is a list of segments `start-end|text` joined by ` // ` (seconds from the clip start).
- `v2` = Whisper large-v2 (good on clear speech, but INVENTS stock phrases on shouts, grunts and silence:
  "ご視聴ありがとうございました", "次回へつづく", "チャンネル登録", "おしまい", English words). Treat those as noise.
- `anime` = anime-whisper, trained on anime voices (better on shouts, short barks, character speech).
- `kotoba` (if present) = a third opinion.
- Rule of thumb: on long speeches (briefings, over ~6 s) large-v2 is far better (anime-whisper garbles them);
  on short shouts and barks anime-whisper is usually right and large-v2 often invents something.
Take the consensus. Where they disagree, pick the reading that makes sense in the game (police Labor squad,
training, criminals in Labors) and mark the row in your report as unsure.
- Story context: table 229 = opening (scene 317), 230 = stage 0 (training, Instructor Ohta; scenes 318/319),
  231 = stage 1 (scenes 320/321), 232 = stage 2 (322/323) ... 240 = stage 10 (338/339); 241 = battle barks used in
  every stage (taunts, orders like "Aim for the legs!", Goto/Asuma/Ohta/Shige remarks). The English adventure
  script for each stage is in `script\en\NNN.tsv` (Japanese in `script\ja\NNN.tsv`) - read the matching scenes
  to know who is on the mission and what is going on.

## Output
`script\voices\TTT.tsv`, UTF-8, header line `clip<TAB>start<TAB>end<TAB>japanese<TAB>english`, then one row per
subtitle card:
- `start`/`end` = seconds from the clip start (take them from the segment times); leave both empty when one card
  covers the whole clip. A long clip = several rows (cards) in order, each 1-3 sentences.
- `japanese` = your consensus transcript for that card (for the record).
- `english` = the subtitle. Plain ASCII only ("..." for ellipses, "--" for dashes, no curly quotes/accents).
  At most 3 lines of ~55 letters (the checker measures the real width); aim for 1-2 lines.
- Pure non-verbal sounds (うわっ, ぐあっ, くっ, はっ, うおおお, a scream, a laugh, panting): one row with english `-`
  (no subtitle). Short exclamations with meaning ("痛っ!" = "Ouch!", "くそっ!" = "Damn it!", "よし!" = "All right!")
  DO get a subtitle.
- Clips where all models hear only noise/hallucinations: english `-` and say so in the report.
- Song lyrics are never subtitled (there should be none here).

## Style
Short, punchy, natural 1990s anime-subtitle English; keep each speaker's voice (Ohta loud and military,
criminals rude, Goto laid-back, Asuma casual). Radio lines are terse. Battle barks should read at a glance.

## When done
Run `python -X utf8 tools\voicecheck.py script\voices\TTT.tsv` until it reports 0 problems (it checks widths,
times, reading speed). Report per file: cards written, clips skipped as noise, and the unsure lines (clip,
what the models heard, your choice) - short.
