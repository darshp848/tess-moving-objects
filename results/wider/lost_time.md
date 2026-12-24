# Lost time in the TESS run, 24 December 2026 (branches as fetched, state 16:50 UTC)

[M] = measured from commit or claim times and `seconds` entries. [E] = estimated by a rule. [G] = guessed. Results were deduplicated by git blob. Scripts: `fields.py`, `sess.py`, `acct.py`, `follow.py`, `known.py` in this folder.

## Three largest losses

| Loss | Hours | How measured | Cheap fix |
|---|---|---|---|
| 1. Survey machines not running the pipeline between first claim and last finished field | **about 9.0** of 39.1 machine-hours [M] | Span minus summed `seconds` (29.4 h) is 9.7 h. I took off 0.7 h for two runs whose `seconds` sit elsewhere (S37 1-2 on E [M], S43 1-1 on C, unfinished [G]). Includes failed runs. | One driver that starts the next field at once, keeps checks light enough not to fill the memory, and prints an alarm when no field has started for 5 min |
| 2. Follow-up of objects already published or listed | **about 9** session-hours [E] | Time since the session's previous commit, at most 30 min, split between the objects named. Could be wrong by a factor of 2. | Before any ground image, compare the first orbit with all printed element tables and with short-arc objects at their last observation date (`tools/d/lastobs.py`) |
| 3. Survey workers B, C, D, E without commits before their first field | **5.6** silent [M]; how much was truly idle is unknown | Gaps over 30 min. First commit to first claim is 10.0 h in total, much of it spent on tools that were used later. | Queue fields that do not depend on the gates (download and cleaning), so the search starts at READY |

The smaller loss with the easiest fix is **duplicate fields: about 2.4 machine-hours**, below.

## Time between finished fields
- Eight survey sessions, 129 field runs, 121 gaps [M]. Median gap **16.5 min**; quartiles 14.1 and 20.8; 90th percentile 26.7; longest 54.9.
- Under 14 min: 27 gaps; 14 to 20: 60; 20 to 30: 27; over 30: 7.
- Median computing is **13.8 min**, not 12 [M]. Loading alone is 8.6 h of the 29.4 h.
- Routine overhead is about 2 min per field. Twenty gaps hold 5.2 h of the excess (before the 0.7 h correction).
- Largest unexplained gap: worker D, 14:25 to 15:17, 52 min for 24 min of computing.

## Fields searched twice
- **By accident [M]:** S28 1-4 (M, then C), S34 1-3 (M, C), S34 1-4 (N, C), S37 1-2 (N, E), S8 1-2 (N, E), S20 1-1 (N, E): 1.5 h for the second runs. Each was already finished when it was claimed again.
- Also S33 1-1 (linker, J; 0.3 h) and S61 1-4 (lead, linker; 0.6 h). S9 1-1 was claimed again by E at 16:45, after N finished it at 15:05.
- I compared six pairs (S34 1-3, S34 1-4, S37 1-2, S8 1-2, S20 1-1, S33 1-1): identical forward counts in the fast range.
- Cause: the drivers of C and E read only one partner's claims. B's driver has read all claims since 13:06. The linker's notes name two of these repeats; I found no record of the others.
- **On purpose, not counted:** gate field S19 1-2 on new machines, the mask test on S9 1-3, second epochs.

## Objects followed twice or already known
- S13 1-3, three peaks: sessions E and G in parallel, then review. About 5.6 h [E]. TNO-9, probably Candidate-1 and probably Candidate-3 of Han et al. 2026. That table was in `LITERATURE.md` from **07:57**; the match was noted at 13:54.
- S7 1-4 (336, 1813) = TNO-8: E and F, 2.0 h [E].
- S3 1-3 slow = 2026 XB1: C and F, 0.9 h [E]. S30 1-3 = GCT0088: 0.5 h. S33 1-3 = 2026 GW20: 0.4 h.

## Follow-up per confirmed object
- Six objects (A1 to A6) took about 12 h, so **about 2 h each** [E]. A2 took 4.6, A1 3.3, A3 2.7; A4 to A6 0.4 to 0.6 each, probably too low because their commits are shared with other work.
- The Sector 11 object took 6.4 h over nine sessions [E] and is still only a linked candidate.

## Failures
- Out of memory: E (two fields, 10:57 and 11:00), C (two fields, about 11:07), N (S43 4-3, 14:10). E and C had run checks beside a field.
- Dropped connections: J (S27 1-3), M (S28 1-4); both resumed. J's runner also stopped for 18 min.
- All are on record; their time is inside loss 1.

## Not measured
- CPU use. Most of the 27 sessions never ran survey fields; whether their cores were idle is not in git.
- Waiting for the owner or other sessions: silence in git does not prove idleness.
- Four more survey machines started only at 12:55. From 10:32 they could have given about 9.5 machine-hours [G].
