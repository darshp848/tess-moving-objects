# S13 camera 1 CCD 3, slow peak p3 (1527.8, 1959.3): independent review (session R)

24 December 2026, 15:32 to 15:55 UTC. Private. Nothing was sent or submitted to anyone. Same method and code as for p1 and p2 (`../README.md`); the programs here load the ones in the parent directory.

## Verdict
- **p3: confirmed from the ground** (five nights of G's list measured blind, one orbit, the ground-only orbit lands on the TESS peak), **and very probably Candidate-3 of Han et al. 2026** (arXiv 2611.18452), a TESS-only candidate there. Not unknown. No word "new" or "discovery" applies.
- Weight, said plainly: three nights of 2019 and two of 2022. One orbit fits them (chi2 8.4 for 6), but the two 2022 nights pull against each other at 2.7 sigma along the track when either is left out.
- The 2022-09-10 image that G counts as "mild tension" does show the object in my measurement (S/N 5.9 at 0.08, -0.15 arcsec from my prediction). That removes the tension and adds a sixth night, not blind.

## Test 1: blind measurement
Rule: `rules.txt`, 15:33 UTC, before any pixel; from G only the image labels and places rounded to 2 arcsec. `run_measure.py`, `assemble.py`, `my_positions.json` (sha256 a80dffde..., 15:40 UTC), `stamps.png`.

| Image | Mid UTC (header) | RA | Dec | error (arcsec) | S/N | seeing (arcsec) | mine minus G (arcsec) |
|---|---|---|---|---|---|---|---|
| c4d_190601_074252 g S18 | 2019-06-01 07:43:37.2 | 289.283933 | -39.355769 | 0.063, 0.066 | 11.1 | 1.34 | +0.02, -0.05 |
| c4d_190607_075633 g N16 | 2019-06-07 07:57:18.6 | 289.127901 | -39.420227 | 0.118, 0.118 | 7.1 | 1.57 | -0.07, -0.10 |
| c4d_190731_023052 r S31 | 2019-07-31 02:31:37.7 | 287.364341 | -39.747085 | 0.027, 0.028 | 21.2 | 1.03 | -0.03, -0.05 |
| c4d_220629_093412 g S25 | 2022-06-29 09:34:57.2 | 302.281561 | -39.916736 | 0.061, 0.059 | 14.1 | 1.56 | +0.03, -0.06 |
| c4d_221009_024630 z N31 | 2022-10-09 02:47:15.1 | 299.839658 | -39.928611 | 0.047, 0.056 | 12.5 | 0.99 | +0.01, -0.03 |
| c4d_221009_024828 z S26 | 2022-10-09 02:49:13.2 | 299.839673 | -39.928598 | 0.044, 0.048 | 11.0 | 0.92 | +0.02, -0.07 |

- All six found, one peak each inside 2.5 arcsec (0.4 to 1.3 arcsec from the rounded place). 146 to 857 tie stars. Times agree with G to 0.4 s.
- Mine minus G: at most 0.10 arcsec, inside my errors. The Dec difference has the same sign in all six (mean -0.06 arcsec): a small zero-point difference between the two ties. I cannot say whose.
- Same place on other nights (`run_empty.py`, 5 images each, g, r, i, z, 2019 to 2023): forced S/N -5.0 to +1.5. All empty by rule B.
  The 2019-06-07 place gives -2.0 to -5.0: a brighter neighbour sits in the background ring. Empty at the place itself (largest smoothed S/N within 1.5 arcsec: 0.9).
- The two October images are 118 s apart; the positions differ by 0.04, 0.05 arcsec (orbit: 0.03). Too short to show motion. It does rule out a cosmic ray.
- One magnitude only (r 22.08 +- 0.05 on 2019-07-31); the catalogue service gave errors for the rest. G's brightness doubts (g 23.05 to 22.35) were not tested.
- The ESA Gaia archive answered 503 for some minutes; one image (024828) used the Data Lab copy of Gaia DR3. Said in `my_positions.json`.

## Test 2: orbit and each night left out
`fit_p3.py`, `my_orbit_p3.json`. Six positions, five nights, no TESS, no starting orbit from G.
chi2 8.4 for 6 degrees of freedom (p 0.21). Heliocentric at JD 2458650.5: a 193.75, e 0.8630, i 21.222, node 54.755, q 26.535, r 27.63 au. Largest residual 0.15 arcsec (2019-06-01 Dec, 2.3 sigma).

| Night left out | miss (arcsec) | predicted error (arcsec) | sigma | chi2 of the others |
|---|---|---|---|---|
| 2019-06-01 | -0.04, +0.18 | 0.12, 0.05 | -0.3, +2.2 | 1.8 / 4 |
| 2019-06-07 | -0.03, +0.07 | 0.06, 0.03 | -0.2, +0.6 | 8.0 / 4 |
| 2019-07-31 | +0.34, -0.06 | 1.30, 0.41 | +0.3, -0.2 | 1.6 / 4 |
| 2022-06-29 | +1.70, -0.04 | 0.63, 0.04 | +2.7, -0.5 | 0.4 / 4 |
| 2022-10-09 (both) | -1.47, +0.09 | 0.54, 0.06 | -2.7, +1.1 | 0.2 / 2 |

All inside my 3 sigma line. The two 2022 nights are the weak point: each misses by 1.5 to 1.7 arcsec along the track when predicted from the rest (2.7 sigma; these two tests are one tension seen twice).
G says the same in its own words (June 2022 was picked among six candidates; fitted without it, it lies 1.79 arcsec east). A wrong link would miss by far more: the 2019-only orbit leaves hundreds of arcsec free in 2022.

**Added check, not blind** (`rules.txt` addendum 15:46, `sept2022.py`, `sept_measure.py`): 2022-09-10 z, two exposures, at the places my orbit predicts (error 0.03 arcsec).
- c4d_220910_044242: source S/N 5.9 (fit; forced 6.0), 0.08, -0.15 arcsec from the prediction (0.4, 0.8 sigma). Same place on six images of other nights: -1.6 to +1.6.
- c4d_220910_041234 (shallower, 59 px from the CCD edge): forced S/N 1.95, no peak. From the October flux I expect 3.7 here and 4.8 in the other. Together: seen at about the expected brightness.
- G reports "S/N 2.0 to 2.6 and 1.9" at the place. I do not reproduce the low value for 044242.

## Test 3: is it the TESS peak?
`tess_check.py`, `tess_check.json`. Ground-only orbit from TESS, SPOC WCS, as for p1 and p2.
Predicted x 1527.90, y 1959.48 at tref; peak 1527.82, 1959.29: **0.21 px**. Mean rate 4.573, +0.373 px/day; peak 4.592, +0.373: difference **-0.019, +0.000**. Pass.
(Speed at tref itself: 4.944, +0.274; 0.35 above the peak's vx, as for p1 and p2, because the peak rate is a mean.) The ground object is the TESS peak; not star residue.

## Test 4: known objects
- JPL sb_ident (`known.py`, `jpl_ident.json`), W84, 2 arcmin half-width, asteroids and comets, asked 15:42 to 15:46 UTC on 24 December 2026, at my places of 2019-06-01, 2019-07-31, 2022-10-09: nothing in the box at any of the three. (This search cannot see the Han et al. objects.)
- Han et al. 2026, Candidate-3 (`han_p3.py`, `han_check_p3.json`; paper numbers as quoted in `LITERATURE.md` and `NOTE-FOR-G.md`, paper not opened by me). My ground-only orbit at JD 2460000.5, barycentric:

| | a | e | i | q | distance from the Sun | CCD |
|---|---|---|---|---|---|---|
| p3, mine | 182.3 +- 0.1 | 0.8545 | 21.245 | 26.512 +- 0.001 | 26.71 (July 2023), 26.52 (Aug 2025), 26.51 (June 2026) | on S67 1-2 (x 991, y 1975), S95 1-1 (636, 1820), S105 1-2 (1798, 1119) |
| Candidate-3 | 173 +- 23 | 0.846 +- 0.019 | 21.2 | 26.52 +- 0.08 | 26.6 | S67 1-2, S95 1-1, S105 1-2; V 21.9 |

  **Very probably the same object.** a, e and q agree within 0.4, 0.4 and 0.1 of the paper's sigma, i within the printed decimal, the distance within 0.1 au, and my orbit puts it on the three named CCDs (three different ones).
  Stronger than for p1, because the paper's elements for Candidate-3 are tighter and there are three sectors. Not proven by me: the paper prints no positions, and I read no pixel of S67, S95 or S105.
- MPC lists, SkyDex, GCT, Giorgi: not searched by me for p3.

## Test 5: G's numbers, rules and wording
Orbit, G's five-night state (`s0013_1_3_1528_1959_fit5.json`, with TESS) carried to my epoch: a 193.77, e 0.8631, i 21.222, q 26.535, against mine 193.75, 0.8630, 21.222, 26.535.
Sky, mine minus G: 2019-07-04 -0.01, -0.13; 2022-10-09 +0.02, -0.05; 2025-08-07 -0.21, -0.02; 2026-12-25 -0.35, -0.05 arcsec. The same orbit. (`compare_p3.py`, `compare_p3.json`)

Rules before results (commit times, UTC, branch `origin/fable-followup-2`): `s0013_1_3_1528_1959_rules_G.txt` has 14 pushes from 12:52:48 to 14:38:47, each only appends. Rule for July 31 pushed 12:52:48 and 12:58:43, result 13:04:03.
Rule for 2022-06-29 pushed 13:40:50, result 13:59:47. Six hypotheses with their October places pushed 13:59:47, October result 14:07:25. TESS identity rule pushed 14:40:48 (eaaf1f1), result 15:17:22. In order.

Mistakes and weak points, with file and line (branch at caf9123):
1. `results/followup/s0013_1_3_1528_1959.md` line 38 (and the last entry of the rules file, line 131): 2022-09-10 z "S/N 2.0 to 2.6 and 1.9 ... mild tension". For c4d_220910_044242 I get 5.9 at the predicted place. The tension is not real, or much smaller. This also bears on line 51 ("fainter than about 21.8 on 2022-09-10").
2. `SUMMARY-G.md` line 12: "confirmed from the ground on five DECam nights". By G's own rule (two nights that pass in a year other than 2019, places written before the pixels) only October 2022 is a predicted night; June 2022 was chosen among six candidates because it makes October work. The line says so in its second column; the verdict column does not. Fair: "three linked nights in 2019, one hypothesis night and one predicted night in 2022". My left-out test agrees with this weight.
3. `SUMMARY-G.md` lines 10 and 12, `s0013_1_3_rules_G.txt` lines 73 and 80, `s0013_1_3_1528_1959.md` line 72, `s0013_1_3_869_1928.md` line 1: "it is Candidate-1 / Candidate-3", "identity test passed". See the next section: "very probably" is the fair word, and "identity test" promises more than the test can show.
4. `s0013_1_3_rules_G.txt` lines 58 to 59 make the TNO-9 control a condition of the identity test. The p1 and p3 results were declared at 14:59:17 and 15:17:22 (lines 69, 76); the control came at 15:44:19 (line 83). It passed, so nothing changes, but the verdicts were written before their control.
5. `s0013_1_3_1528_1959.md` line 53 (said by G): two S/N scales; on the whole-chip scale 2019-06-07 g reads 4.6, under the rule's 5. On my scale it is 7.1 (fit) and 7.5 (smoothed peak). It passes.
6. `s0013_1_3_1528_1959.md` line 18: chi2 1.67 for 12 numbers with 0.2 arcsec assumed does not test the errors. With measured errors (0.03 to 0.12 arcsec) chi2 is 8.4 for 6.
7. No "new", "first" (other than "first ground detection", which is a claim about what was searched and should be worded "no ground detection is published in the paper") or "discovery" found in the p3 record. `SUMMARY-G.md` line 10 says "ours would be the first ground images": this should say on what search it rests.

## "Is" or "probably" for p1 = Candidate-1 (and p3 = Candidate-3)
How G tested it (`s0013_1_3_rules_G.txt` lines 45 to 90): TESS frames of the sectors and CCDs the paper names were summed along the track of the ground orbit, with no freedom. p1: S/N 10.9 (S94 1-3) and 12.6 (S105 1-3), flux 0.33 and 0.37 e/s against the paper's 0.49 and 0.41. Rule pushed 14:37:32, result 14:59:17. Control TNO-9: 0.42 and 0.37 against 0.57 and 0.47.
- What the test shows: our object is there, in those sectors, on that CCD, and as bright as the paper's object once G's flux scale is taken into account (control ratio 0.74 and 0.79; p1 0.67 and 0.90; p3 0.76, 0.83, 0.88).
- What it cannot show: that the paper's detection is at the same place. A real object with an orbit good to 0.5 arcsec was bound to appear on its own track; it was already at S/N 10.5 in Sector 27. So the test could hardly fail, and "identity test passed" overstates it.
- What carries the identity: inclination (18.55 against 18.6), distance (34.59 and 34.74 against 34.6), both sectors on the named CCD, and brightness, together with the fact that the paper lists one such object there, not two. A second object of V 22 with the same inclination to 0.1 deg and distance to 0.2 au on the same CCD in both sectors is unlikely, of order one in a thousand by my rough count (a few tens of V < 22.2 objects per CCD, 0.1 of 30 deg, 0.3 of 15 au). The paper's errors on a, e, q for Candidate-1 are too wide to add much.
- A caution on sector and CCD alone: the paper has three objects on S94 1-3 (TNO-9, Candidate-1, Candidate-7), and G finds p2 in S105 1-3 and p1 in S67 1-3 where the paper does not list them. So "same sector and CCD" is weak by itself.
- **Fair word: "very probably".** "Is" may stand only if the same sentence says that the paper prints no positions and that the match is by inclination, distance, sector, CCD and flux. `SUMMARY-G.md` line 10 has that only in part; the record's line 10 has it. "Probably" alone is now too weak. For p3 the case is stronger (three sectors on three CCDs, q to 0.01 au), same wording.
- What would settle it: positions or pixel coordinates from the authors. Asking them is the owner's decision.

## Not checked
- The paper itself; any TESS pixel of S67, S94, S95, S105 (G's forced sums were read, not redone).
- MPC, SkyDex, GCT, Giorgi lists for p3. sb_ident only with a 2 arcmin box at three times.
- Magnitudes (one of six), colours, G's brightness changes, the 2020-10-10 g image, E's positions for p3.
- Whether the Dec zero-point difference of 0.06 arcsec is mine or G's.
- Other-night emptiness in 5 or 6 images per place, not all listed ones.
- Images outside the Legacy Surveys viewer. One telescope, one server.

## Files
`rules.txt`, `common.py`, `run_measure.py`, `run_empty.py`, `assemble.py`, `my_positions.json`, `stamps.png`, `fit_p3.py`, `my_orbit_p3.json`, `tess_check.py`, `tess_check.json`, `known.py`, `jpl_ident.json`,
`han_p3.py`, `han_check_p3.json`, `compare_p3.py`, `compare_p3.json`, `sept2022.py`, `sept2022.json`, `sept_measure.py`, `sept_measure.json`. Downloads: `/home/user/work-r/s13/p3/`.
