# STATUS, survey worker M

Updated 19:02 UTC, 24 December 2026. No field is running and none will be started. SURVEY-M.md is pushed

## The main points (18:43 UTC); details below, each with its doubts
- **Pair A = A24 (N5 of session P): confirmed from the ground** (18:15 UTC). Three TESS sectors, then 14 DECam images on 11 nights, July 2014 to July 2023, by the rule pushed at 17:15 UTC before any pixel; every night after the first was predicted first. A Centaur orbit: a 22.210, e 0.331, i 30.13, q 14.86 au (from the Sun, August 2018); r 22.3 to 23.0. My own fit with other code gives the same orbit. No match in the lists searched on 24 December 2026; that does not show that nobody has it. Doubts: four more images hold a source at the place but fail the rule; no other session has reviewed it. A blind second measurement by another helper with other code passed: true path picked out of 16, places the same within 0.06 arcsec. `results/followup/m_pairA.md`, `m_pairA_blind/`.
- **Pair E = A18: now in four TESS sectors** (18:43 UTC). S106 1-2 slow (693.0, 760.7) z 14.9, 4.16 px/day, V 22.05: 1 px from the place pushed at 17:47 UTC (694, 760; 4.2 px/day; V 22.0 to 22.1). The only forward slow peak above 7.5 there, none reversed. One orbit through four: probability 0.03 with and 0.07 without the bound limit (rule: 0.001), 24.2 au, perihelion 22.85 au, near-parabolic. JPL lists nothing there. **Not seen from the ground:** DECam counts strongly against a star-like object (4 June 2017, 19 November 2021; chance to miss it in both 2 to 3% with the four-sector orbit); a spread-out source of 10 arcsec is not excluded. `results/followup/m_pairE.md`, `results/part-b/four_E_orbit.json`, `free4_E_orbit.json`.
- **S1 1-2 (90, 635) = A20:** linked candidate, not confirmed from the ground. A faint core with light spread to one side moves along the orbit on ten DECam images of seven nights in autumn 2017, but the rules that it passed were written after it was seen, and every rule written before failed or could not be tested: `results/followup/m_s1bright.md`. **A blind second measurement passed** (18:12 UTC): a second helper picked the true set out of 25 (statistic 16.7, best decoy 3.9, limit 5.6; `results/followup/m_s1bright_blind/`). So the moving source in the images is real. Its link with the TESS peaks rests on the orbit.
- **Pair G, new at 19:02 UTC, no A number yet: linked candidate in two sectors** (S95 1-2 fast (145, 1177) z 11.9, S106 1-2 fast (906, 146) z 8.7), in a box pushed before. 7.8 au, a 10.7, e 0.28, i 27.5. Crossing asteroids do not explain it. No known object found; no ground image. **Pair H** (S95 (1518, 1557) with S106 (1963, 364)) met the same rule but is a weak link: asteroids may give 1.3 of its 7.4. **For whoever runs fields after today: S107 1-4, x 1269 (1267 to 1272), y 493 (493 to 494), 12.2 px/day decides H.** For session K: please check both. `results/followup/m_pairGH.md`.
- **A16:** my S36 1-2 peak is one of its three sectors (session P).
- TNO-4, TNO-9, TNO-11 and probably Candidate-1 of Han et al. 2026 were seen again. They are theirs.
- All 14 ordinary fields and five second-epoch fields (S68 1-2, S69 1-4, S95 1-2, S96 1-1, S106 1-2) are done. No field is running and none will be started. `SURVEY-M.md` is the report.
- **Blocked host:** `astroarchive.noirlab.edu` (connection reset at 17 UTC). The full list of DECam exposures was not seen; images come from the Legacy Surveys (DR10) only.

- Pipeline commit: `0af6b87` in its own worktree, nothing in `search/` changed. Fields: part B, from the middle of the free ones outwards (`tools/m/order.json`, written before any field was loaded). Free fields that the linking desk names go first, also when they are in part C.
- **Known-object check on Sector 19 camera 1 CCD 2 passed (12:55 UTC).** All counts, depths and all 113 passing peaks of z 6.5 and up are the same as in the lead's `results/part-gates/s0019_1_2.json` and `_slow.json`, to the last digit. Bienor z 47.4, 2006 UX184 z 9.9, the unexplained peak at (848, 803) z 9.1, no reversed peak at 7.5.
- Peaks are only listed here. Known-object checks: session K. Follow-up: F, G and the lead.

**For sessions P, F, G and the lead, 14:37 UTC: S36 1-2 fast (886.7, 734.9), z 9.5, lies in the box that session P wrote at 13:02 for the S9 1-3 fast peak (1667, 1818) z 8.4.** I started the field at 14:20. RA 174.0494 Dec -25.6925 at BTJD 2293.457; -204.6 arcsec/day in RA cos Dec, +43.1 in Dec; 9.9 px/day; 14.9 au in the single-sector fit; V about 22.6. Point-like (0.90), odd and even bins alike, growing steadily from BTJD 2284 to the end. It is the only fast peak above 7.5 in the field; the highest reversed peak is below 7.25. No match in the pipeline's list, no comet within 1.2 deg, no body beyond 3.5 au within 12 arcmin, no one-opposition object within 10 arcmin of its path after a move along the orbit. Crossing asteroids give about 0.6 of z. **Joint orbit, 14:39 UTC, with session P's own `tools/p/pair.py` (commit de9f7a2, unchanged): chi2 0.36, prob 0.95; r 15.82 +- 0.04 au, a 20.6, e 0.35, i 45.9; the brightness in the two sectors differs by 0.06 mag.** Distance on the orbit 14.9 and 14.0 au, fitted inside the sectors 15.0 and 14.9. It was the only link among 86 pairs of the two lists. The chance rate, the final verdict and any third sector are session P's; ground images are for F or G. Whether it counts as a linked candidate under version 3 of `PROTOCOL-P.md` is for P to say; it is not a discovery.
**Where the joint orbit puts it in other sectors** (`tools/p/third.py`, written 14:44 UTC, no data of these sectors looked at; ranges of 400 orbits from the joint fit):

| Field | Share on the CCD | x | y | px/day |
|---|---|---|---|---|
| S64 2-4 | 100% | 1794 (1755 to 1829) | 827 (806 to 850) | 10.7 |
| S100 3-4 | 100% | 990 (969 to 1009) | 1531 (1341 to 1692) | 10.9 |
| S102 2-4 | 100% | 1918 (1814 to 2007) | 1169 (1009 to 1354) | 10.1 |
| S99 4-1 | 96% | 1113 (1044 to 1191) | 1907 (1771 to 2067) | 12.8 |

State and 100 sample orbits: `results/part-b/pair_s0009_1_3_s0036_1_2_orbit.json` (node 339.37 +- 0.01, i 45.91 +- 0.01 deg). In the MPC orbit file of 23 December no orbit with a above 6 au has its pole within 3.5 deg of this one (14:48 UTC).

A match in S64 2-4 needs z of 6.5 or more, the box widened by 15 px, and the speed within 0.5 px/day (P's rule). The round of 14:37 UTC on `linker` was made before this field was pushed. I take S64 2-4 only if `NEXT-FIELDS.md` names it and nobody has it.

**Boxes for my open peaks, written 15:30 UTC, no data of these sectors looked at** (`tools/p/ahead.py` of session P, unchanged: 500 bound orbits that fit the single-sector line; shares of 30% and up):

| Peak | Field | Share on the CCD | x | y | px/day |
|---|---|---|---|---|---|
| S1 1-1 fast (1338, 471) z 9.0 | **S28 1-1** (part B, I run it next) | 81% | 663 to 2047 | 893 to 1095 | about 7.9 |
| **S1 1-2 slow (81, 1340) z 16.0** (box added 15:45 UTC, while S28 1-1 was still loading) | **S28 1-1** | 90% | 1192 to 2047 | 1268 to 1313 | about 3.6 |
| **S1 1-2 slow and fast (682, 604) z 10.1** (box written 15:53 UTC, field not loaded) | **S28 1-2** | 91% | 0 to 982 | 1642 to 1775 | about 6.3 |
| S1 1-2 slow (1612, 1786) z 7.8 (box written 15:53 UTC, field not loaded) | **S28 1-2** | 91% | 393 to 2047 | 1468 to 1565 | about 5.8 |
| S1 1-2 fast (848, 1539) z 7.6 (box written 15:53 UTC, field not loaded) | **S28 1-2** | 81% | 57 to 2047 | 189 to 751 | about 10.7 |
| S13 1-2 slow (73, 1988) z 11.7 | **S67 1-4** | 90% | 92 to 2047 | 1447 to 1633 | about 4.1 |
| | S94 1-4 | 66% | 0 to 1962 | 1186 to 1484 | about 3.6 |
| | S27 1-1 | 36% | 0 to 233 | 2009 to 2047 | about 4.6 |
| S18 1-2 fast (170, 2029) z 9.6 | **S58 1-4** | 61% | 245 to 2047 | 1378 to 1616 | about 7.1 |
| | S86 1-3 | 44% | 0 to 2047 | 652 to 1524 | about 7.5 |

## S106 1-2: result against the three boxes (written 18:43 UTC)
- **A18: pass.** Slow (693.0, 760.7), z 14.9, 4.16 px/day, V 22.05, point-like (0.94), odd 9.6, even 9.3, seven of eight parts positive (one part near BTJD 4250 gives nothing; many bins are empty there). Box: x 694, y 760, 4.2 px/day, V 22.0 to 22.1. Expected z was 7 to 11, so the peak is stronger than I had worked out, at the brightness expected. RA 349.5899 Dec -34.4979 at BTJD 4247.654. JPL's service lists nothing within 0.2 deg (a control with 0.45 deg returned four asteroids).
- Chance: 9 forward slow peaks of z 6.5 or more on the CCD, one of them above 7.5. About 0.001 expected in the widened box with the right speed.
- The four-sector fit is looser than the three-sector one: chi-square 21.7 for 11 with the bound limit, 17.1 for 10 without. Leaving out any one sector gives 7.5 (without S106) to 15.8. The assumed error of 5 arcsec for the sky map may be too small on one of the CCDs. Not studied.
- S95 1-2 fast (145, 1177) with S106 (906, 146) z 8.7 = **pair G**, and S95 1-2 fast (1518, 1557) with S106 (1963, 364) z 7.4 = **pair H**: both meet the rule. I wrote "weak" here at 18:43 UTC and withdrew it at 19:01 UTC for G after looking at the pictures, the chance rate (0.002) and crossing asteroids (they add nothing). H stays weak: asteroids may give 1.3 of its 7.4. See `results/followup/m_pairGH.md`.

## Boxes in S106 1-2 for the two fast peaks of S95 1-2 (written 18:04 UTC, field still loading)
P's `ahead.py`, 500 bound orbits each. Usual rule (z 6.5 or more, 15 px, 0.5 px/day, one orbit).
- S95 1-2 fast (145, 1177) z 11.9: 54% of the orbits, x -68 to 1092, y -77 to 1107, about 12.8 px/day.
- S95 1-2 fast (1518, 1557) z 9.9: 61%, x 1116 to 2138, y 159 to 1151, about 9.6 px/day. (S107 1-4 would hold 90%.)
These boxes are large. A match in one of them alone is weak evidence; the orbit fit has to decide. JPL's service lists nothing slow at the S95 places of either peak (box +-0.12 deg).

## S95 1-2: TNO-4 in a fourth sector, no match for the S68 peak (written 18:03 UTC)
- **TNO-4 (Han et al. 2026) as a test of the whole chain.** Box pushed at 16:47 UTC: x 1759 (1705 to 1823), y 1372 (1364 to 1380), 3.3 px/day. Found: slow (1748.5, 1373.7) z 13.4, 3.54 px/day. One orbit fits S1, S28, S68 and S95 (2018 to 2025): chi-square 3.9 for 11, a 41.71 +- 0.31 au, e 0.014 +- 0.005, i 22.693, node 62.46 (from the Sun, August 2018). The paper has a 41.47, e 0.018, i 22.71. **So links made this way give the right orbit for an object that others measured.** One object, not a rate.
- **S68 1-2 slow (1076, 1387) z 9.9:** 97% of its orbits lie on this CCD (x 1359 to 2041, y 1314 to 1389, 3.0 px/day). The only peak of z 6.5 or more there is TNO-4. It moves 0.54 px/day faster than the box says and belongs to the TNO-4 orbit. So the S68 peak has no partner in S28 1-2 or S95 1-2, where about z 9 was expected. It is probably not a steady distant object.
- New unmatched fast peaks: (145.2, 1176.6) z 11.9, 15.0 px/day, about 7 au; it leaves the CCD at x = 0. (1518.5, 1556.9) z 9.9, 11.9 px/day, about 8.5 au. Both point-like and steady. One sector each.

## **FINDINGS**: lines of `FINDINGS.md` on `main` that my results change (17:41 UTC)
Numbers of the lead's list (`results/OBJECTS.md`): pair A = **A24**, pair E = **A18**, the bright S1 peak = **A20**, the S9/S36/S64 object = A16.
1. **A24 line.** Right text: "**A24** (18.4 au in 2018; a Centaur orbit of 22.2 au from the Sun, closest 14.9 au): in three TESS sectors, the third inside a box written before, and **confirmed from the ground**: 14 Dark Energy Camera images on 11 nights from July 2014 to July 2023 pass the rule written before any of them was opened. Four more images hold a source at the place but fail the rule. A second helper of the same session with other code found it blind and got the same places within 0.06 arcsec; no other session has reviewed it. No match in the lists searched on 24 December 2026 (`results/followup/m_pairA.md`, branch `survey-m`)."
2. **A18 line.** Right text: "**A18** (24.2 au in 2020, moving outward, perihelion 22.85 au; near-parabolic, size of the orbit not measured) is in **four** TESS sectors. The last two, S96 1-1 (z 11.1) and S106 1-2 (z 14.9), were found in boxes pushed before; in S106 within 1 px of the place and at the predicted brightness (V 22.05). One orbit fits all four (probability 0.03 to 0.07). **It is not seen from the ground:** DECam images of 4 June 2017 and 19 November 2021 count strongly against a star-like object as bright as in TESS; a spread-out source of 10 arcsec, such as the coma of a comet, is not excluded and not shown. No match in the lists searched on 24 December 2026. Linked candidate. (`survey-m`: `SURVEY-M.md`, `results/followup/m_pairE.md`)"
3. **A20 line.** Right text: "DECam images of 2017 show no point source as bright as in TESS. A faint core (r 22.7 to 23.0) with light spread to one side moves along the orbit on ten images of seven nights, 8 September to 17 October 2017. The rule that it passed was written after it had been seen; the rules written before were not passed. A second helper with other code picked the true path blind out of 25, so the moving source is real. Its link with the TESS peaks rests on the orbit (chi-square 51 for about 47, with a free shift for the Sector 29 track at the chip edge). Linked candidate. It may be a comet or an active Centaur."

## Pair E passed its test in a third sector (written 17:35 UTC)
**S96 1-1 slow (651.1, 732.9) z 11.1, 4.90 px/day, V about 21.9, no known object.** Box pushed at 16:47 UTC, before the field was loaded at 17:07 UTC: x 654 (640 to 667), y 733 (732 to 734), widened by 15 px; speed 4.6, corrected to 5.0 px/day at 17:15 UTC, before the search (the peak passes with either). It is the only slow peak of z 7.5 or more on that CCD. Point-like, present in odd and even bins and in both orbits; a dark patch beside it is what star subtraction leaves.
- **One orbit through S28 1-1 (526, 1089) z 18.1, S68 1-2 (630, 923) z 20.2 and S96 1-1 (651, 733) z 11.1:** chi-square 7.5 for 7 degrees of freedom, probability 0.38. Heliocentric elements at JD 2459074.5 (August 2020): r 24.167 +- 0.030 au, perihelion 22.82 +- 0.03 au, i 27.050, node 76.253. **The size is not measured:** e 0.992 +- 0.007 sits at the bound limit of the code, so a is anything above about 700 au by the formal errors, and unbound orbits were not tried. Formal errors only (`results/part-b/three_E_orbit.json`). Each sector left out in turn gives an orbit that fits the other two.
- **Fit without the bound limit** (17:42 UTC, `tools/m/free.py`, `results/part-b/free_E_orbit.json`): chi-square 4.65 for 6. Measured from the center of mass of the solar system at August 2020: 1/a = 0.00057 +- 0.00034 per au, so a is about 800 au or more (95%), and 5% of the draws are unbound; e 0.987 +- 0.008, q 22.83 +- 0.04 au, i 27.07, node 76.30, moving outward at 2.01 +- 0.01 km/s; perihelion about 2014. Measured from the Sun: 1/a = 0.00015 +- 0.00034, q 22.84. Errors are formal. Shared errors of the TESS sky map are not in them, and they could move 1/a by more than its error. Control: for pair A the same fit gives a 22.27 au, as the limited one does.
- **Chance:** 3 forward slow peaks of z 6.5 or more on the CCD, widened box 57 x 32 px, 0.04% of it: 0.001 expected in the box at any speed.
- **Known objects:** nothing in the MPC file, 3,117 reported orbits, JPL comets, Han et al. 2026. JPL's service was asked near the S28 place only. Session K has not checked the joint orbit.
- JPL's identification service (17:41 UTC; box of +-0.1 deg, asteroids to V 23.5 and comets) lists nothing at the S68 place and nothing at the S96 place. Control: the known 2014 MJ70 in S69 1-4 is returned 7.6 arcsec from its TESS place.
- **Status: linked candidate in three sectors (2020, 2023, 2025). Not confirmed from the ground.** The first DECam image looked at (rules in `results/followup/m_pairE_rules.txt`) gave no pass, with 72 to 76% of planted stars found. The new orbit makes the regions small; that test goes on.
- Next place: S106 1-2 x 694 (693 to 695), y 760 (759 to 761), 4.2 px/day.
- **Rule for S106 1-2, written 17:47 UTC, field not loaded:** forward slow peak of z 6.5 or more in that box widened by 15 px, speed within 0.5 px/day of 4.2, and one orbit through all four sectors (probability above 0.001). Expected brightness: about 0.15 mag fainter than in S96, V 22.0 to 22.1, so z of 7 to 11. A miss with a 50% limit of V 22.3 or fainter counts against the object; with a brighter limit it says little.

## Speeds of my boxes corrected (17:15 UTC, while S96 1-1 was still loading)
Session P found at 17:12 UTC that its tool gave the speed of the middle day, not the mean over the sector that the search measures. My boxes came from that tool. Places do not change. New speeds with P's corrected code: **pair E: S96 1-1 5.0 px/day (was 4.6), S106 1-2 4.2 (was 3.9)**; pair A: S69 1-4 8.5 (was 8.3; the peak has 8.38), S96 1-3 9.1 (was 8.4), S92 4-3 7.1. The rule for S96 1-1 is unchanged otherwise: forward peak of z 6.5 or more in x 654 (640 to 667), y 733 (732 to 734), widened by 15 px, speed within 0.5 px/day of 5.0, and one orbit fits all three sectors (probability above 0.001). If only the old speed fits, I will say so.

## Pair A passed its test in a third sector (written 17:08 UTC)
**S69 1-4 fast (1066.2, 1675.2) z 8.8, 8.38 px/day, V about 22.5, no known object.** The box was pushed at 16:23 UTC (commit be82210), before the field was loaded at 16:43 UTC: x 1024 (935 to 1104), y 1661 (1612 to 1702), 8.3 px/day; rule: forward peak of z 6.5 or more, box widened by 15 px, speed within 0.5 px/day. It is the strongest fast peak of that CCD without a known object, point-like, in odd and even bins and both orbits.
- **One orbit through S1 1-1 (1338, 471) z 9.0, S28 1-2 (127, 1046) z 8.1 and S69 1-4 (1066, 1675) z 8.8:** chi-square 4.3 for 7 degrees of freedom, probability 0.74. r 18.43 +- 0.03 au in August 2018, a 22.27 +- 0.17, e 0.332 +- 0.003, i 30.129, node 7.91, perihelion 14.9 au: a Centaur orbit. Errors are formal ones and may be too small (`results/part-b/three_A_orbit.json`). Each sector left out in turn gives an orbit that fits the other two.
- **Chance:** 26 forward peaks of z 6.5 and more, box 0.57% of the CCD, 2.5% of all fast peaks of the survey have such a speed: 0.004 chance peaks expected in the box, 0.0001 at z 8. The first two sectors alone were weak evidence.
- **Known objects:** nothing in the MPC file, JPL comets, session K's lists. NSC0300 of Giorgi (Zenodo 25157200) has a like plane (i 29.89, node 7.72), but its positions of 2018 are 60 degrees and more away: another object. Session K checked the three single peaks (none); not yet the joint orbit.
- JPL's identification service (17:41 UTC, same box and control) lists one asteroid near the S69 place, a fast one, and no slow object.
- **Status in TESS: linked candidate in three sectors.** Session P reached the same grade on its own (its N5, `STATUS-P.md` on `linker`). Ground images: `results/followup/m_pairA*`.
- Next places: S96 1-3 x 322 (319 to 325), y 679 (678 to 680), 8.4 px/day; S92 4-3 x 97 (95 to 98), y 1079 (1075 to 1082), 7.5 px/day.

**Claim, 17:08 UTC: worker M takes the ground follow-up of pair A** (files `results/followup/m_pairA*`).

## S1 1-2 fast (90, 635) z 33.1 links with S29 1-1 fast (875, -1) z 30.2 (worker B found the link at 16:00 UTC; I saw it at 16:57 UTC)
My own fit with session P's code agrees: chi-square 0.43, probability 0.94, r 12.20 +- 0.02 au in July 2018, a 25.0 +- 0.3, e 0.52, i 27.82, node 77.5, perihelion 12.0 au. Order of events: at 15:44 UTC my table for the S1 peak gave S29 1-1 with 11% of the orbits (x 210 to 2052, y -98 to 194, 10.1 px/day), which holds B's peak, but I did not push that table, so it does not count as a prediction. Worker B's own box in S1 was missed (see B's file). **So the link was found after a look and needs a test fixed beforehand.** Worker B runs that test in S97 1-2: `results/followup/s0029_1_1_875_edge.md` on `survey-b`. No catalogued object fits. Not confirmed from the ground. My helper only looks for ground exposures that B's list (Legacy Surveys DR10) does not hold.

## Pair E: S28 1-1 slow z 18.1 and S68 1-2 slow z 20.2, unmatched (written 16:47 UTC, S96 not looked at)
S28 1-1 slow (526.5, 1089.4), V about 21.5, and S68 1-2 slow (629.8, 922.7), V about 21.6, 4.97 px/day. Both are clean point sources, seen in both orbits and in all parts of their sector where the images are usable. S68 1-2 was loaded to test TNO-4, not this peak.

- **One orbit fits both, at the edge of being bound:** chi-square 5.3, probability 0.15, r 24.16 +- 0.06 au in August 2020 and 25.65 au in August 2023, moving outward, e 0.985 +- 0.015, i 27.05, node 76.25, perihelion about 22.8 au. The size of the orbit is not measured (a at least some hundred au). The distances fitted inside the sectors are 26.7 and 25.5 au from TESS; the orbit gives 23.2 and 24.7.
- **It explains two blanks.** On ordinary bound orbits, 99% from the S28 peak alone fall on S1 1-1, and 94% from the S68 peak alone fall on S28 1-1 or 1-2. Nothing else there fits either peak. On the joint orbit the object was at RA 309.59, Dec -40.20 in Sector 1, west of the edge of camera 1 CCD 1.
- **Doubts.** The fit sits at the limit that the method allows, so two different objects, or an error in one track, are possible. An outward path with a perihelion near 23 au and e near 1 is unusual, which asks for more proof, not less. No ghost test and no ground image yet.
- **Known objects:** none in the MPC file of 23 December near either place; none of the 3,117 reported orbits in session D's list has this plane, except three Kuiper belt objects 0.7 to 1.6 deg away in plane with other distances; no comet of the JPL list within 7 deg of the S68 place at a like speed; JPL's own search finds nothing within 0.12 deg of the S28 place. Han et al. 2026 list no such object. Session K has not checked the pair.

**Claim, 16:48 UTC: worker M also takes the ground follow-up of S1 1-2 fast (90, 635) z 33** (files `results/followup/m_s1bright*`).

**Claim, 16:47 UTC: worker M takes the ground follow-up of pair E** (files `results/followup/m_pairE*`). Sessions F, G and the lead: please leave it, or say so here if you already have it.

**Deciding test, rule as before (forward slow peak of z 6.5 or more, box widened by 15 px, speed within 0.5 px/day).** An object of this brightness should reach z of about 15 or more.

| Sector | Orbits on the CCD | x (95%) | y (95%) | px/day |
|---|---|---|---|---|
| **S96 1-1** (I run it after S69 1-4) | 100% | 654 (640 to 667) | 733 (732 to 734) | 4.6 |
| S106 1-2 | 100% | 696 (683 to 711) | 756 (736 to 775) | 3.9 |

S95: the object falls between the CCDs or off them. **S68 1-2 slow (1075.8, 1386.7) z 9.9**, also unmatched (3.17 px/day, V about 22.5): all of its bound orbits fall on S28 1-2 (x 324 to 1375, y 1079 to 1184, 3.3 px/day), where nothing of z 6.5 fits; z of 7 to 9 was expected, so this counts against it. Next place: S95 1-2, 97%, x 1359 to 2041, y 1314 to 1389, 3.0 px/day.

**TNO-4 was found again in S68 1-2:** (664.8, 1479.4) z 14.9, 3.39 px/day; written before: x 669 (647 to 694), y 1479 (1476 to 1481), 3.4 px/day. This is the CCD that Han et al. list.

## Correction, 16:33 UTC: two of my four new pairs are published objects of Han et al. 2026
Session K's table led to this. The comparison uses the elements and CCDs of Han et al. 2026 (arXiv 2611.18452) as session K typed them (`tools/k/han2026.csv`, `han_elements.csv` on `known-desk`) and the SkyDex list.

| My pair | My orbit | Reported | CCDs in the paper | CCDs that my orbit predicts |
|---|---|---|---|---|
| S1 1-2 slow (81, 1340) z 16.0 + S28 1-1 slow (1947, 1299) z 12.4 | a 42.0 +- 1.6, e 0.05 +- 0.09, i 22.69, node 62.4, r 42.4 | **TESS TNO-4**: a 41.47, e 0.018, i 22.71, r 42.2. GCT0112 of SkyDex has a similar orbit, but a review noted on the lead's list puts it over 116 deg away on that orbit; I had written "probably the same" | S1 1-2, S28 1-1, S68 1-2, S95 1-2 | S68 1-2, S95 1-2 (100% each) |
| C: S1 1-2 slow (1612, 1786) z 7.8 + S28 1-2 slow (2039, 1543) z 7.5 | a 41 +- 2, e 0.41 +- 0.04, i 21.67, node 86.95, r 24.8 | **TESS TNO-11**: a 39.01, e 0.364, i 21.64, r 24.9 to 25.1. Same elements as GCT0331 of SkyDex (node 86.86) | S69 1-1, S96 1-2, S107 1-3 | S69 1-1, S96 1-2, S107 1-3 (100% each) |

**These are recoveries. The credit belongs to Han et al. and to the makers of the SkyDex list.** The paper prints no positions, so the match rests on elements, distance and CCDs; all of them agree. The boxes below were written without knowing this. Pairs A and B, S9 with S36, the S1 1-2 fast peak z 33 and the S28 1-1 slow peak z 18 match no entry of that paper by tilt, distance and CCD.

## Three more pairs of S1 and S28 (written 16:23 UTC, no third sector looked at)
S28 1-2 was searched from 16:00 to 16:17 UTC. Boxes for it were pushed before that: mine at 15:53 UTC, session P's for pair A at 16:11 UTC. Each box holds one unmatched peak that fits one orbit with the S1 peak. **Pair C is TESS TNO-11, see the correction above.** **These are peaks that fit, not linked candidates: session P has not judged them, and session K has not checked them.** The fast lists hold about 70 peaks of z 6.5 and more per field, so a chance fit is possible there.

(Pair A has since passed in S69 1-4, see above.)

| Pair | S1 peak | S28 1-2 peak | Fit | Doubts |
|---|---|---|---|---|
| A | 1-1 fast (1338, 471) z 9.0 | fast (127, 1046) z 8.1, 7.6 px/day, V 22.8 | chi-square 0.5, probability 0.93, r 18.46 +- 0.06 au, a 22.7 +- 0.7, e 0.36, i 30.1, node 7.9 | only 14% of the orbits fall on this CCD; odd bins give 8.2, even bins 4.0 |
| B | 1-2 slow (682, 604) z 10.1 | slow (756, 1702) z 7.2, 5.7 px/day | chi-square 1.6, probability 0.66, r 24.8 au, **a not measured (612 +- 3600), e near 1**, i 56 | the S28 peak is below 7.5 and has no picture; the orbit is at the edge of being bound; the box speed was 6.3, more than 0.5 away |
| C | 1-2 slow (1612, 1786) z 7.8 | slow (2039, 1543) z 7.5, 5.5 px/day | chi-square 3.7, probability 0.30, r 24.8 au, a 41 +- 2, e 0.41, i 21.7, node 87 | both at the threshold; in S28 it is on the CCD for the second half only |

No MPC orbit over 6 au fits the plane, size and distance of A, B or C (nearest planes 1.3, more than 1.5 and 0.4 deg; the last is 2013 HY156, which was at 38 au, not 25).
Where a third sector should show them (same rule: z 6.5 or more, box widened by 15 px, speed within 0.5 px/day):

| Pair | Sector | Orbits on the CCD | x (95%) | y (95%) | px/day |
|---|---|---|---|---|---|
| A | **S69 1-4** | 100% | 1024 (935 to 1104) | 1661 (1612 to 1702) | 8.3 |
| A | S96 1-3 | 96% | 229 (0 to 452) | 634 (506 to 743) | 8.5 |
| A | S92 4-3 | 100% | 138 (37 to 252) | 1002 (791 to 1187) | 7.8 |
| B | S92 4-2 | 100% | 1240 (1157 to 1313) | 490 (437 to 551) | 2.0 |
| C | **S69 1-1** | 100% | 1863 (1797 to 1931) | 1686 (1679 to 1694) | 5.0 |
| C | S96 1-2 | 100% | 1552 (1398 to 1719) | 1527 (1504 to 1548) | 5.0 |

I am running S68 1-2 now and mean to take S69 1-4 after it. Whoever has a free machine may take S69 1-1.

## The S1 and S28 pair (written 16:12 UTC, before any third sector was loaded)
S1 1-2 slow (80.8, 1340.2) z 16.0 and S28 1-1 slow (1947.2, 1298.5) z 12.4. The box for S28 1-1 (x 1192 to 2047, y 1268 to 1313, about 3.6 px/day) was pushed at 15:45 UTC (commit e02a70e), while that field was still loading. The search ended at 15:59 UTC. The peak lies in the box, at 3.36 px/day. Both are point-like, seen in both orbits, about V 22.1 and 22.3. One orbit fits both (code of session P): chi-square 1.14, probability 0.77, distance 42.4 +- 0.2 au, a 42.0 +- 1.6, e 0.05 +- 0.09, i 22.69 +- 0.02, node 62.4 +- 0.2 (`results/part-b/pair_s0001_1_2_s0028_1_1_orbit.json`).
(Written before the correction above.) No match so far: in the MPC file of 23 December nothing near either place. The MPC orbit nearest in plane is 2002 VD95 (0.19 deg), but it would be about V 24.3, two magnitudes too faint. Session K's lists have not been asked yet. **Two sectors and one orbit: session P decides if it is a "linked candidate". Not confirmed from the ground.**
Test in a third sector. Rule: a forward slow peak of z 6.5 or more in this box widened by 15 px, speed within 0.5 px/day.

| Sector | Orbits on the CCD | x (95%) | y (95%) | px/day |
|---|---|---|---|---|
| **S68 1-2** (I run it next) | 100% | 669 (647 to 694) | 1479 (1476 to 1481) | 3.4 |
| S95 1-2 | 100% | 1759 (1705 to 1823) | 1372 (1364 to 1380) | 3.3 |

## Peaks worth a look
| Field | x, y | z | What |
|---|---|---|---|
| **S28 1-2 fast** | 126.7, 1046.1 | 8.1 | Point-like (0.77) but odd bins 8.2 and even bins 4.0. In the box of session P for S1 1-1 fast (1338, 471); one orbit fits both: pair A above. No known object so far |
| S28 1-2 slow | 2038.9, 1543.1 | 7.5 | On the CCD only in the second half of the sector. In my box for S1 1-2 slow (1612, 1786): pair C above. **TESS TNO-11 (Han et al. 2026)** |
| S28 1-2 slow | 756, 1702 | 7.2 | Below 7.5, no picture. In my box for S1 1-2 slow (682, 604), speed a little lower than written: pair B above. Weak |
| **S28 1-1 slow** | 1947.2, 1298.5 | 12.4 | Point-like, both orbits. **In the box written before the search for S1 1-2 slow (81, 1340)**, one orbit fits both. **TESS TNO-4 (Han et al. 2026)** |
| **S28 1-1 slow** | 526.5, 1089.4 | 18.1 | **Unmatched, but it should have been in S1 1-1 and is not** (16:34 UTC): 99% of its bound orbits fall on that CCD (x 113 to 1787, y 1392 to 1489, 5.7 px/day), where an object of this brightness should reach z of about 15; nothing of z 6.3 or more is there, cut peaks included. **Changed 16:47 UTC: with the S68 peak the orbit misses that CCD, see pair E.** Clean point source in both orbits. 5.3 px/day, 27 au in the single-sector fit, V about 21.5. RA 321.1048 Dec -40.0961 at BTJD 2074.500, -108.2 and -41.0 arcsec/day. No partner in S1 1-1 slow or fast (z 6.5 or more). One sector: a peak |
| S28 1-1 slow | 47.2, 122.0 | 7.5 | Straylight around it, weak. One sector: a peak at the threshold |
| S28 1-1 fast | 1127.5, 1789.4 | 8.2 | Asteroid streaks in two parts, 15.7 px/day, most signal after BTJD 2083: drop |
| S28 1-1 fast | 691.5, 1151.1 | 7.8 | Bright blobs in two parts, no steady source: drop |
| S28 1-1 fast | 922.1, 20.9 | 7.8 | An asteroid trail gives about 1.2 of the z, 17 px/day: weak, below the wording limit of 8.5 |
| **S1 1-2 fast** | 89.7, 635.1 | 33.1 | **Unmatched so far, very bright (V about 20.1), so be careful.** 9.7 px/day, 11.7 au in the single-sector fit. S/N 31 to 36 in each of the first six segments, then it leaves the CCD at x 0. The image is stretched along one diagonal, with dark lobes from the star subtraction on both sides, as bright moving objects show. RA 329.4108 Dec -40.7912 at BTJD 1339.251, -192.5 and -118.3 arcsec/day. In the MPC file of 23 December and the JPL comets nothing beyond 5.5 au and brighter than V 22 within 4 deg. An object this bright should be known to others: session K's lists and JPL's own search are still to be asked. One sector: a peak |
| **S1 1-2 slow** | 80.8, 1340.2 | 16.0 | **TESS TNO-4 (Han et al. 2026), found out at 16:33 UTC.** Clean: point-like (0.88), both orbits, all segments positive. 3.35 px/day, 38 au, V about 22.1. RA 327.3794 Dec -37.0561 at BTJD 1339.254, -70.8 and -32.2 arcsec/day. Box for S28 1-1 above. One sector: a peak |
| **S1 1-2 slow and fast** | 682.3, 604.2 | 10.1, 9.7 | **Unmatched so far, with a faint one-sided streak** toward lower x and lower y, about 10 px long, that moves with the source in every part of the sector. A comet's tail would look like this; so would an instrument streak like the one at S27 1-4 (80, 1174). Not decided. 6.0 px/day, 23 au, V about 22.2 to 22.6. RA 333.5686 Dec -39.5287 at BTJD 1339.254, -129.4 and -32.4 arcsec/day. No JPL comet within 2 deg. Where it should be two years later: S28 1-2, 91% of the orbits, x 0 to 982, y 1642 to 1775, about 6.3 px/day (written 15:45 UTC, field not loaded by me). One sector: a peak |
| S1 1-2 slow | 1611.5, 1785.8 | 7.8 | **TESS TNO-11 (Han et al. 2026), found out at 16:33 UTC.** Point-like (0.85), all segments positive, 5.4 px/day, 24 au, V about 22.6. RA 335.8507 Dec -31.0626 at BTJD 1339.254. One sector: a peak near the threshold |
| S1 1-2 fast | 847.9, 1539.2 | 7.6 | **Box test failed:** 81% of its orbits fall on S28 1-2; none of the 72 fast peaks there fits. Point-like (0.95), but most of the signal comes after BTJD 1345: weak. One sector: a peak near the threshold |
| S1 1-2 slow | 1690.6, 639.4 | 7.9 | Straylight edge, signal from two parts only: drop |
| **S13 1-2 slow** | 73.4, 1988.4 | 11.7 | **Unmatched, clean**: point-like (0.84), odd and even bins 9.1 and 7.7, growing in both orbits, all eight segments positive. 3.85 px/day, 32.1 au in the single-sector fit, V about 22.0. RA 285.1015 Dec -41.4578 at BTJD 1668.179, -90.7 and -6.0 arcsec/day. No comet within 2 deg, no body beyond 3.5 au within 11 arcmin, no one-opposition object within 10 arcmin of its path. No partner in the slow lists of S27 1-3 and S27 1-4. The published lists of others (Han et al. 2026, SkyDex and more) are session K's check and not done yet. One sector: a peak, for K, P and G |
| S13 1-2 fast | 978.1, 1541.5 | 7.6 | **Is 2025 NJ560, a known object** (arc 36 days), 0.5 arcmin off its path. One orbit fits its 19 MPC positions (rms 0.10 arcsec, the same without TESS) and the TESS track (worst 12 arcsec); controls fail |
| S13 1-2 slow | 362.8, 2043.3 | 7.8 | At the CCD's edge, smeared background: drop |
| S9 1-2 fast | 544.8, 1746.2 | 7.9 | Unmatched, point-like (0.94), all segments positive, 18.5 px/day, V about 22.8. z below 8.5 at this speed, and (880) Herba (V 17) crosses the path for half a day: weak. RA 168.1690 Dec -16.7418 at BTJD 1556.042, -332.2 and +146.2 arcsec/day. One sector: a peak |
| S9 1-2 fast | 1601.7, 1569.4 | 7.7 | Smeared along the direction of motion, dark on both sides, odd bins 6.6 and even bins 2.8: star residue, drop |
| **S18 1-2 fast** | 170.5, 2029.1 | 9.6 | **Unmatched**, point-like (0.82), seen in both orbits, odd and even bins alike. 7.8 px/day, 17.9 au in the single-sector fit, V about 22.5. RA 42.4587 Dec 35.5897 at BTJD 1802.854, -149.3 and -54.5 arcsec/day. A faint star lies on the path near x 190 and leaves a dark spot in part 2. No comet within 2 deg, no body beyond 3.5 au within 12 arcmin, crossing asteroids 0.1 of z. In reach of ZTF and Pan-STARRS1. One sector: a peak, for P and G |
| S18 1-2 fast | 477.9, 1287.9 | 8.7 | Unmatched, point-like (0.95), 18.5 px/day, V about 22.4. An asteroid trail in part 5 gives about 1 of z; the rest grows steadily. RA 38.4901 Dec 39.0643 at BTJD 1802.854, -376.3 and -52.6 arcsec/day. One sector: a peak, weaker than its z says |
| **S1 1-1 fast** | 1338.5, 470.8 | 9.0 | **Unmatched, clean**: point-like (0.84), steady growth over the whole sector, no catalogued asteroid on the path. 7.3 px/day, 18.7 au in the single-sector fit, V about 22.8. RA 323.2101 Dec -43.5391 at BTJD 1339.250, -159.3 and -43.6 arcsec/day. No known body beyond 3.5 au within 12 arcmin, no comet within 2 deg. One sector: a peak, for P and G |
| **S1 1-1 fast** | 1539.8, 334.6 | 7.9 | **Unmatched, clean**: point-like (0.90), even growth, no catalogued asteroid on the path. 10.5 px/day, 12.2 au, V about 22.8. RA 325.0802 Dec -43.8732 at BTJD 1339.250, -233.6 and -40.6 arcsec/day. No known body near. One sector: a peak |
| S1 1-1 fast | 809.7, 795.5 | 8.2 | A bright asteroid trail crosses in parts 1 and 2 and gives a jump of 2.5 in S/N in one day: drop. The crossing test gave 0.0, because it skips asteroids that the pipeline had masked |
| S1 1-1 fast | 818.1, 1633.8 | 7.5 | Two asteroid trails in parts 2 and 3: drop |
| **S8 1-1 fast** | 1863.2, 1172.3 | 8.1 | **Unmatched, clean picture**: point-like (0.92), all segments positive, steady growth. 15.4 px/day, V about 22.6. RA 139.1531 Dec -8.8099 at BTJD 1529.709, -11.6 and +4.4 arcsec/h. No catalogued asteroid crosses the path (test of `review/reversed`, 3 px). In reach of ZTF. One sector: a peak, for session G |
| **S36 1-2 fast** | 886.7, 734.9 | 9.5 | **Unmatched, clean**, in the box for S9 1-3 fast (1667, 1818): see the note above this table |
| S36 1-2 slow | 274.2, 1801.5 | 9.2 | **Is 2026 GR20, a known object** (arc 10 days). One orbit fits its 30 MPC positions (rms 0.09 arcsec, the same without TESS) and the TESS track (worst 6 arcsec); controls fail |
| **S34 1-3 slow** | 1133.3, 641.7 | 8.5 | **Is 2026 GZ20, a known object** (MPC arc 7 days, April 2026). It lies 0.1 arcmin off that orbit's path, 46 arcmin along it. One orbit fits the 11 MPC positions (rms 0.08 arcsec, 0.07 without TESS) and the TESS track (worst 9 arcsec); three moved controls fail. Session F's `ident.py` and its rule, unchanged; `results/part-b/ident/` |
| S34 1-3 fast and slow | 1343.0, 1127.7 | 8.5, 7.6 | **Is 2026 EH139, a known object** (arc 97 days), 2.2 arcmin from its computed place. Same test: MPC rms 0.115 arcsec (0.113 without TESS), TESS within 10 arcsec, controls fail |
| S34 1-3 fast | 286.4, 1828.9 | 8.1 | Clean point, steady growth, 15.4 px/day, V about 22.6. z below 8.5 at this speed: the asteroid-crossing warning applies (the crossing test gives 0.6 of z). RA 135.6025 Dec 0.0384 at BTJD 2241.414. One sector: a peak |
| S34 1-3 fast | 1074.7, 8.7 | 9.1 | Star residue at the CCD's edge, two parts give all of it: drop |
| S34 1-3 fast | 101.7, 1446.0 | 7.5 | Smeared, residue beside it in part 5: drop |
| S27 1-4 slow | 819.6, 1979.6 | 12.5 | **TNO-9 of Han et al. 2026**, second sector of the S13 1-3 object (995, 1995): a recovery (chi2 4.7 for 3). Point-like, steady growth. Corrected 18:35 UTC: I had it swapped with the next row |
| S27 1-4 slow | 740.1, 1969.5 | 10.6 | **Probably Candidate-1 of Han et al. 2026**, second sector of the S13 1-3 object (869, 1928) (chi2 1.2 for 3): not our find. The other way round the fits fail (chi2 366 and 236) |
| S27 1-4 fast | 80.4, 1173.7 | 13.7 | **Probably a streak along the detector columns, not an object**: `results/part-b/s0027_1_4_x80_y1174.md` |
| S27 1-4 fast | 262.3, 326.7 | 8.3 | Smeared star residue: drop |
| S27 1-4 fast | 386.0, 51.5 | 7.8 | 15.7 px/day, z below 8.5: the asteroid-crossing warning in `ALERT-FABLE.md` applies |
| S27 1-4 fast | 1897.5, 1285.1 | 7.6 | At the threshold, uneven segments: probably chance |
| S17 1-2 fast | 422.8, 1614.7 | 7.6 | An asteroid trail crosses the path in part 5 and gives most of the S/N; crossing test: 2.8 of the 7.6 from three known asteroids. Drop |

- **S28 1-4 against the boxes of the linking desk (z of 6.5 and up).** S1 1-4 slow (308, 1154) z 8.7, all allowed orbits on this CCD: **nothing in the box**, which counts against that peak. S1 1-4 slow (950, 1504) z 8.9: one peak in the box, (950, 1470), z 6.7, 4.42 px/day (0.2 below the box's speeds); the joint orbit decides. S1 1-4 fast (1123, 1221): two peaks of z 6.8 and 7.2 in a large box, as chance gives.
- S28 1-4: the first try stopped on a dropped connection to JPL Horizons; the second resumed from the saved steps.
- **S34 1-3 against three boxes of the linking desk** (S8 1-4 fast (1532, 1060), S7 1-3 fast (377, 1842), S7 1-4 fast (1712, 1679)): no peak of 7.5 in any of them. Peaks of 6.5 to 7.1: 5, 9 and 3, in large boxes, as chance gives.
- `tools/m/shortarc.py` moves one-opposition objects along their own orbits and lists those that pass a peak. On my fields it named the two objects above and nothing for the other unmatched peaks. On session K's table of 13:17 UTC (406 peaks) and worker N's list it gave no match for a peak that K had left without one. Session K's own matcher does the same kind of shift.
- **S9 1-2 against the linking desk's boxes:** the box of S36 1-2 slow (274, 1802), which is 2026 GR20, holds nothing at z 6.5 or more (V 22.3 there, near the 50% limit). The box of S37 1-3 fast (1895, 387) holds nothing either, with only 7% of the orbits on this CCD.
- Two "missed known objects" of the status table have no usable orbit: 2011 GN27 (arc 2 days, S9 1-2) and 2010 LN68 (arc 1 day, S28 1-4). Their places in the TESS images are not known, so they say nothing about the search. `tools/m/arcs.json` lists the arcs.
- Are strong unmatched peaks piled up near x 80? Four of mine are (S1 1-2 twice, S13 1-2, S27 1-4). Over all 147 unmatched forward peaks of z 8 and more from all workers the x places are even (7 of 147 below x 128, 9 expected), and known objects are found at x 73 to 96 as well. So this is no sign of an instrument effect.
- S13 1-2 slow (73, 1988): session K lists one weak entry, 2026 GS28 (U 8, arc 64 days), which would have to be shifted 16.8 deg along its orbit; 67 of 1,145 moved tracks get such an entry by chance. So it stays unexplained.
- S1 1-2 fast (90, 635) z 33: JPL asked at 15:50 UTC. No comet or far asteroid within 1.9 deg at a fitting speed, and nothing with a rate like the track within 0.3 deg. The motion does not copy Mars (25 deg away), Saturn or Neptune: each fits worse than a straight line. So it is not a planet ghost of the simple kind. Session K's lists are still to be asked.
- **Box test for S1 1-1 fast (1338, 471), z 9.0: no match.** 81% of its allowed orbits fall on S28 1-1 (box x 663 to 2047, y 893 to 1095, 7.9 px/day). No fast or slow peak of z 6.5 or more joins it on one orbit (corrected 16:14 UTC: when this line was first pushed at 16:12, the fast list had not been finished; all 67 fast peaks have now been fitted one by one, none with a probability over 0.001; no slow peak passes the link rule of `pair.py`). 19% of the orbits miss the CCD. Later: S28 1-2, which holds 14% of them, has a peak that fits (pair A).
- S28 1-2 fast (752, 357) z 16.3 is listed by the pipeline as comet C/2011 J2 (LINEAR), and (1386, 1590) z 11.5 as (773892) 2022 SJ21.
- **For session K:** please add to `identified.csv`: S1 1-2 slow (81, 1340) and S28 1-1 slow (1947, 1299) = TESS TNO-4; S1 1-2 slow (1612, 1786) and S28 1-2 slow (2039, 1543) = TESS TNO-11 = GCT0331. Reasons are in the correction above.

## Fields
Counts are forward:reversed after cuts at z of at least 6.5, 7, 7.5, 8. "Depth" is the S/N of planted V = 20.5 objects: median at 6 to 10, 10 to 14, 14 to 18 px/day (fast range) or at 1 to 2.7, 2.7 to 4.3, 4.3 to 6 (slow range).

| Field | px/day | 6.5 | 7 | 7.5 | 8 | Depth | Noisy | min |
|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | 6 to 18 | 78:31 | 10:3 | 2:0 | 2:0 | 35 41 46 |  | 11 |
| s0005_1_2 | 1 to 6 | 11:8 | 9:2 | 5:0 | 5:0 | 23 36 47 |  | 2 |
| s0027_1_4 | 6 to 18 | 36:23 | 10:4 | 5:1 | 3:0 | 21 26 28 |  | 11 |
| s0027_1_4 | 1 to 6 | 6:1 | 4:1 | 3:0 | 3:0 | 13 21 28 |  | 2 |
| s0028_1_4 | 6 to 18 | 29:6 | 4:0 | 1:0 | 1:0 | 25 30 33 |  | 5 |
| s0028_1_4 | 1 to 6 | 5:0 | 4:0 | 1:0 | 1:0 | 15 29 33 |  | 2 |
| s0017_1_2 | 6 to 18 | 58:36 | 7:4 | 2:1 | 1:0 | 28 34 36 |  | 8 |
| s0017_1_2 | 1 to 6 | 3:6 | 1:0 | 1:0 | 1:0 | 16 29 35 |  | 2 |
| s0008_1_1 | 6 to 18 | 42:43 | 4:1 | 1:0 | 1:0 | 32 36 41 |  | 6 |
| s0008_1_1 | 1 to 6 | 9:8 | 1:2 | 1:0 | 1:0 | 20 31 37 |  | 1 |
| s0034_1_3 | 6 to 18 | 32:20 | 10:4 | 5:1 | 4:0 | 33 38 42 |  | 11 |
| s0034_1_3 | 1 to 6 | 11:0 | 7:0 | 6:0 | 4:0 | 21 30 37 |  | 2 |
| s0036_1_2 | 6 to 18 | 43:37 | 4:2 | 1:0 | 1:0 | 35 43 45 |  | 14 |
| s0036_1_2 | 1 to 6 | 8:4 | 3:0 | 2:0 | 2:0 | 22 38 43 |  | 2 |
| s0001_1_1 | 6 to 18 | 95:72 | 17:8 | 7:0 | 5:0 | 35 41 44 |  | 10 |
| s0001_1_1 | 1 to 6 | 5:9 | 0:2 | 0:0 | 0:0 | 20 34 44 |  | 2 |
| s0018_1_2 | 6 to 18 | 72:33 | 9:3 | 4:0 | 4:0 | 30 35 39 |  | 8 |
| s0018_1_2 | 1 to 6 | 5:4 | 1:1 | 0:0 | 0:0 | 17 30 36 |  | 2 |
| s0009_1_2 | 6 to 18 | 66:45 | 9:5 | 2:0 | 0:0 | 36 42 45 |  | 9 |
| s0009_1_2 | 1 to 6 | 9:4 | 3:1 | 2:0 | 1:0 | 23 36 43 |  | 2 |
| s0013_1_2 | 6 to 18 | 34:25 | 6:6 | 2:0 | 1:0 | 27 32 34 |  | 10 |
| s0013_1_2 | 1 to 6 | 3:3 | 2:1 | 2:0 | 1:0 | 13 23 29 |  | 2 |
| s0001_1_2 | 6 to 18 | 80:70 | 11:8 | 3:2 | 2:0 | 27 34 37 |  | 10 |
| s0001_1_2 | 1 to 6 | 12:6 | 4:0 | 4:0 | 2:0 | 16 25 31 |  | 2 |
| s0028_1_1 | 6 to 18 | 67:45 | 9:5 | 3:1 | 1:0 | 32 39 42 |  | 14 |
| s0028_1_1 | 1 to 6 | 6:4 | 4:0 | 3:0 | 2:0 | 17 31 38 |  | 2 |
| s0028_1_2 | 6 to 18 | 72:50 | 8:3 | 3:0 | 3:0 | 30 38 42 |  | 15 |
| s0028_1_2 | 1 to 6 | 7:3 | 3:2 | 1:0 | 0:0 | 18 33 39 |  | 2 |

Total 6 to 18 px/day, 14 fields: 804:536 at 6.5, 118:56 at 7, 41:6 at 7.5, 29:0 at 8.
Total 1 to 6 px/day, 14 fields: 100:60 at 6.5, 46:12 at 7, 31:0 at 7.5, 23:0 at 8.

## All peaks with z of at least 7.5 after cuts
Position is at BTJD "time". The last column is the pipeline's own check against MPC orbits and JPL comets; the full check belongs to session K.

| Field | px/day | Way | x, y | time | vx, vy | delta | z | V | shape | segments | known |
|---|---|---|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | 6 to 18 | fwd | 1342.6, 1496.9 | 1450.985 | -15.52, -0.39 | 7.5 | 14.4 | 18.6 | 0.92 | 8/8 | C/2011 KP36 (Spacewatch) |
| s0005_1_2 | 6 to 18 | fwd | 564.5, 497.1 | 1450.985 | -6.40, -0.20 | 19.8 | 24.5 | 21.7 | 0.86 | 8/8 | (600217) 2011 QY100 |
| s0005_1_2 | 1 to 6 | fwd | 861.4, 1579.3 | 1450.985 | -3.44, 0.16 | 39.7 | 55.4 | 20.3 | 0.91 | 8/8 | (229762) G!kun\|\|'homdima |
| s0005_1_2 | 1 to 6 | fwd | 1719.2, 1164.6 | 1450.985 | -5.03, -0.02 | 28.0 | 27.7 | 21.3 | 0.94 | 8/8 | (523644) 2010 VX11 |
| s0005_1_2 | 1 to 6 | fwd | 564.5, 497.0 | 1450.985 | -6.40, -0.19 | 19.4 | 24.5 | 21.3 | 0.98 | 7/7 | (600217) 2011 QY100 |
| s0005_1_2 | 1 to 6 | fwd | 338.5, 1850.8 | 1450.985 | -3.37, 0.12 | 46.4 | 12.9 | 22.4 | 0.94 | 8/8 | (535020) 2014 WG509 |
| s0005_1_2 | 1 to 6 | fwd | 765.4, 1965.0 | 1450.985 | -4.04, -0.22 | 32.5 | 8.2 | 22.8 | 0.82 | 8/8 | (856771) 2011 VZ24 |
| s0027_1_4 | 6 to 18 | fwd | 80.4, 1173.7 | 2048.464 | 11.21, -3.72 | 14.1 | 13.7 | 21.6 | 0.88 | 7/7 |  |
| s0027_1_4 | 6 to 18 | fwd | 880.8, 15.1 | 2048.464 | 6.46, -0.49 | 21.3 | 12.0 | 22.0 | 0.81 | 8/8 | (55576) Amycus |
| s0027_1_4 | 6 to 18 | fwd | 262.3, 326.7 | 2048.464 | 9.62, 3.66 | 15.5 | 8.3 | 20.6 | 0.85 | 8/8 |  |
| s0027_1_4 | 6 to 18 | fwd | 386.0, 51.5 | 2048.464 | 15.62, -1.43 | 4.5 | 7.8 | 22.2 | 0.87 | 8/8 |  |
| s0027_1_4 | 6 to 18 | fwd | 1897.5, 1285.1 | 2048.464 | 13.64, -0.51 | 5.3 | 7.6 | 21.9 | 0.88 | 8/8 |  |
| s0027_1_4 | 6 to 18 | rev | 1922.5, 1665.4 | 2048.464 | -13.50, -3.73 | 6.9 | 7.6 | 22.3 | 0.95 | 7/7 |  |
| s0027_1_4 | 1 to 6 | fwd | 819.6, 1979.6 | 2048.485 | 4.43, -0.10 | 34.8 | 12.5 | 22.0 | 0.83 | 8/8 |  |
| s0027_1_4 | 1 to 6 | fwd | 881.0, 15.3 | 2048.485 | 6.44, -0.49 | 18.3 | 12.0 | 21.7 | 0.93 | 8/8 | (55576) Amycus |
| s0027_1_4 | 1 to 6 | fwd | 740.1, 1969.5 | 2048.485 | 3.97, 0.11 | 31.5 | 10.6 | 22.3 | 0.82 | 8/8 |  |
| s0028_1_4 | 6 to 18 | fwd | 1785.6, 1320.5 | 2074.485 | 18.39, 1.96 | 6.3 | 46.2 | 19.9 | 0.98 | 8/8 | (145627) 2006 RY102 |
| s0028_1_4 | 1 to 6 | fwd | 88.5, 378.1 | 2074.500 | 3.74, 0.06 | 39.4 | 11.8 | 22.0 | 0.82 | 7/7 | 2010 PU75 |
| s0017_1_2 | 6 to 18 | fwd | 1711.9, 1167.5 | 1777.193 | 8.09, 1.34 | 16.2 | 12.3 | 22.1 | 0.87 | 7/7 | 2017 SX398 |
| s0017_1_2 | 6 to 18 | fwd | 422.8, 1614.7 | 1777.193 | 15.42, 3.01 | 8.6 | 7.6 | 22.7 | 0.90 | 7/7 |  |
| s0017_1_2 | 6 to 18 | rev | 375.5, 1511.7 | 1777.193 | -16.55, 6.55 | 7.8 | 7.9 | 22.6 | 0.86 | 7/7 |  |
| s0017_1_2 | 1 to 6 | fwd | 44.6, 766.2 | 1777.193 | 3.11, -0.01 | 43.7 | 30.2 | 21.1 | 0.86 | 7/7 | (202421) 2005 UQ513 |
| s0008_1_1 | 6 to 18 | fwd | 1863.2, 1172.3 | 1529.709 | -15.42, 0.59 | 5.9 | 8.1 | 22.6 | 0.92 | 6/6 |  |
| s0008_1_1 | 1 to 6 | fwd | 692.0, 1360.4 | 1529.712 | -4.05, 0.25 | 33.5 | 18.2 | 21.7 | 0.88 | 6/6 | (523773) 2014 XS40 |
| s0034_1_3 | 6 to 18 | fwd | 1074.7, 8.7 | 2241.414 | 17.85, -2.42 | 6.3 | 9.1 | 20.8 | 0.86 | 5/5 |  |
| s0034_1_3 | 6 to 18 | fwd | 1343.0, 1127.7 | 2241.414 | 6.42, 0.01 | 21.5 | 8.5 | 22.7 | 0.88 | 8/8 |  |
| s0034_1_3 | 6 to 18 | fwd | 569.0, 247.2 | 2241.414 | 10.51, -0.51 | 10.3 | 8.1 | 22.7 | 0.71 | 8/8 | 2021 CP5 |
| s0034_1_3 | 6 to 18 | fwd | 286.4, 1828.9 | 2241.414 | 15.25, -2.00 | 6.8 | 8.1 | 22.6 | 0.81 | 8/8 |  |
| s0034_1_3 | 6 to 18 | fwd | 101.7, 1446.0 | 2241.414 | 10.50, -2.07 | 10.2 | 7.5 | 22.4 | 0.87 | 7/7 |  |
| s0034_1_3 | 6 to 18 | rev | 220.5, 17.4 | 2241.414 | -16.13, 3.69 | 7.3 | 7.6 | 21.8 | 0.90 | 5/6 |  |
| s0034_1_3 | 1 to 6 | fwd | 1602.1, 1601.4 | 2241.444 | 3.73, -0.19 | 35.4 | 12.7 | 22.3 | 0.88 | 8/8 | 2026 ES136 |
| s0034_1_3 | 1 to 6 | fwd | 1087.6, 1508.6 | 2241.444 | 3.33, 0.17 | 48.2 | 12.3 | 22.4 | 0.88 | 8/8 | (670857) 2014 BD70 |
| s0034_1_3 | 1 to 6 | fwd | 1413.4, 861.0 | 2241.444 | 4.11, 0.04 | 34.3 | 10.9 | 22.3 | 0.77 | 8/8 | (672947) 2014 YD50 |
| s0034_1_3 | 1 to 6 | fwd | 1133.3, 641.7 | 2241.444 | 4.63, 0.23 | 28.1 | 8.5 | 22.7 | 0.88 | 8/8 |  |
| s0034_1_3 | 1 to 6 | fwd | 1099.2, 1942.0 | 2241.444 | 3.80, -0.10 | 52.2 | 7.7 | 23.0 | 0.89 | 8/8 | 2026 AV33 |
| s0034_1_3 | 1 to 6 | fwd | 1343.2, 1127.5 | 2241.444 | 6.44, 0.01 | 22.0 | 7.6 | 22.6 | 0.92 | 8/8 |  |
| s0036_1_2 | 6 to 18 | fwd | 886.7, 734.9 | 2293.457 | -9.58, -2.45 | 14.9 | 9.5 | 22.6 | 0.90 | 7/8 |  |
| s0036_1_2 | 1 to 6 | fwd | 274.2, 1801.5 | 2293.481 | -5.26, -0.37 | 29.5 | 9.2 | 22.6 | 0.92 | 8/8 |  |
| s0036_1_2 | 1 to 6 | fwd | 1686.9, 1488.7 | 2293.481 | -3.16, 0.03 | 47.6 | 8.7 | 22.6 | 0.92 | 8/8 | 2015 DZ250 |
| s0001_1_1 | 6 to 18 | fwd | 387.3, 1900.0 | 1339.250 | -11.46, -0.41 | 9.8 | 15.8 | 21.9 | 0.94 | 8/8 | (773892) 2022 SJ21 |
| s0001_1_1 | 6 to 18 | fwd | 1505.8, 1979.2 | 1339.250 | -6.94, -1.20 | 20.0 | 12.5 | 22.3 | 0.86 | 8/8 | (523709) 2014 JD80 |
| s0001_1_1 | 6 to 18 | fwd | 753.0, 1060.1 | 1339.250 | -16.53, 2.27 | 6.4 | 9.5 | 22.5 | 0.98 | 8/8 | 2014 HY195 |
| s0001_1_1 | 6 to 18 | fwd | 1338.5, 470.8 | 1339.250 | -7.31, 0.74 | 18.7 | 9.0 | 22.8 | 0.84 | 8/8 |  |
| s0001_1_1 | 6 to 18 | fwd | 809.7, 795.5 | 1339.250 | -17.76, -2.36 | 5.2 | 8.2 | 22.6 | 0.89 | 8/8 |  |
| s0001_1_1 | 6 to 18 | fwd | 1539.8, 334.6 | 1339.250 | -10.23, 2.49 | 12.2 | 7.9 | 22.8 | 0.90 | 8/8 |  |
| s0001_1_1 | 6 to 18 | fwd | 818.1, 1633.8 | 1339.250 | -15.18, 4.46 | 4.9 | 7.5 | 22.7 | 0.89 | 8/8 |  |
| s0018_1_2 | 6 to 18 | fwd | 303.1, 986.8 | 1802.854 | 14.83, 0.70 | 12.6 | 20.9 | 20.9 | 0.93 | 8/8 | C/2013 US10 (Catalina) |
| s0018_1_2 | 6 to 18 | fwd | 419.8, 625.9 | 1802.854 | 17.45, -1.87 | 5.5 | 11.2 | 22.0 | 0.96 | 8/8 | 2019 TL8 |
| s0018_1_2 | 6 to 18 | fwd | 170.5, 2029.1 | 1802.854 | 7.74, 0.38 | 17.9 | 9.6 | 22.5 | 0.82 | 8/8 |  |
| s0018_1_2 | 6 to 18 | fwd | 477.9, 1287.9 | 1802.854 | 18.15, -3.71 | 8.2 | 8.7 | 22.4 | 0.95 | 8/8 |  |
| s0009_1_2 | 6 to 18 | fwd | 1601.7, 1569.4 | 1556.042 | -11.02, 0.49 | 20.6 | 7.7 | 22.1 | 0.85 | 8/8 |  |
| s0009_1_2 | 6 to 18 | fwd | 544.8, 1746.2 | 1556.042 | -18.52, 0.08 | 4.8 | 7.9 | 22.8 | 0.94 | 8/8 |  |
| s0009_1_2 | 1 to 6 | fwd | 93.3, 503.6 | 1556.046 | -3.49, 0.01 | 42.4 | 15.9 | 22.0 | 0.75 | 7/7 | (673087) 2015 AJ281 |
| s0009_1_2 | 1 to 6 | fwd | 1753.5, 2022.7 | 1556.046 | -3.45, -0.04 | 40.9 | 7.8 | 22.8 | 0.88 | 7/8 | 2014 FX71 |
| s0013_1_2 | 6 to 18 | fwd | 147.1, 1118.5 | 1668.151 | -9.93, -0.69 | 12.0 | 13.2 | 21.9 | 0.93 | 7/7 | (328884) 2010 LJ109 |
| s0013_1_2 | 6 to 18 | fwd | 978.1, 1541.5 | 1668.151 | -7.86, 0.20 | 13.4 | 7.6 | 22.6 | 0.84 | 6/7 |  |
| s0013_1_2 | 1 to 6 | fwd | 73.4, 1988.4 | 1668.179 | -3.84, 0.28 | 32.1 | 11.7 | 22.0 | 0.84 | 7/7 |  |
| s0013_1_2 | 1 to 6 | fwd | 362.8, 2043.3 | 1668.179 | -5.40, 0.23 | 26.8 | 7.8 | 21.8 | 0.72 | 6/6 |  |
| s0001_1_2 | 6 to 18 | fwd | 89.7, 635.1 | 1339.251 | -9.62, -1.18 | 11.7 | 33.1 | 20.1 | 0.93 | 7/7 |  |
| s0001_1_2 | 6 to 18 | fwd | 682.5, 604.6 | 1339.251 | -5.78, 1.64 | 23.3 | 9.7 | 22.6 | 0.80 | 8/8 |  |
| s0001_1_2 | 6 to 18 | fwd | 847.9, 1539.2 | 1339.251 | -9.67, -1.28 | 14.4 | 7.6 | 22.8 | 0.95 | 8/8 |  |
| s0001_1_2 | 6 to 18 | rev | 1527.7, 398.7 | 1339.251 | 17.98, -0.12 | 6.9 | 7.6 | 22.5 | 0.86 | 7/7 |  |
| s0001_1_2 | 6 to 18 | rev | 1878.3, 131.9 | 1339.251 | 8.53, 0.20 | 14.7 | 7.5 | 20.8 | 0.83 | 6/7 |  |
| s0001_1_2 | 1 to 6 | fwd | 80.8, 1340.2 | 1339.254 | -3.35, -0.04 | 38.1 | 16.0 | 22.1 | 0.88 | 8/8 |  |
| s0001_1_2 | 1 to 6 | fwd | 682.3, 604.2 | 1339.254 | -5.79, 1.60 | 22.8 | 10.1 | 22.2 | 0.90 | 8/8 |  |
| s0001_1_2 | 1 to 6 | fwd | 1690.6, 639.4 | 1339.254 | -2.17, -0.24 | 71.6 | 7.9 | 20.9 | 0.82 | 4/5 |  |
| s0001_1_2 | 1 to 6 | fwd | 1611.5, 1785.8 | 1339.254 | -5.43, -0.37 | 24.3 | 7.8 | 22.6 | 0.85 | 8/8 |  |
| s0028_1_1 | 6 to 18 | fwd | 1127.5, 1789.4 | 2074.485 | -15.40, 3.19 | 13.6 | 8.2 | 20.9 | 0.84 | 5/6 |  |
| s0028_1_1 | 6 to 18 | fwd | 691.5, 1151.1 | 2074.485 | -8.59, -1.49 | 23.6 | 7.8 | 21.2 | 0.85 | 5/5 |  |
| s0028_1_1 | 6 to 18 | fwd | 922.1, 20.9 | 2074.485 | -17.11, -0.13 | 6.8 | 7.8 | 22.6 | 0.96 | 6/7 |  |
| s0028_1_1 | 6 to 18 | rev | 1694.9, 1054.1 | 2074.485 | 13.08, 2.58 | 8.4 | 7.6 | 22.7 | 0.93 | 6/7 |  |
| s0028_1_1 | 1 to 6 | fwd | 526.5, 1089.4 | 2074.500 | -5.28, -0.41 | 26.7 | 18.1 | 21.5 | 0.93 | 7/7 |  |
| s0028_1_1 | 1 to 6 | fwd | 1947.2, 1298.5 | 2074.500 | -3.36, -0.01 | 47.0 | 12.4 | 22.3 | 0.81 | 7/7 |  |
| s0028_1_1 | 1 to 6 | fwd | 47.2, 122.0 | 2074.500 | -3.42, 0.02 | 46.4 | 7.5 | 22.2 | 0.88 | 6/6 |  |
| s0028_1_2 | 6 to 18 | fwd | 752.4, 356.6 | 2074.485 | -11.50, -1.01 | 15.6 | 16.3 | 21.5 | 0.89 | 8/8 | C/2011 J2 (LINEAR) |
| s0028_1_2 | 6 to 18 | fwd | 1386.2, 1590.2 | 2074.485 | -11.21, -0.21 | 10.4 | 11.5 | 22.3 | 0.95 | 8/8 | (773892) 2022 SJ21 |
| s0028_1_2 | 6 to 18 | fwd | 126.7, 1046.1 | 2074.485 | -7.55, 0.94 | 16.7 | 8.1 | 22.8 | 0.77 | 6/7 |  |
| s0028_1_2 | 1 to 6 | fwd | 2038.9, 1543.1 | 2074.500 | -5.52, -0.26 | 26.8 | 7.5 | 22.3 | 0.84 | 4/4 |  |
