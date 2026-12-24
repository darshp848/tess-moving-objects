# RESUME: how to go on if the sessions stopped (written 24 December 2026, 14:10 UTC)

**Out of date, kept as history.** The search ended on 24 December 2026 at 19:45 UTC. Most work listed here as open is done. See `FINDINGS.md`.

The account's weekly limit stood at 99% at 14:08 UTC and resets on 30 December 2026, 13:00 UTC. Sessions may stop at any point. Everything pushed is safe; assume anything not pushed is lost. This file is on `main`, which no session pushes to, so that nobody's last push is rejected.

## For a session that is still running
Commit and push after every step. Write the exact next step in your status file now. Prefer finishing one open test over starting a new field.

## For a session that starts again
Read `CLAUDE.md`, `BRIEF.md`, `CLAIMS.md` (main), then your branch: its last ten commits, its STATUS or SUMMARY file, and the end of `ADVICE.md` on `lead`. Go on from your last commit on the same branch. The old deadline (24 December, 19:45 UTC) no longer counts; take the one in the start message. A rule already written stays as it is; a test that was cut off is run again from its start.

## Order of importance
1. **S11 1-4 / S37 1-2** (`lead`, `results/followup/s11peak_rules.txt`; `s11peak.md` was not pushed yet at 14:12): two sectors, z 27.0 and 23.4; the lead's fit is a backward, nearly parabolic orbit (i 151 deg, q 16.7 au, e 1.004 +- 0.004) and a spread-out source on one DECam night (23 May 2018, nine frames, p 0.01; March 2021 did not pass, p 0.05). Needs the review from scratch asked for in `FOLLOWUP.md`, the moving-ghost test in all four outputs in BOTH sectors, a fresh check against comet lists, and a second ground night. e is within one sigma of 1: say nothing about where it comes from.
2. **Signal 3** (`lead`, `peak3_final.*`): only the known-asteroid control is missing (`asteroid_control` was null at 13:33). Then the same-day known-object checks, then the owner sees the exact text. Subaru frames wait for the owner's archive account.
3. **S17 object** (`archive-hunt`, `fable-review`): the blind review, the search in the unlinked observations of the Minor Planet Center, second measurement of the positions.
4. **S13 1-3** (`fable-followup-2`, `NOTE-FOR-G.md`): p2 is TESS TNO-9 (published). Test p1 and p3 against Candidate-1 and Candidate-3 of Han et al. 2026 in the TESS sectors that paper names.
5. **Signal 4** (`archive-hunt`): one-night stacks with the control that leaves out catalogued stars.
6. `linker`, `known-desk` (compare every orbit with Han et al. in barycentric elements at JD 2460000.5), `checker`, `methods`.
7. New survey fields last.

## Rules that never lapse
Nothing goes to the Minor Planet Center, to authors or to anyone else before the owner has seen the final text and said yes to that text. No personal detail in the repository. No word like "discovery", "new" or "first". Credit goes to Han et al. 2026 for everything in their tables.

## 14:12 UTC: limit lifted
The weekly limit was reset at about 14:10 UTC (0% used). No session needs to stop or to save usage; the old deadline (19:45 UTC today) counts again. The order of importance above still holds, and so does "push after every step".
