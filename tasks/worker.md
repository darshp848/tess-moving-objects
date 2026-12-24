# Task: survey worker for one part of the field list (ends 24 December 2026, 19:45 UTC)

Your prompt names your part, B or C. Below, `<x>` is that letter in lower case. Read `CLAUDE.md` and `BRIEF.md` first and follow them exactly. You run the lead's finished pipeline on your fields. You do not build or change it.

## 1. Check that you are the only worker for this part
Run `git fetch origin`. If `origin/survey-<x>` exists and its `STATUS-<X>.md` was pushed less than 45 minutes ago, another session has this part: stop and end your turn. If the branch exists but is older than that, continue from it.

## 2. Wait for the go-ahead
The go-ahead is the file `READY.md` on `origin/lead`. The lead writes it only after gates G0 to G4 have passed.

- Check with `git fetch origin` and `git show origin/lead:READY.md`. If it is not there, sleep 9 minutes in a foreground command and check again. Stay inside the turn while you wait, because the machine pauses a few minutes after a turn ends.
- Do nothing else while waiting: no downloads, no building, no subagents, no long comments. Waiting should cost almost nothing.
- If `READY.md` is still missing at 14:30 UTC, or `STATUS.md` on `lead` says building has stopped, end your turn with one line saying so. Search nothing.

## 3. Set up
- Create branch `survey-<x>` from the `origin/lead` commit that contains `READY.md`. Run the code at the exact commit that `READY.md` names.
- Run the check on a known object that `READY.md` or `PROTOCOL.md` gives. If none is named, run the full pipeline blind on Sector 19 camera 1 CCD 2 and look for (54598) Bienor afterwards. Compare with the lead's numbers. If they do not agree, write that in `STATUS-<X>.md`, push, and do not search any new field until you know why.
- Push `STATUS-<X>.md` as soon as the check has finished.

## 4. Run your fields
- Take only the rows of your part in `FIELDS.csv`, in the order given.
- For every field: forward and reversed counts, the injection result if the protocol asks for one, time used, and all peaks above the protocol's threshold with sector, camera, CCD, pixel position, time, rate, direction and S/N.
- Commit and push after every finished field, under `results/part-<x>/`. Update `STATUS-<X>.md` at the same time.
- Do not change a threshold, a cut or the code. If something is broken, write down what you saw, skip that field, and go on. If several fields fail in the same way, stop and say so in `STATUS-<X>.md`.
- Once an hour, fetch `lead`. If `READY.md` names a newer commit, switch to it and follow what `PROTOCOL.md` says about running earlier fields again.
- Check each peak against known objects with the tool the pipeline provides. Leave sector linking and ground archives to the lead.

## 5. Finish
- Start no new field after 18:15 UTC. By 18:45 UTC push `SURVEY-<X>.md`: fields done and not done, area, counts forward and reversed, completeness if measured, a table of unexplained peaks, problems, and what was not checked. The lead uses it for `REPORT.md`.
- If your part is finished early, push `SURVEY-<X>.md` and end your turn. Do not take fields from another part.

## Keep it cheap
The computing is the work, not the talking. Run fields as background commands with a log, and wait with long sleeps. Use a subagent only for a problem you cannot solve yourself, and never Fable: the lead runs the two Fable reviews.
