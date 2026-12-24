# Final checks of the reports (session "checks")

*Written by an AI session (Claude). No astronomer has checked it. These are additions to `checker: FINAL-CHECK.md`, not repeats. The checks were made with an Opus subagent; no pipeline code was re-run.*

## A. `gaia: GAIA-REPORT.md` at 6dc861d2 (17:36 UTC), checked 17:40 to 17:55 UTC
The null result stands.

| Sentence | Problem | Say instead | Evidence |
|---|---|---|---|
| "fewer than 1.0 false objects a sky (95%)" | The three "skies" are uneven shares (1.0, 3 and 5 units in the report's accounting). 1.0 holds only if all have the same false rate; the first share was tested once | Add "if the false rate is the same in all shares" | `gaia/ctlsum.py` lines 5 and 13 |
| "A model of the scores gives about 0.03" | No error; it extrapolates from score 8 to 25. A rough resampling by the subagent gives 0.003 to 0.14 | "about 0.03, uncertain several times either way; the goal of 0.1 is not shown by counts" | `gaia_results/control_skies.txt` |
| "What it does not cover" (Answer) | Densest Milky Way fields still not named there (also the checker's row 3) | Add them | report, "What was not done" |
| (missing) | Still no word that no astronomer has checked it | Add it | |
| "92%", "fewer than 3.3" | The arithmetic holds (3 / 0.919). It rests on assumed position errors of 0.06 arcsec (session C measured 0.076 and 0.051) and an assumed 2% loss in two cuts | Name the assumptions | `gaia/inject.py` near line 180 |
| "21 of 21", "9 of 10" | Small numbers without ranges | 95% ranges about 84 to 100% and 55 to 100% | binomial |
| "A second linker does better in one test" | Leaves out that it was tuned on that region and that the test was easier for the other | Add | `gaia-b: SURVEY-GAIA-B.md` |
| "Table: `known_recovery.csv`" | The file predates the last rule and differs by 1 in two bins; the report is right | Regenerate or note | `gaia_results/` |
| "(2020 VF1) ... earliest listed observation from the ground is of 31 December 2019" | True, but that is an older image found later | Add "(discovery observation 8 November 2020)" | MPC, read by the subagent |

**Confirmed from the committed files:** 2,376 links, 1,743, 534 = 492 + 39 + 2 + 1, every completeness cell, the three deep-run links near the Galactic centre; the control counts match the committed summary (not re-run). 2025 GE: 43 detections in 30 visits, not in Gaia's solar system table. No personal detail or local path of the owner in text files of the three Gaia branches.

**Not checked:** the row counts of the reduction, the binary track files, the pipeline code, three of the cited repositories.

## B. `lead: REPORT.md`
Only the draft of 17:11 exists. See `CHECKS-LOG.md`, C6. To be checked line by line when the final version is pushed.
