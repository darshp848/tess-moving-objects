# Fact-check of the frozen draft (review_v1), statement by statement

**This is the review of an earlier version of the draft.** The errors it lists were corrected afterwards. That version, called `review_v1` below, is not in the repository, so the line numbers do not fit the present `main.tex`.

25 December 2026. Made by an AI session (Claude). No astronomer has checked it. Only this file was written; nothing was sent anywhere.

- **Draft:** `paper/review_v1/main.tex` with its tables. "L" is the line in that file. The live `paper/main.tex` had already changed when this was done.
- **Evidence:** `branch:path:line` in the repository. OF = `paper/data/objects_facts.md`, SN = `paper/data/stats_notes.md`, RN = `paper/data/refs_notes.md`; these give further primary lines. "own" = computed here from the files, with scripts in the session's scratch folder (not kept in the project).
- **Verdicts:** right, WRONG, IMPRECISE, NOT IN RECORDS. Arguments and opinions are not listed.
- **Limits of this check:** no image was opened. Statements about papers were checked against RN, not against the papers. A row that cites OF, SN or RN without a primary line was not traced further than that line of the notes.

## 1. Tables, compared by script

| What | Result |
|---|---|
| `tab_positions.tex`, 191 rows, against the psv files (time, RA, Dec, both errors, magnitude, band, station) | **0 differences.** No psv row is left out. |
| The ten marks "not submitted" | right: A19 six, A24 two, A32 two (`main:assistant/report/mpc-added/README.md:3`). 181 were submitted. |
| Residual columns against `residuals.csv` | 0 differences |
| `tab_orbits.tex` against `orbits_fit.json`; chi-square recomputed from the residuals | 0 differences |
| `tab_tess.tex`: rate, distance, telescopes, r, H_r, D against `derived.json`, `tess_best.json` | 0 differences. A24's r rests on one image, A32's on two. |
| All 27 z values of `tab_tess.tex`, and P1 and A9, against the search output (JSON files on `lead`, `survey-b/c/e/h/j/m/n/p`, `linker`, `refloor`) | 0 differences at the printed digits. Every peak lies within 0.06 px of its listed place. |
| `numbers.tex` | right: 191 positions; 126 nights; 122 within 2 sigma; median 0.056; largest 0.52; rms 0.74 sigma; max 2.29 sigma; chi-square 209.2 for 310 |

The z values read: A1 10.20, 6.67. A2 8.60, 8.00, 10.23. A5 8.42, 8.22, 6.79. A11 9.60, 15.12, 8.04. A13 7.30, 8.26. A14 13.07, 11.99. A19 9.92, 11.26, 16.63, 14.72. A24 9.03, 8.06, 8.80. A27 11.70. A32 8.20, 10.11. A35 8.45. A36 8.53. P1 11.04, 11.52. A9 27.01, 23.40.

## 2. Do the sentences on the procedure hold for all twelve?

| Sentence (L89, L68, L34) | Holds for | Does not hold for |
|---|---|---|
| Each position comes from a single image | all twelve (psv remarks). Pan-STARRS rows are single-exposure warps, resampled. | - |
| Tied to Gaia stars in the same image | all twelve (`astCat` Gaia3 in every row) | - |
| Time is the middle of the exposure | all twelve | - |
| Before the report a second session measured the same images | eleven; A32's six by Claude and GPT, eight by two GPT sessions (`main:FINDINGS.md`, OF:435) | **A1**: the reported place is the mean of two codes of one session (`lead:results/followup/peak3_final.md:43-49`). A separate review had measured the images earlier (`lead:results/followup/peak3_review.md:42-46`), within 0.06, once 0.08 arcsec. |
| Both S/N 5 or more, 0.15 arcsec and 3 sigma, 1 s | A11, A14, A35, A36 and the ten added positions (`report-2:report-2/HOW.md:5-10`) | **A2, A5, A13, A19, A24, A27, A32** used 0.1 arcsec or 2 sigma (`main:assistant/reviews-by-gpt/cloud-mpc-comparison.md:5`, `main:tasks/mpc-report.md:26`); largest difference 0.078 arcsec, so they also meet the later rule. **A1** had no such rule. |
| No group of nights movable by more than 10 arcsec, tested before the report | A11, A14, A35, A36 | The rule was added on 25 December (`report-2:tasks/mpc-final-2.md:3,9`), after **A1 and seven others** had been sent. **A19 as sent fails it**: 17.3 arcsec (`arcs-1:arcs/RESULT.md:54`). A13 as sent 9.5 (`:53`). With the added positions all twelve pass (own, linear: A13 8.0, A14 4.5, A32 2.2, A1 0.6, others below). |
| A last session checked the file, the header times and the images | file: all | **Images: not opened** in the last check of the nine (`mpc-final:mpc-final/RESULT.md:84`), of A11 and A14 (`mpc-final-2:mpc-final-2/RESULT.md:42`), and for A35 only one image was measured again (`mpc-final-4:mpc-final-4/RESULT.md:87`). GPT-6.3 Astra did measure all 11 images of A35 and of A36 in a separate final review (`main:assistant/reviews-by-gpt/cloud-final-review-a35.md`, `...-a36.md`). **Header times:** no stored start for A24, A27, A32 (`mpc-final:mpc-final/RESULT.md:80`). |
| find_orb and layup give the same orbits | ten (`bench-1:BENCH.md:6`) | layup **was** run on A35 and A36 with the same chi-square (`mpc-final-4:mpc-final-4/RESULT.md:9-15`, `mpc-final-5:mpc-final-5/RESULT.md:13-19`). Only find_orb was not. |
| chi-square equals that of the fit before the report | nine | **A19, A24, A32**: see L93 below |
| First seen as blind signals | all twelve | A13's first peak (z 7.30) is below the limit of 7.5; its pair was picked from about 120 pairs. The draft says so. |
| Station letters | all twelve agree with the station codes in the psv files | - |

## 3. Abstract

| L | Statement | Verdict | Evidence |
|---|---|---|---|
| 17 | bodies beyond 4.5 au | right | `lead:PROTOCOL.md:10` |
| 17 | agents wrote programs, ran the search, wrote the paper; person not an astronomer; no astronomer checked | right | `lead:REPORT.md:16`, `lead:results/OBJECTS.md:1-10` |
| 17 | "The search covers 144 fields ... Twelve signals ..." | IMPRECISE | Ten of the twelve come from the 144. A1 came from test field S23 1-2, A35 from second-look field S69 1-4 (`data/fields.csv:79,169`; `lead:PROTOCOL.md:3`). |
| 17 | "at rates of 1-18 pixels per day" | IMPRECISE | 3 of the 14 extra fields were searched in the slow range only (`survey-p:survey-p/RESULT.md:12`, SN section 1) |
| 17 | 91 of 106 and 199 of 248 down to V 22 | right | own from the 130 survey files; SN section 2 |
| 17 | ten ground-based telescopes | right | letters in `tab_tess.tex`: B C D E M P S V Y Z |
| 17 | arcs of 2-24 yr | right | A13 2.0, A36 24.0 (own) |
| 17 | rms range, 191 positions, 126 nights, 122 of 126 | right, one remark | 126 are object-nights; 121 different station-nights (own) |
| 17 | nine with a 33-69 au, two Centaurs, one retrograde i 108, q 20.1 | right | `tab_orbits.tex` |
| 17 | r about 21.9-22.7 | right | `tab_tess.tex` |
| 17 | all twelve reported to the MPC, no answer | right | dates 24 and 25 December; READMEs in `main:assistant/report/` |

## 4. Introduction and Section 2.1

| L | Statement | Verdict | Evidence |
|---|---|---|---|
| 22 | four cameras, four CCDs of 12 by 12 degrees, about 27 days, more than a thousand images | right | general; images per field 968 to 3,879 (SN section 5) |
| 22 | one full-frame image shows moving objects "only to about 17th magnitude" | NOT IN RECORDS | RN describes Woods 2021 as over 90% complete to V 19 with single-frame detections, which speaks against 17 |
| 22 | Holman and Payne estimates; Rice 17 candidates in two sectors; de la Fuente two of them | right | RN |
| 24 | Han: eleven new TNOs, eight candidates, 572 fields, each of the eleven confirmed | right | RN |
| 24 | "Theirs is the first confirmed yield of this kind from TESS" | NOT IN RECORDS | nothing read says "first" |
| 24 | faster rates up to 18; Centaurs at 5-30 au | right | `lead:PROTOCOL.md:10` |
| 32 | 24 and 25 December 2026; four models | right | session headers on the branches |
| 32 | "rented cloud computers" | NOT IN RECORDS | cloud: yes; "rented": not stated. The assistant session worked outside the cloud (`main:assistant/README.md:1-6`) |
| 32 | "shared one public code repository" | IMPRECISE | public only since the afternoon of 24 December (`lead:results/OBJECTS.md:6`) |
| 32 | eight sessions ran the survey | right | branches survey-b, c, d, e, h, j, m, n; the lead also ran four survey fields |
| 32 | D. Patel gave permission for every report that left the project | partly NOT IN RECORDS | A1: `lead:ADVICE.md:142-143`, `lead:REPORT.md:16`. For A35, A36 and SkyDex the files read say "sent" but not who allowed it. |
| 34 | thresholds fixed on four test fields before any survey field was loaded | WRONG for one test | The z limit was. The segment test of the slow range was loosened at 10:50 UTC, after the survey had begun, on four fields that include S50 1-2 (`lead:PROTOCOL.md:76`, `lead:REPORT.md:47`). |
| 34 | rule before the image; not always provable | right | `lead:results/OBJECTS.md`, "Rule before the look" of A1, A5, A27, A29 |
| 34 | a position only if two sessions measured it separately | right as an aim; A1 see section 2 | - |

## 5. Methods: images, search, fields, depth

| L | Statement | Verdict | Evidence |
|---|---|---|---|
| 38 | quality flags, smooth background, bins of 1 h and 3 h | right | `lead:PROTOCOL.md:6` and its slow-range part |
| 38 | 283,452 images in 130 fields | right | own, SN section 5 |
| 40 | blocks 128, knots 2 d and 9 d, 32 and 16 components | right | `lead:PROTOCOL.md:7` |
| 40 | 35-75% of the light lost | right | `lead:PROTOCOL.md`, methods notes |
| 40 | (left out) known asteroids V < 19 faster than 20 px/day are cut out by their catalogued place | IMPRECISE by omission | `lead:PROTOCOL.md:8`; matters for "without using their positions" (L17, L160): true for the counted signals |
| 44 | fast 6-18 px/day, 4.5-32 au; slow 1-6, 20-160 au; 21 arcsec | right | `lead:PROTOCOL.md:10` |
| 44 | 1 to 2 million and 60,000-80,000 orbits | right | SN section 5 |
| 44 | "each evaluated at every pixel" | IMPRECISE | at every pixel of its own 256 x 256 tile; each tile has its own set (SN section 5) |
| 44 | retrograde orbits left out, some caught | right | `lead:PROTOCOL.md:10` |
| 44 | about 14 minutes on four cores | right | `wider:results/wider/lost_time.md:18` |
| 46 | definition of z, segment tests, 65%, limits 7.5 and 6.5 | right | `lead:PROTOCOL.md` |
| 50 | 130 fields of camera 1; two not planned | right | `lead:FIELDS.csv` has 128; extra S46 1-4 and S48 1-2 |
| 50 | "in Sectors 1-23 and again ... in Sectors 27-48" | IMPRECISE | the fields are in Sectors 1-13, 17-23 and 27-39, plus S46 and S48 (own from `fields.csv`) |
| 50 | mostly 12 and 24 degrees from the ecliptic | right | 65 and 64 fields, one at 5.8 (own) |
| 50 | 14 more in S42-44, 70, 82, 83; 1170 sq deg | right | `survey-p:survey-p/RESULT.md:12` (1,172) |
| 50 | 4 test and 32 second-look fields, not counted | right | SN section 1. A1 and A35 come from them. |
| 58-60 | Table 1: 423/316/28, 196/100/33, 158/26/18 | right | own; `lead:REPORT.md:41-43` |
| 71 | 1.2 +- 0.4 from seven signals in six trials | right | `fable-review:review/reversed/README.md:354` |
| 73 | 91/106, 199/248, (90, 197), 87 and 160 objects | right | own; SN section 2 |
| 73 | V 22.15 +- 0.04 and 22.09 +- 0.05 | right | `checks:CHECKS-LOG.md:140` |
| 73 | 6 of 38 and 4 of 64 brighter than V 21 missed | right | own |
| 75 | 400 planted per range in four fields; 22.0-22.2, 21.6-21.8; 21.2, 20.6 | right | `lead:results/gates/injection_*.txt:13` |
| 75 | V - T = 0.65; slow objects redder | right | `main:assistant/papers-check/methods.md:49-57` |

## 6. Methods: follow-up, positions, orbits

| L | Statement | Verdict | Evidence |
|---|---|---|---|
| 81 | "The whole CCD is searched as before" | IMPRECISE | S57, S58 and S85 were strips of 256 rows, placed with orbits from ground images (`refloor:REFLOOR.md:51-60, 84-89, 100`) |
| 81 | 99 against 38-57; 114 against 48-83 | right | `linker:LINKS.md:230-242, 267-279` |
| 83 | region arcseconds to an arcminute wide within weeks | right for the cases read | for example 12.6 x 36.8 arcsec, `survey-m:results/followup/m_pairA.md:14-20` |
| 83 | "Some objects were first seen in ZTF, others directly in DECam" | IMPRECISE | A1 was first seen in summed CFHT u images (`lead:results/followup/peak3.md:47`) |
| 83 | 50 or more displaced places | right | OF, several |
| 85 | "MegaCam on CFHT" (also L201, L208) | IMPRECISE | the 2001 CFHT image of A36 is from CFH12K (remark in `main:assistant/report/mpc-a36/TMOA36.psv`) |
| 89 | procedure of the positions | see section 2 | - |
| 89 | "scatter as little as SExtractor and SCAMP: 0.04 against 0.05" on 94 images | IMPRECISE | 0.043 and 0.039 against 0.046, "no difference shown"; tested were the two programs behind A24, not all measuring programs; the outside chain also used PSFEx (`bench-1:BENCH.md:17`) |
| 93 | new program, DE440, JD 2460000.5, barycentric | right | `paper/code/orbits.py` |
| 93 | "The chi-square of every object equals that of the earlier fit made before the report to the MPC" | WRONG for A19, A24, A32 | sent files: 10.8/10, 40.7/50, 10.0/22 (`arcs-1:arcs/RESULT.md:54,62,56`); draft: 13.5/22, 46.5/54, 10.9/26, which equals a fit made **after** the report (`mpc-final-3:mpc-final-3/RESULT.md:18`) |
| 95 | phase slope 0.14, D formula, V - r 0.6, albedo 0.25-0.04 | right | `paper/code/derived.py` |

## 7. Results

| L | Statement | Verdict | Evidence |
|---|---|---|---|
| 102 | JD 2460000.5 is 2023 February 25 | right | own |
| 108 | A13's S20 signal below 7.5 | right | z 7.30 |
| 108, 68, 123 | "path of the first blind signal", "sector in which each was first seen", "Rate is from the first sector" | WRONG for A32 | The figures and the rate use S37 (the stronger peak, `paper/code/gettess.py`); the table lists S10 first. The rate is 6.20 in S10 and 6.22 in S37, so the printed 6.2 holds. |
| 121 | S61 in a later version 6.46 | right | `refloor:REFLOOR.md` |
| 122 | A35 S107 6.3, S1 5.9; A36 S56 2.3 where 4.5 expected | right | OF, A35 and A36 |
| 135 | TMO0003 and TMOA02 to TMOA36 | right | psv files |
| 140 | missing numbers "belong to signals that failed, that others had found, or that are still open" | IMPRECISE | A4, A16, A29 were confirmed on several nights but not reported (L166); A3 and A21 appear in sums only |
| 142 | nine beyond Neptune's a and prograde; groups by e, q, i, a | right | `tab_orbits.tex` |
| 142 | A5 and A13 within 0.1 au of 2:1 and 7:2 | right | 47.751 and 69.40 against 47.73 and 69.31 (own, Neptune's barycentric a 30.069) |
| 142 | "(47.8 and 69.4 au)" | IMPRECISE | 47.7 and 69.3 |
| 144 | A14 and A24 "with orbits between those of Saturn and Neptune" | WRONG for A14 | A14 has e 0.449 and aphelion 39.1 au. A24's is 29.4. The a and q printed are right. |
| 144 | A19 i 108, a about 245, q 20.1 | right | `tab_orbits.tex` |
| 144 | A19 "was near perihelion in all our images" | WRONG | it was inbound at 30.1 au (2013) to 23.8 au (2021), perihelion about 2030 (own) |
| 144 | "when the first or last night is dropped, a moves by more than its formal error" | WRONG for the printed fit | all 14 positions: 245.412 +- 0.077; without the first night 245.416, without the last 245.410 (own). `arcs-1:arcs/RESULT.md:6`: "It no longer hangs on its first and last night." True only for the 8 sent positions: 245.39 +- 0.21, then 249.8 +- 4.7 and 239.2 +- 5.9 (own). |
| 154 | chi-square, scatter, largest residual, left-out nights, A13's first night, 0.8 arcsec | right | own |
| 156 | TESS tracks within "about 5 arcsec, a quarter of a TESS pixel" | IMPRECISE | A24 0.32 px = 6.7 arcsec (`mpc-2:mpc/A24.md:33`), A5 0.31 px = 6.5 (`mpc-2:mpc/A5.md:12`), A32 S37 within 7, S10 within 15 (`mpc-3:mpc/A32.md:35`), single points of A2 8.3 and A13 9.8 (`mpc-1:mpc/A2.md:23`, `A13.md:21`) |
| 160 | 442 matched signals; 38 more | right | 316 + 100 + 26; `lead:results/OBJECTS.md:637-674` (B1 to B38) |
| 160 | among them TNO-8, TNO-9, Candidate-5 | right | B4, B1, B24 (`lead:results/OBJECTS.md:640, 637, 660`) |
| 160 | "missing from the orbit catalog" | IMPRECISE | many have MPC designations with short arcs (B6, B9-B14, B17, B19, B20, B28-B31, B37), and B18, B26, B27, B38 are known comets; the main catalogue match did not name them (`:633`) |
| 160 | "one object of Cerati" | WRONG | B5 GCT0088, B8 GCT0130, B25 GCT0229 and B6 GCT0204 are firm; B21, B23, B32, B35, B36 very probable or probable (`lead:results/OBJECTS.md:641, 642, 644, 657, 659, 661, 668, 671, 672`) |
| 162 | compared with MPC orbits, isolated tracklets, JPL, SkyBoT | right | SkyBoT did not answer every session or night (`mpc-3:MPC-3.md:30`), but a GPT session got answers (`mpc-final:mpc-final/RESULT.md:85`) |
| 162 | compared with "the Dark Energy Survey" list | IMPRECISE | the DES table was read for A1, A2, A5, A11, A13 only, by tilt and node (`main:assistant/earlier-discoveries/survey-papers.md:1,37`). For A27 it was not reached (`lead:results/OBJECTS.md:545`); for A14, A19, A24 and for A27, A32 it was "not searched table by table" (`.../a14-to-a26.md:59`, `.../a28-to-a32.md:49`). For A35 and A36 no comparison is recorded (`mpc-final-4:mpc-final-4/known.md`, `mpc-final-5:mpc-final-5/known.md:9-23`). DES objects with a designation are in the MPC file. |
| 162 | "Nothing matched" | right, with a remark | A11 and A14 are weaker: A11 had 14 designations of 1982-1987 "not decided", A14 two tracklets (`identity-3:identity/RESULT.md:16-17`); A11 and A14 got new positions later |
| 162 | A11's 2012 images from a survey of distant objects; A35 2016B-0288; other teams searched A36's images | right | `report-2:report-2/HOW.md:18`; `mpc-final-4:mpc-final-4/RESULT.md:63`; `mpc-final-5:mpc-final-5/known.md:5` |
| 162 | positions of about 108 objects held back | IMPRECISE | 108 in `identity-3:identity/RESULT.md:91`; 110 in the newer `mpc-final-5:mpc-final-5/RESULT.md:99` |
| 166 | A4, A16, A29 on 3 to 8 nights; A3 and A21 only in sums | right | 6, 8, 3 (OF:641-644) |
| 168 | P1: S70 and S83, 11.5 and 11.0, near 9 au, 0 of 65,200, S/N > 30 expected | right | `survey-p:survey-p/RESULT.md:79-86` |
| 168 | A9: 27 and 23, S11 and S37, retrograde, a tenth of the light | right | `lead:results/followup/s11peak.md` |
| 170 | Gaia: 534 objects at 5.5-30 au, all known | right | `gaia:GAIA-REPORT.md:6` |
| 170 | "the Gaia DR4 table of unmatched detections" | IMPRECISE | the on-board detection log, 154.76 billion rows, July 2014 to January 2020, of which the 1.42 billion listed as detections without a source were used (`gaia:GAIA-REPORT.md:1, 6, 18-21`) |

## 8. Limits, discussion, closing parts

| L | Statement | Verdict | Evidence |
|---|---|---|---|
| 176 | A1, A5, A29, part of A27: order not provable; A19 first missed through a star mask | right | `lead:results/OBJECTS.md`; `main:FINDINGS.md:38` |
| 178 | A36: four, then more; one blind sector; 10.6 against 10 | right | `main:FINDINGS.md:88` |
| 180 | half of the TESS star places off by over 1.9 arcsec | right | `main:FINDINGS.md:74` (3,684 star places, camera 1) |
| 182 | "up to 0.3-0.5 mag ... we did not find out why. A14 is measured at r 21.7 in 2018 and 22.6-22.9 in 2009" | WRONG as an example | A14 was at 18.1 au in 2009 and 14.9 au in 2018. Distance gives 0.90 of the 1.04 mag; 0.14 mag is left (own). `mpc-1:mpc/A14.md:11` says "when it was nearer". What is not explained is 2009 being up to 0.3 mag fainter than in older notes (`:48`). |
| 184 | grid three times coarser; 64 signals open | right | RN; `lead:results/OBJECTS.md`, section C |
| 188 | "The faster range adds the two Centaurs, which a search limited to 6 px/day would have passed over" | IMPRECISE | also A19 (8.2-9.5 px/day in its four sectors). A2 (6.05-6.29) and A32 (6.20, 6.22) are at the edge and were also seen in the slow range. |
| 188 | "The twelve ... the way Han found theirs"; imaged many times | argument | - |
| 190 | about half of the pairs expected by chance | right | 38-58% and 42-73% |
| 192 | "did in two days what would take a small group much longer" | NOT IN RECORDS | opinion |
| 192 | light time, sky map, one colour, 74 s | right | 00:21:25 to 00:22:39 UTC (`report-2:report-2/HOW.md:20`) |
| 192 | "Other sessions found these errors" | NOT IN RECORDS for the 74 s | HOW.md:20 does not say who noticed; it reads as a report by the session that made it |
| 206 | dates sent; ten not submitted; SkyDex pages | right | `main:assistant/report/mpc-*/README.md` |
| 208 | facilities | right except CFH12K (see L85) | - |

## 9. Appendix notes

| L | Object | Verdict | Evidence |
|---|---|---|---|
| 217 | A1: 6.7, 3%, seven DECam nights, S/N 28, 0 of 691 | right | `lead:results/followup/peak3.md:11, 45`; `lead:results/OBJECTS.md:135` |
| 219 | A2: three sectors, five telescopes, 2009-2024, 0.5 mag, five of 15 faint | right | `main:FINDINGS.md:29`; `mpc-final:mpc-final/RESULT.md:9`. Five includes ZTF and Mt Lemmon sums; the table shows three (D, P, S). |
| 221 | A5: three nights, control failed, 28 January 2023 | right | `main:FINDINGS.md:31`; `mpc-2:mpc/A5.md:20` |
| 223 | A11: oldest images faint and too bright; search not blind | right | `second-1:second/RESULT.md:11` |
| 225 | A13: pair no better than chance; one failed test; two years | right | `main:FINDINGS.md:33` |
| 225 | A13 "S/N up to 39" | IMPRECISE | 39 in `main:FINDINGS.md:33`, 47.6 in the newer `mpc-1:mpc/A13.md:9` |
| 227 | A14: 2 of 11; two sets of faint images; 77 images, S/N 14, 0 of 1000 | right | `main:FINDINGS.md:34`; `a14-blind:a14-blind/RESULT.md:10, 18` |
| 229 | A19: four sectors, half a pixel, one telescope, mostly one faint image per night | right | `survey-n:STATUS-N.md:330-333`; four of the five added nights have one image |
| 231 | A24: DECam image of 2018 predicted "to 2.5 arcsec" | right, one remark | the source lies 2.5 arcsec from the middle of a region of 12.6 x 36.8 arcsec (`survey-m:results/followup/m_pairA.md:14-20`) |
| 231 | A24: "Three more nights show it but failed the rule" | WRONG | the three are 8 November 2018, 18 November 2021 and 2 July 2022 (`lead:results/OBJECTS.md:492`). 8 November 2018 is one of the 17 reported nights (`tab_positions.tex`; `mpc-2:mpc/A24.md:51`). Two remain. |
| 231 | A24: eleven of 17 nights with one image | right | `mpc-final:mpc-final/RESULT.md:15`; own |
| 233 | A27 | right | OF, A27 |
| 235 | A32: both blind; within 1.5 arcsec; eight of 14 by GPT | right | `main:assistant/reviews-by-gpt/cloud-a32.md:5`; `mpc-final:mpc-final/RESULT.md:17` |
| 237 | A35: S/N 47, 0.5 arcsec; 30% broader | right | `three-1:three/RESULT.md:23`; `main:FINDINGS.md:82` |
| 239 | A36: three SDSS positions, S/N 7-8 | right | two of 2000, one of 2001. The final review gives 8.2, 9.2, 10.6 (`main:assistant/reviews-by-gpt/cloud-final-review-a36.md`). |
| 251 | "Measured after the report to the MPC and not submitted" | right | `main:assistant/report/mpc-added/README.md:3` |
