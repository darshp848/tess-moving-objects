# Final checks of the reports (session "checks")

*Written by an AI session (Claude). No astronomer has checked it. These are additions to `checker: FINAL-CHECK.md`, not repeats. The checks were made with an Opus subagent; no pipeline code was re-run.*

## A. `gaia: GAIA-REPORT.md` at 6dc861d2 (17:36 UTC), checked 17:43 to 17:51 UTC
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

## B. `lead: REPORT.md` at b81a1bab (18:33 UTC), checked at about 18:33 UTC

### Should change
| # | Sentence | Problem | Say instead | Evidence |
|---|---|---|---|---|
| 1 | "Backward orbits were not searched on purpose." | The report then lists A19 and A9, both backward. A reader cannot see how. | Add: "A search of forward paths can still pick up some backward objects, as with A9 and A19. It does not tell how many it misses." | `FINDINGS.md`, "What was searched"; `PROTOCOL.md` |
| 2 | Candidates row: "at most one night, candidates only" | Hides the strongest evidence against two of them, both with strong TESS peaks | Add: "For A18 and A20 deep images that should show a point of light show none. A23 may well be two different objects." | `OBJECTS.md`, rows A18, A20; `survey-m: results/followup/m_pairE.md`; `safeguards: SAFEGUARDS.md` |
| 3 | "Shuffled images give 1.2 +- 0.5 false signals per field" (under the 14-and-more line) | It is +- 0.4 (my error of round 2), from three fields, and for the whole fast range: 0.7 below 14 pixels a day, 0.5 above. The row "under 14" gets no warning, though the same rate could explain most of its unexplained signals | "In the fast range as a whole, shuffled images give about 1.2 +- 0.4 false signals per field (three fields only). That could explain most unexplained fast signals, below 14 pixels a day too." | `fable-review: review/reversed/README.md` lines 354 to 357 |
| 4 | A1: "27 nights, 2004 to 2024" | The nights run to 2026 | "2004 to 2026" | `OBJECTS.md`, A1, "Nights alone" |
| 5 | "very probably several unconfirmed candidates (1, 3, 5 and 6)" | The master list grades them apart: 5 firm (it is 2025 VS38), 1 and 3 very probable, 6 only probable | "Candidates 5 (now 2025 VS38), and very probably 1 and 3, probably 6" | `OBJECTS.md`, B2, B3, B7, B24 |
| 6 | "A second AI session measured two of them again" (A14) | True now. The table says "Reviewed: yes" without that limit | In the table: "in part" | `lead: results/followup/n1_review.md` |
| 7 | A24 "11 nights" | Still no outside review (the report says so). No change needed beyond that | | |

### Holds
130, 4 and 23 fields; the table of forward, known and reversed counts (recomputed from the field files); 91 of 106, 199 of 248, 6 of 38, 4 of 64; the depth table; "at most 73%"; a and q of every object that gives them; 64 open signals; 99 links against 38 to 57; A9's 5.1 and 4.3; 11 positions sent and nothing else.

### Not checked
Image pixels, `OBJECTS.csv`, the search code. A later version of the report is checked again.

## B2. `lead: REPORT.md` at 19:09 UTC
Items 1 to 5 of part B are done. Left: C15 (A19 nights and a) and C16 (A16, A17) in `CHECKS-LOG.md`. Nothing else in the changed lines was found wrong.
