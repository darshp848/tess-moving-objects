# Final checks of the reports (session "checks")

*Written by an AI session (Claude). No astronomer has checked it. These are additions to `checker: FINAL-CHECK.md`, not repeats. The checks were made with an Opus subagent; no pipeline code was re-run.*

## State at the end (20:48 UTC)
- **`lead: REPORT.md` and `main: FINDINGS.md`:** the points of parts B, C and E were taken up. I know of no sentence in them that is wrong in a way that matters. `FINDINGS.md` is the newer of the two, and both say so.
- **`gaia: GAIA-REPORT.md`:** part A taken up at 20:10. The null result stands.
- **A32** was added to `FINDINGS.md` as "high" at 20:37; see C23 in `CHECKS-LOG.md`.
- **Still open:** the owner's first name in a local path remains in the **git history** of 21 public branches (gone from the newest versions). Only the owner can decide on a history rewrite.
- **What no check here covers:** no person with experience has looked at any image; I did not look at image pixels or re-run the search; the survey reports of single workers were skimmed only; "no match" means only the lists named, on 24 December 2026.
- The parts below are in the order they were written. Where they differ, this summary holds.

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

## C. `main: FINDINGS.md` at 82bf73e1 (19:17 UTC), checked at about 19:22 UTC

### Should change, worst first
| # | Where | Problem | Say instead | Evidence |
|---|---|---|---|---|
| 1 | "Real, but others have measured them too" | A12 and A17 are candidates, not confirmed; A12 has one TESS sector and nothing measured by us | "A12 and A17 are candidates, not confirmed." | `OBJECTS.md` rows A12, A17 |
| 2 | "For A1, A5, A7, A28 and A29 the records cannot prove that order" | Incomplete: also A6's camera rule, part of A27; A16 and A17 rest on the other AI's own statement | Add them | `OBJECTS.md` A6, A27; `cloud-a16-ground.md`, `cloud-a17-ground.md` |
| 3 | A16, "medium to high" | `lead` lists it as a linked candidate; one session; none of 60 planted objects was recovered in its ZTF test | "medium; one GPT session, not repeated" | `OBJECTS.md` A16; `lead: ADVICE.md`; `cloud-a16-ground.md` |
| 4 | A5 and A3 rows | Disagreements between sessions are not named: A5, 28 January 2023, S/N 15.3 against 7.1; A3, three of the ten weak nights come out under 5 in other measurements | One sentence in each row | `OBJECTS.md` A5, A3 |
| 5 | A5, A11 | The Mount Lemmon sums fail one clause by the letter; the passing count was chosen afterwards | Say so | `ARCHIVE-HUNT.md` line 136 |
| 6 | "38 more signals" | A22 is one of the 38 and is named on the line above | "38, A22 among them" | `OBJECTS.md` B32 |
| 7 | Error budget | Camera 1 only (eight fields), stars not moving objects; "86 to 91" is six lost and seven gained | Add both | `cloud-errors.md` |
| 8 | "99 pass" and "86 to 91" | Two different pair counts with no word why | Name them | `LINKS.md`; `cloud-errors.md` |
| 9 | A17, "the one that passed" | It used 2013 and 2014 places, and the night that passed was the third strongest after four tries | Add it | `cloud-a17-ground.md` |
| 10 | A27, "11 nights" | 10 in the records; the 11th is from GPT alone | "10 nights, an 11th by GPT only" | `OBJECTS.md` A27; `cloud-a27.md` |
| 11 | A19 | The first camera search failed and was run again after a mask was corrected | Add it | `OBJECTS.md` A19 |
| 12 | "73 of 79 and 182 of 213" | Comets left out (10 of 16 found), decided after the look | Add it | `REPORT.md` |
| 13 | "534 objects" (Gaia) | 492 of them are Jupiter Trojans | Add it | `GAIA-REPORT.md` |
| 14 | Heading "Seen on ground nights" | A21 has no night, A3 only weak sums | "Seen from the ground" | `OBJECTS.md` A3, A21 |
| 15 | A14, second look "one session" | It repeated 2 of 13 nights | "in part" | `n1_review.md` |

### Holds
Orbit sizes and distances of all 14 table rows; night counts of A1, A2, A4, A5, A11, A13, A14, A19, A24, A29; A16's dates and image count; the A9, A10, A18 and A20 texts; credit to others for A6, A7, A12, A22, A26, A28.

### Not checked
The images; the V - T of 0.94; the camera-copy result; the earlier-discovery reports. The survey reports of the single workers (`SURVEY-*.md`, `SUMMARY-FABLE.md`, `REFLOOR.md`, `SPEED.md`, `WIDER.md`, `ARCHIVE-HUNT.md`) were not checked line by line.

## D. The last versions, 19:47 UTC
`REPORT.md` at 84e1ec6 and `FINDINGS.md` at 16f1025: points of parts B and C are taken up. The object lists of the two agree (A14, A24, A16, A29; A1, A2, A4, A5, A11, A13, A19, A27). Left: C18 (A16 "high"). `GAIA-REPORT.md` has not changed since part A.

## E. The other final reports, 19:48 UTC (skimmed, not line by line)
See C19 to C21 in `CHECKS-LOG.md`. No wording of "discovery", "new" or "first" that claims more than it should was found in the keyword hits read. No e-mail address, home path or key besides the path of C1.

## F. 20:06 UTC
`FINDINGS.md` at 9835b28 (19:54) takes up C18 to C21. `REPORT.md` stays at 19:25 and is older than the page (C22). `GAIA-REPORT.md` unchanged.
