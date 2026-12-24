# Final check of the two reports

*Written by an AI session (checker). No astronomer has checked any of this.*

**Checked at 18:49 UTC:** `REPORT.md` on `lead`, commit `b81a1ba` (18:33), and `GAIA-REPORT.md` on `gaia`, commit `6dc861d` (17:36).

**Update 19:46 UTC, after the 19:45 deadline.** The last versions are `REPORT.md` at `84e1ec6` (19:25, 1,496 words) and `GAIA-REPORT.md` still at `6dc861d`. I read the changes since `b81a1ba` line by line. **The verdict below holds.** What changed in the TESS report: A16 is now listed as passed (a fourth unmatched Centaur; only two of its eight nights were repeated by a second session, and the report says so); A24 has now been reviewed by a second session; A18 and A20 images showing nothing are now stated, so small point 1 is fixed; point 2 is fixed. 15 confirmed minus 3 measured by others gives 4 Centaurs and 8 beyond Neptune, as the report says.

**Note 20:07 UTC.** `FINDINGS.md` (19:52) is newer than the report and says so. Where they differ it is because of later checks, for example A11 now has 19 nights (report: 16), and more sessions have looked at A16's two deciding nights. Where the two differ, go by `FINDINGS.md`. A late outside review by GPT-6.3 Astra (`assistant/reviews-by-gpt/review-of-thirteen-branches.md`) says that A11's image totals in one record do not add up (486 claimed, 476 summed) and should be reconciled before it is called confirmed without a qualifier; I did not test this.

## Last state, 20:36 UTC (this replaces the version numbers above)
Checked the edits made at 20:10: `REPORT.md` at `aa37f9d` and `GAIA-REPORT.md` at `39a02f4`. **Both are fit to read.**
- TESS: one added paragraph says `FINDINGS.md` is newer. That is right. `FINDINGS.md` (20:25) goes further than the report for some objects, for example A32 (a candidate in the report) now has five ground nights, "hours old" and not reviewed. **For the latest state, read `FINDINGS.md`.**
- Gaia: the missing "no astronomer" sentence and the densest fields are now stated (rows 1 and 2 of my Gaia table are closed), and the false-alarm wording is more careful.
- Left, both small: the TESS report is now 1,549 words against a limit of 1,500; the Gaia report still says "a Centaur at 19.7 au", which is its closest approach to the Sun.
- I did not recheck every changed object in `FINDINGS.md`. Its newest entries (A5, A17, A19, A21, A32) rest on the records of the sessions named there.

## Verdict
- **`REPORT.md`: fit to read.** I found no wrong statement that matters. All ten points of my first pass on the 17:11 draft are fixed. Small points below.
- **`GAIA-REPORT.md`: fit to read**, with one sentence to add: that no astronomer has checked it.

## What to keep in mind when reading (both say most of this themselves)
1. Every check and "review" was done by AI sessions, on public images. **No person with experience has looked at any object.**
2. "Confirmed" is the project's own word. It is not the Minor Planet Center's. Only the Center names objects. It has the 11 positions of A1 and has not answered.
3. "No match" means only: not in the lists read on 24 December.
4. Most one-month signals and many links between months are chance.

## `REPORT.md`: small points (none changes a result)
| # | Where | Point | Suggested words |
|---|---|---|---|
| 1 | Candidates row (A20) | A20 is very strong in TESS, but old camera images that should show it show no point of light. The row does not say so. | Add: "for A20 images that should show it do not." (`FINDINGS.md`) |
| 2 | Depth table, "Three fields with few or normal stars" | One of the three, S19 camera 1 chip 2, was called the crowded test field in `PROTOCOL.md`. | "Three test fields outside the Milky Way." |
| 3 | "Eight objects beyond Neptune" | One of them, A19, is tilted backward and comes in to 20 au, inside Neptune's orbit. The table shows this. | none needed |
| 4 | Public `FINDINGS.md` | It lags the report (for example it names one ground night for A24; the records have eleven). | Bring it up to the report before anyone else is pointed to it. (`OBJECTS.md`, "Disagreements") |

## `GAIA-REPORT.md`
| # | Point | Say |
|---|---|---|
| 1 | Nowhere says that no astronomer has checked it. | Add the sentence. |
| 2 | The densest Milky Way fields are searched less well. The report says so further down, not in the Answer. | Add to "What it does not cover". |
| 3 | "(2025 GE), a Centaur at 19.7 au": 19.7 au is its closest approach to the Sun (JPL). | "whose closest approach is 19.7 au" |
| 4 | The score limits were raised after looking at links. The report says so and that no control link passed even the first limit. That first limit was set on part of the same control data, so the "fewer than 1.0 false objects a sky" is not a fully blind bound. | none needed |

## Checked and right
**TESS report:** forward and reversed counts add up and match `results/pooled.json` (354 = 196 + 158; 423; 51 = 33 + 18; 28); real-object recovery 91 of 106 and 199 of 248 match the recorded bins; injection depths match the files; 99 links against 38 to 57 by chance matches `LINKS.md`; A14's nights and its review match `OBJECTS.md` and `n1_review.md`; the eight objects beyond Neptune and three Centaurs match the table; 64 open and 38 found by others match; the slow search's two changes, the asteroid removal, the backward orbits and the two disagreeing results on A9 are stated; 1,464 words (limit 1,500).

**Gaia report:** 534 = 492 + 39 + 2 + 1; 21 of 21 and 9 of 10 known objects and the completeness figures match its tables; "fewer than 3.3" follows from 92% and none found; 2020 VF1's first ground date matches JPL.

**My own independent tests earlier in the day** (details in `CORRECTIONS.md`): the orbits of A1 (rounds 9, 12) and A2 (round 14) refitted with separate code agree; the 11 rows sent to the Minor Planet Center match the lead's final file (round 18).

## Not checked
The pixels of any image. The orbits of objects other than A1 and A2. The Gaia code, its control skies and its synthetic run. The Centaur counts of known-object recovery "with well-known orbits" (73 of 79, 182 of 213), which I only traced to the session that reported them.
