# Quality gates

For the Director, QA reviewer and Pipeline engineer. An agent saying "done" is not proof. Each gate exists because work once passed without it.

## 1. Skill compliance gate
Before any plan, script, preview or cut goes to the creator, the Director writes a checklist from every rule that applies and ticks each line **with proof**: a time, a frame, a measurement or a file. A missing checklist or an unticked line means the work is not sent and not called done. Re-read the rules before each stage; never work from memory. The QA reviewer gets the same checklist and checks it against the skill itself.

## 2. First-minute gate
See [story-method.md](story-method.md#4-structure). Checked on the beat sheet and again before every render.

## 3. Independent QA
The QA reviewer never built the edit. It judges taste as well as presence: a fix that exists but looks wrong is a finding. It runs before every render, including review renders.

## 4. Eyes before render
The Director looks at before/after frames of every changed shot before a render starts. If a problem is found while a render runs, stop it and say so.

## 5. Master checklist
One list per episode, in the creator's own words, updated when an instruction arrives. A line is done only with a frame or a measurement from the **rendered file**, never from the change list.

## 6. Regression check
After every render, compare it with the last approved version (brightness and saturation over time, for example with ffmpeg `signalstats`, plus the timeline dump). List every range that differs and explain it. An unexplained difference is a regression, fixed before the creator sees the file.

## 7. Privacy pass
Before every review export, scan every shot for number plates, screens, documents and anything else private. A blur is done only when every frame of every blurred shot has been checked in the final export. A tracker's own "covered" report is not proof.

## 8. Final render gate
Send the full checklist, each line done or not done with proof. Render only when every line is done or the creator has waived it by name.
- Test-render 30 s of the heaviest section first.
- Read size, frame rate and range back from the job; never trust a preset's name.
- Watch the output file grow; no growth for several minutes means it is hung.
- Measure loudness and true peak on the **encoded** file, not the WAV.

## One round of fixes
Collect every note into one numbered list, fix them all, check on stills and short clips, then render once. Fix rounds are reviewed as short clips of the changed ranges, not full renders.

## Honest reporting
Report done, not done and changed per item. When a check finds a defect, tell the creator before fixing it. Read the files before stating status; never report from memory.
