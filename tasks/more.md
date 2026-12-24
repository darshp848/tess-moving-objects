# Five more sessions, 24 December 2026, from about 12:45 UTC

The owner approved more Opus, Fable and Sonnet sessions to go faster. Read `CLAUDE.md` and `BRIEF.md` (main), then on `origin/lead`: `STATUS.md`, `PROTOCOL.md`, `READY.md`, `FOLLOWUP.md`, the end of `ADVICE.md`. All rules there apply. Send nothing to anyone. No personal detail of the owner in any file or request. Each session has its own machine and its own branch, made from `origin/lead`. Push after every step. Take times from the machine's clock, never by guess.

**Archives are shared by all sessions:** at most 4 parallel requests to one host from each session, with pauses after an error. A slow archive is a reason to wait, not to send more.

## Sessions H and J (Opus): survey workers for part A
Part A of `FIELDS.csv` has 24 fields that nobody has started, because the lead is busy with follow-up. The lead gives them up. Follow `tasks/worker.md` from step 3 on, with these letters:

| Worker | Branch | Fields | Order | Partner |
|---|---|---|---|---|
| H | `survey-h` | part A without the four gate fields | first to last | J |
| J | `survey-j` | part A without the four gate fields | last to first | H |

Results under `results/part-a/`, claims in `CLAIMS-H.csv` and `CLAIMS-J.csv`, status in `STATUS-H.md` and `STATUS-J.md`. Skip a field that already has results on `lead`. When part A is done: take untouched fields of parts B and C from the **middle** of the list, after reading the claims of B, C, D, E and your partner, because those four workers only read each other's. Leave follow-up of peaks to session G and the known-object check to session K: give each peak in your status table and go on with the next field.

## Session G (Fable): second follow-up session, branch `fable-followup-2`
Same work and rules as session F in `tasks/fable.md`. Read F's `CLAIMS-FABLE.csv` first and write your own `CLAIMS-G.csv`. Order at the start:
1. S11 1-4 fast (973.4, 1831.6), z 27.0, V about 21, RA 211.267 Dec -30.087 at BTJD 1610.34, 13.2 px/day. Worker E has started: read what is there, tell E in your claims file that you take over, and go on. So bright an object without a match is most often a comet, an object with a poor orbit, or a reflection: test those three first.
2. The three slow peaks of S13 1-3 (E's rule for unused images is on `survey-e`), then S7 1-3 slow z 9.55 and fast z 10.6, S30 1-3 fast.
3. After that, every new peak of z 8 or more that session K finds no known object for.

## Session K (Sonnet): known-object desk, branch `known-desk`
Worker D's tool (`tools/d`) finds known objects that `search/known.py` misses, but only D has the list of recently reported objects, so the other workers' checks stay open. You close that gap for everyone.
1. Run the tool's own tests. Build the full list: MPC orbits, JPL comets, recently reported orbits without designation, MPC isolated tracklets of the month, the published TESS objects of Han et al. 2026 with the CCDs they were found on.
2. Collect every forward peak of z >= 7.0 from all branches (`lead`, `survey-b` to `survey-j`), run it through the list, and write `KNOWN.csv`: field, range, x, y, z, best match, distance in pixels, difference in speed, how sure (match, weak, none), lists searched, time. Never call a weak match a match.
3. Compare with what the worker wrote. Where you differ, write one line in `KNOWN-DIFF.md`, newest first.
4. Repeat every 20 minutes for new peaks until 19:00 UTC.
Only checking and bookkeeping: no verdicts on what is real.

## Session P (Opus): linking desk, branch `linker`
1. Every 15 minutes collect all peak lists with z >= 6.5, forward and reversed, from all branches, and run the linker (`tools/c`, `python -m search.chance`) over all pairs of sectors at once, not only inside one worker's part.
2. For each unmatched peak of z >= 7.5, list which later or earlier CCD should show it (`orbit.predict`), whether that field is done, and write the ten most useful fields that are not done into `NEXT-FIELDS.md`, newest first, so that workers can move them forward. Write each box before the field is loaded.
3. Keep the chance rate honest: count links among reversed peaks and among forward lists shifted in position, and give both beside every link. Not below z 6.5 without a fresh calibration, written down first.
4. Links that pass go into `LINKS.md` with orbit, chance count and both cutouts, and are handed to F or G by a line in that file.

## End
H and J: `SURVEY-H.md`, `SURVEY-J.md` by 18:45 UTC, no new field after 18:15. G: `SUMMARY-G.md` by 18:45. K and P: final files by 19:10. The lead uses all of them for `REPORT.md` at 19:45.
