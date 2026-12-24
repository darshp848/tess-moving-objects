# Task: survey worker (ends 24 December 2026, 19:45 UTC)

Your prompt gives your letter: B, C, D or E. Below, `<X>` is that letter and `<x>` the same in lower case. Read `CLAUDE.md` and `BRIEF.md` first and follow them exactly. You run the lead's finished pipeline on your fields. You do not change it.

| Worker | Fields | Order | Partner |
|---|---|---|---|
| B | part B of `FIELDS.csv` | first to last | D |
| C | part C | first to last | E |
| D | part B | last to first | B |
| E | part C | last to first | C |

Part A belongs to the lead.

## 1. Check that you are the only worker with this letter
Run `git fetch origin`. If `origin/survey-<x>` exists and its `STATUS-<X>.md` was pushed less than 45 minutes ago, another session has this letter: stop and end your turn. If the branch exists but is older than that, continue from it. Otherwise create it from `origin/lead`.

## 2. Until the go-ahead: useful side work
The go-ahead is the file `READY.md` on `origin/lead`. The lead writes it only after gates G0 to G4 have passed. Check for it at least every 10 minutes with `git fetch origin` and `git show origin/lead:READY.md`. Stay inside the turn the whole time, because the machine pauses a few minutes after a turn ends.

While you wait, build and test the tool for your letter under `tools/<x>/`, and push it with a short note on how it was tested:

- **B, ground archives.** Given a predicted position, time and motion, find the matching exposures and cutouts in ZTF, Pan-STARRS1, NOIRLab DECam and SkyMapper. Test it on a known faint outer solar system object whose position you get from JPL.
- **C, linking.** Given tracks from two sectors, say whether one distant orbit fits both, with TESS's own position. Test it on a known object seen in two sectors, and on wrong pairs to measure how often it links by chance.
- **D, known objects.** Given a track (time, position, rate, direction), list every known object that could cause it, including those announced since November 2026. Test it on known objects and on empty positions.
- **E, independent search.** Without reading the code in `search/`, write a small direct shift-and-stack for one tile. Test it blind on (54598) Bienor, Sector 19 camera 1 CCD 2. It will be used later to check peaks with separate code.

Search no new field before the go-ahead. When it appears, finish or park the side work within 20 minutes and go to step 3. If it is still missing at 14:30 UTC, or `STATUS.md` on `lead` says building has stopped, push your tool and its test, and end your turn.

## 3. Set up
- Merge the `origin/lead` commit that contains `READY.md` into your branch. Run the code at the exact commit that `READY.md` names.
- Run the check on a known object that `READY.md` or `PROTOCOL.md` gives. If none is named, run the full pipeline blind on Sector 19 camera 1 CCD 2 and look for Bienor afterwards. Compare with the lead's numbers. If they do not agree, write that in `STATUS-<X>.md`, push, and do not search any new field until you know why.
- Push `STATUS-<X>.md` as soon as the check has finished.

## 4. Run your fields
- Before each field, fetch your partner's branch. Skip any field listed in the partner's `CLAIMS-<letter>.csv`. Then add the field with the time to your own `CLAIMS-<X>.csv` and push that before you start.
- For every field: forward and reversed counts, the injection result if the protocol asks for one, time used, and all peaks above the protocol's threshold with sector, camera, CCD, pixel position, time, rate, direction and S/N.
- Commit and push after every finished field, under `results/part-<x>/`. Update `STATUS-<X>.md` at the same time.
- Do not change a threshold, a cut or the code. If something is broken, write down what you saw, skip that field, and go on. If several fields fail in the same way, stop and say so in `STATUS-<X>.md`.
- Once an hour, fetch `lead`. If `READY.md` names a newer commit, switch to it and follow what `PROTOCOL.md` says about running earlier fields again.
- While the next field runs, vet the peaks of the last one: known objects, images of the track, the E tool if it is ready. Leave the final verdict on any candidate to the lead.
- When you and your partner have finished the part, add fields by the selection rule the lead wrote down. Push the list of added fields before you look at any of them. If no rule is written down, stop there.

## 5. Finish
- Start no new field after 18:15 UTC. By 18:45 UTC push `SURVEY-<X>.md`: fields done and not done, area, counts forward and reversed, completeness if measured, a table of unexplained peaks, problems, and what was not checked. The lead uses it for `REPORT.md`.

## Usage
Do not save tokens. Use as many Opus subagents as help with vetting, building and checking, and a Fable subagent for a hard call or for a second look at a promising peak. The limits are the machine (4 cores: one heavy computation at a time) and the evidence rules, not usage.
