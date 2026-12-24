# Independent review of five ground follow-up claims of worker E

Reviewer: separate agent. I wrote none of the code under review. 24 December 2026, 14:17 to 15:50 UTC. Claim 5 was added at 15:22 on the coordinator's request and had less time. Private. Nothing was sent to anyone.
My code: `results/followup/code_review_e/`. My rules, pushed at 14:39:44 UTC before I read any pixel of the test images: `results/followup/review_e_rules.txt` (commit 659b97e; claim 5: commit d89d2a3, 15:22:41 UTC).
Aim: to show that a claim is wrong, or that the object is already known.

## Verdicts

| # | Record | Verdict | Main reason |
|---|---|---|---|
| 1 | `s0013_869_1928.md` | **stands with changes** | The object is real: an image I predicted myself (2024) shows it. But it is probably **Candidate-1 of Han et al. 2026**, which the record does not say. |
| 2 | `s0013_995_1995.md` | **stands with changes** | The orbit holds in my own fit. But it is **TESS TNO-9 of Han et al. 2026, already published**. The record says no list holds it. I could not test a clean unused image. |
| 3 | `s0013_1528_1959.md` | **stands with changes** | The three sources are there and fit TESS. No unused image could be tested, by the record or by me. It is probably **Candidate-3 of Han et al. 2026**. The label should be "linked candidate" until an unused image passes. |
| 4 | `s0007_784_1742.md` | **stands** (small corrections) | ZTF images of four later seasons, not used by the record, show the source on the record's orbit in every season. The final rule was fair in my judgement. I found it in no list. |
| 5 | `s0018_867_1974.md` | **stands** (small corrections) | My own orbit from DECam and TESS alone, without ZTF, gives the same elements as the record's ZTF orbit. The 2014 DECam source belongs to it. The ZTF season after the record's last one (2022-23, 149 images) shows the source on the record's path at S/N 15.9. |

The largest error is the same in records 1 to 3: the tables of Han et al. 2026 in `LITERATURE.md` were not compared. All three Sector 13 objects have a counterpart there.

## Already published? (records 1 to 3)

I moved my orbits to the later sectors and used the repository's field headers only for the TESS pointing (`han.py`).

| | This work (my fit) | Han et al. 2026 (`LITERATURE.md`) | CCDs where my orbit falls |
|---|---|---|---|
| Claim 2 | a 39.63, e 0.247, i 16.70, q 29.83, r 31.00 (S67), 31.31 (S94), V 21.7, H 6.9 | **TNO-9**: a 39.22, e 0.239, i 16.70, q 29.83, r 31.2, V 21.7, H 6.7; sectors 67/1-3, 94/1-3 | S67 1-3 (x 1278, y 1692), S94 1-3 (x 129, y 1701). Also S105 1-3 |
| Claim 1 | i 18.53, r 34.59 (S94), 34.74 (S105), V 21.8, H 6.6 | **Candidate-1**: i 18.6, r 34.6, V 21.9, H 6.4; sectors 94/1-3, 105/1-3 | S94 1-3 (x 287, y 1997), S105 1-3 (x 673, y 1888). Also S67 1-3, which Han does not list |
| Claim 3 | i 21.21, r 26.65 (S67), 26.45 (S95), 26.43 (S105), V 22.6 (record) | **Candidate-3**: i 21.2, r 26.6, V 21.9, H 7.6; sectors 67/1-2, 95/1-1, 105/1-2 | S67 1-2 (x 994, y 1974), S95 1-1 (x 649, y 1820), S105 1-2 (x 1808, y 1104). Not on S94 1-2 or 1-3 |

- Claim 2 meets all four limits that worker E set for TNO-8 (0.5 au in a, 0.02 in e, 0.2 deg in i, 0.5 au in r). It should be reported like TNO-8: "very probably TESS TNO-9, already published".
- Claims 1 and 3: Han gives only i, r, V and sectors for candidates. All agree, and for claim 3 all three listed CCDs agree. A CCD is 12 deg wide, so the place test is coarse. Claim 3 is 0.7 mag fainter in the record than in Han. I call both "probably the same object". Han's candidates had no ground confirmation as far as `LITERATURE.md` says, so the DECam orbits add something, but the objects are not unreported.
- Claim 4: no row of Han's tables has i near 30.9 with r near 45.6. DTN0002 (i 33.95, Sector 7 camera 2) is not it.

Other lists, checked by me on 24 December 2026 with my own code on worker D's data files (`knownrev.py`):
- By place in space, five dates from 2019 to 2026, 13,392 orbits with a > 5.5 au or far aphelion, and comets (MPCORB of 23 December 2026): no body within 1.2 au of any of the four orbits. The nearest are old comets on extrapolated orbits and unrelated short-arc objects 1.3 to 6 au away.
- By elements (a, e, i, node), same file and `supp.json` (3,152 orbits): nearest to claim 1: 2026 DA91 = GCT0295 (i 18.34, node 41.6, r 38.0); claim 2: (534631) 2014 UX229 (i 15.98), 2011 UD411; claim 3: 2026 GC133 (a 134, i 23.1); claim 4: 2026 EO130 and 2026 EN123 (a 40 to 41, arcs of 14 and 24 days). None agrees in i and node together with r.
- JPL sb_ident, asteroids, 0.1 deg half width, at three dates per object (claim 4: 2019-01-20, 2025-01-28, 2026-12-25): only main-belt objects, the nearest 130 arcsec away.
- So TNO-9 has no designation in the MPC file that I could find.

## Claim 1: S13 1-3 (868.5, 1928.2)

**(a) Own orbit.** Fit of the eight DECam positions, six starting distances from 25 to 65 au: all end at chi2 3.17 for 16 numbers. a 52.674 +- 0.003, e 0.3616, i 18.530, q 33.626, node 47.360, peri 228.046 +- 0.011, r 33.904. Same as the record to the last digit. With TESS: 5.31.
- Leave one night out: each left-out position lies within 0.19 arcsec of the place predicted from the others (largest: 2023, 0.19 arcsec, error 0.30 x 0.14).
- chi2 3.2 for 10 degrees of freedom: so low a value comes in 2% of cases. The errors (0.08 to 0.12 arcsec) are generous. Not a problem.

**(b) Unused image: PASS, narrowly.** DECam c4d_240627_082155 z, 90 s (viewer ls-dr11, decam-1306330-N25). Predicted 306.87878 -37.84293, error 0.14 x 0.09 arcsec. Found: a star-like source (width 0.99 of the stars) 0.13 arcsec from the place, at 306.87881 -37.84296.
- S/N 6.0 with the noise from a box of 240 pixels (my standard measure, used for all positions below). With a box of 66 pixels the S/N is 4.75, under the limit of 5. The place is 24 pixels from the CCD edge.
- z 21.83 with the header zero point (expected 21.5 to 22.0). Header zero points proved wrong by 0.5 mag in g, so this value is rough. Depth by my measure: z 21.95 at 5 sigma, just short of the 22.0 I asked for.
- Same place on four images of other nights: S/N 2.2 (z, shallow), 0.9 (r), 1.6 (r), -1.1 (g). A red fixed star could hide from the r and g images, and the other z image reaches only 20.9. A chance source of this brightness within 0.6 arcsec is unlikely (about 0.003 for 10 sources per square arcminute).
- The arc is now 6.0 years, nine images on eight nights.

**(c) Positions measured again** (my centroid, Gaia DR3 tie at the epoch, 58 to 113 stars): 2018-07-13 g S/N 24, 2019-06-06 g S/N 24, 2022-10-09 z S/N 7.9, 2023-06-17 r S/N 26.5. Mine minus record: at most 0.06 arcsec east and 0.13 arcsec south (2022). Widths 0.97 to 1.05 of the stars. Other nights at those places: S/N at most 2.1 on 14 image checks. I did not find the "faint fixed source" near the 2018 place in the four images I loaded (S/N at most 2.1); the record's 4.0 came from other images.

**(e) TESS against the ground-only orbit:** all nine track points within 9.3 arcsec; mean 0.3 arcsec east, 2.8 north. The track's rate differs by about 0.5 arcsec/day, inside the stated error.

**Corrections needed**
1. "No list checked below holds this object": add Han's Candidate-1 (table above). "Not checked: TESS TNO-7" is the wrong row to worry about.
2. "Not tried: DECam ... 2024": the 2024-06-27 z image is in the viewer and passes.
3. Magnitudes: agreed. With zero points from Gaia DR3 stars (36 to 97 per image) I get g 22.13 and 22.12 (record 22.04, 22.06) and r 21.66 in 2023 (record: not measured). The header zero points are wrong by 0.5 to 0.6 mag in g and must not be used. I could not calibrate z this way, so my z values (2022, 2024) are not reliable.
4. My positions are on average 0.06 arcsec south of the record's. The orbit does not change.
5. Sector 67 camera 1 CCD 3 also holds the object (x 1337, y 1865). Worth saying under "Next".

## Claim 2: S13 1-3 (994.7, 1995.3)

**(a) Own orbit.** Six DECam positions: chi2 2.43 for 12 numbers. a 39.625 +- 0.024, e 0.2473 +- 0.0010, i 16.6987, q 29.827, node 16.464, peri 244.34 +- 0.37, r 30.477. Same as the record. With TESS: 7.00.
- Leave one night out: within 0.2 arcsec for the five nights of 2019. The 2021 night is predicted with an error of 6.1 x 0.6 arcsec and lies 4.9 arcsec away, along the long axis.
- Everything after October 2019 rests on that one source of 2021 (my S/N 7.0; record 5.9 to 7.9). Without it the arc is 141 days.

**(b) Unused image: NO TEST.** The viewer serves no unused image at a clean place (2014, 2015, 2017, 2018, 2022 to 2024 exposures of the CADC list are not served). The only one is c4d_190808_005533 i, next to a bright star.
- The star is 3.7 arcsec away and is not saturated in this image (peak 21,700 of 47,994 counts). The record says "saturated".
- After subtracting the star turned by 180 degrees: an excess of 2.6 sigma, i 21.57, 0.05 arcsec from the predicted place. The ring noise gives a depth of only i 20.85. By my rule that is no test.
- My rule had a fault: it asked that the mirror place show no equal negative source. A turned subtraction must give one. I ignored that clause. It did not decide anything.
- The CADC list shows deep DECam series of April to June 2025 at the orbit's place (r 185 s, i 150 s, z 155 s). They would be a strong test. Not served by the viewer; the NOIRLab archive host resets the connection here.

**(c) Positions measured again:** 2021-09-21 z: S/N 7.0, 0.03 arcsec east and 0.05 south of the record, width 1.05, other nights at most 0.6 on four images. 2019-06-23 z: S/N 16.9, 0.02 arcsec east and 0.03 south, width 1.00, other nights at most 0.7 on four images. 2019-06-06 g was not measured again.

**(e) TESS against the ground-only orbit:** within 15.7 arcsec (first point), mean 1.3 east, 2.3 north. The record says 16 and 9: agreed.

**Independent support:** Han et al. saw TNO-9 in Sectors 67 and 94 on the CCD where this orbit falls. That is a check of the orbit four and six years after the DECam nights, by another team.

**Corrections needed**
1. State at the top: very probably TESS TNO-9 (Han et al. 2026), already published. Remove "No list checked below holds this object".
2. "saturated star 3 arcsec away": not saturated, 3.7 arcsec.
3. Say that the orbit after 2019 rests on one source of S/N 6 to 8.
4. "Not tried: DECam 2022-10-09 z": the viewer does not serve that CCD for this place.

## Claim 3: S13 1-3 (1527.8, 1959.3)

**(a) Own orbit.** Three positions give six numbers for six unknowns: the ground-only fit has chi2 0 and tests nothing. a 202 +- 76, e 0.869 +- 0.033, q 26.50 +- 0.53, i 21.204 +- 0.061, node 54.69 +- 0.21, r 27.60 +- 0.05. With TESS: chi2 0.99, a 205, e 0.871. In the linear error cloud no orbit has e < 0.6; 0.3% are unbound.
- So "Fit of all three with TESS: chi2 1.0" carries little weight. The sources were picked inside ellipses made from the TESS track, and TESS has 12 arcsec errors.
- The test that counts: my fit to June 1, July 31 and TESS predicts June 7 with an error of 2.05 x 1.27 arcsec (the record says 1.3). The source lies 0.39 arcsec east and 1.09 south of it. With the record's density of single-night sources (0.19 per 6,425 square arcsec) the 95% area of 49 square arcsec holds about 0.0015 by chance. This prediction was made after all three sources were known.

**(b) Unused images: NO TEST in all three tries.**
- 3a, c4d_191005_012548 i: the predicted place is 9 pixels (2.4 arcsec) off the CCD, as the record says. But 37% of the 95% ellipse is on the CCD. It holds one faint star-like source (S/N 9, i 22.2, chi2 2.3). That source is also there on 2023-06-17 in r (S/N 5.3): a fixed source, not the object. Nothing else above S/N 3.5 that is not a bright star. Part of the ellipse is off the chip, so no test.
- 3b, c4d_190517_072730 z: the place is 51 pixels (13.5 arcsec) off the CCD. Agreed with the record.
- 3c, NOIRLab Source Catalog rows of 2019-05-17, 2019-10-05 and 2019-10-09: the Data Lab service gave connection-pool errors in 26 tries. Not done.

**(c) Positions measured again:** June 1 g: S/N 9.8, width 1.15 of the stars (record: 1.34 in a free fit). June 7 g: S/N 6.4, width 1.02. July 31 r: S/N 19.0, width 0.97. Mine minus record: at most 0.03 arcsec east, 0.06 south. Same place on other nights, July 31: -0.3, 0.1, -0.7 (three images). For June 1 and June 7 my other-night check failed on a program fault (images without a header zero point) and was not repeated.

**(e) TESS against the ground-only orbit:** within 6.3 arcsec, mean 0.7 east, 2.5 north.

**Corrections needed**
1. Status: "linked candidate" fits the evidence better than "confirmed from the ground". The letter of `FOLLOWUP.md` is met (three nights passed a rule written first). But no unused image has been tested, and the fit has no freedom left to fail.
2. Add: probably Candidate-3 of Han et al. 2026 (i, r and all three CCDs agree). "By elements nothing close" is wrong for that table. If it is the same object, Han's three later sectors support the fast, eccentric orbit.
3. Brightness: the record's DECam values are right. With zero points from Gaia DR3 stars (about 200 per image) I get g 23.13 and 23.13 (record 23.06 twice) and r 22.14 (record 22.15), so g - r is 1.0. That is red but inside the rule (0.3 to 1.2). Han gives V 21.9 for Candidate-3; the record's V 22.6 is 0.7 mag fainter. This gap is open and is the main doubt about the identity.
4. "2019-10-05 i: not usable": say that a third of the ellipse was on the chip and held only a fixed source.
5. The June 7 prediction error is 2.0 x 1.3 arcsec in my fit, not 1.3.

## Claim 4: S7 1-4 (783.8, 1741.8), ZTF

**(b) Unused images: PASS, with one change to my stack that I must disclose.** 596 of 621 listed difference images after the record's last day (MJD 59373) came from IRSA. Path: the record's final state vector, moved with my integrator, no free parameter. My own stack; controls at 224 places 8 to 79 arcsec away.

| Season (MJD) | Images used | T (S/N within 1.5 arcsec; E, F 3 arcsec) | Highest of 224 controls | r of the stack | Peak offset E, N (arcsec) |
|---|---|---|---|---|---|
| C 59450-59760 (the deciding one) | 76 | **7.4** | 2.5 | 22.65 | 0.1, -0.8 |
| D 59815-60125 | 64 | 8.4 | 3.0 | 22.47 | -0.6, -0.4 |
| E 60180-60490 | 64 | 9.4 | 3.4 | 22.30 | -0.1, -1.0 |
| F 60545-60860 | 130 | 10.5 | 3.2 | 22.48 | -0.6, -0.9 |
| C to F together | 334 | 17.9 | 3.0 | 22.48 | 0, -1 |

- **Disclosure.** My first run, coded exactly as the rule says, gave T 1.5 in season C. Three images with a false noise value (a "depth" of magnitude 25) carried 98% of the weight. I then added one check: an image is dropped if its measured depth differs from the listed limit by more than 1 mag. That check was made after seeing the first result, so the pass is not strictly by a rule fixed beforehand. Two things that do not depend on the weights were already there in the first run: the median single-image S/N on the path was 0.90, and 83% of the images were positive on the path (63 of 76; chance 3 in a billion).
- The source stays within about 1 arcsec of the record's path until July 2025. The record's error estimate (1.8 x 1.5 arcsec in January 2025) is right.
- Picture: `review_e_ztf.png`.

**(a) Own orbit.** I also stacked the record's own seasons (679 of 692 listed images) and measured the offset of the stack peak in eight seasons from 2018 to 2025 as normal points. Each season shows the source: S/N 7.8, 7.0 (2018-19, two halves), 10.1 (the record's season A), 13.5 (B), then C to F as above; highest control 4.4. My fit to the eight points alone, no TESS: a 47.624 +- 0.009, e 0.0658, i 30.8585, q 44.491, node 267.002, peri 263.59 +- 0.18. Record: 47.613 +- 0.008, 0.0657, 30.857, 44.49, 267.00, 263.7. chi2 is 25 for 16 numbers, so my point errors (0.15 to 0.28 arcsec) are too small; residuals are at most 0.66 arcsec. With the TESS track added and fresh starts at 30, 40 and 55 au, all three runs end at the same orbit (a 47.624, e 0.0658, i 30.8585).

**(c) Other causes at the place.** The path moves 6 deg over seven years, so one fixed star cannot make the signal. No single image carries it: the median image has S/N 0.9. Controls are flat (2.5 to 3.4). I did not look for asteroids image by image; a main-belt asteroid stays on a TNO path for one night at most.

**(e) Same object as the TESS peak?** The TESS track lies within 6.5 arcsec of my ZTF-only orbit at all nine points (mean 1.8 west, 3.9 south), and the rate agrees to 0.36 arcsec/day. Brightness: TESS V 22.5, ZTF r 22.3 to 22.65 in my stacks. Consistent.

**Is the final rule fair after two changes?** Yes, in my judgement, with two remarks.
- The record lists every failed test. Under the first two versions this peak would not have passed (step 1 failed; the first two forward tests failed). Version 3 was written at 12:32 to 12:44 UTC; the first stage file of this peak is dated 12:49. So the rule was fixed before this peak's forward tests were run. It was shaped by the other peak on the CCD (TNO-8), not by this one.
- The gate of step 1 was dropped for a sound reason: injected sources were never found, so it could not pass anything.
- "Control shifts may contain the source": true for season A (orbits spread over 125 arcsec, shifts from 6 arcsec). That makes the controls too high, which can only make a pass harder. So 9.65 against 9.23 is not a fair measure of significance, but it does not create a false pass. With a fixed path and controls at least 8 arcsec away, my stack gives 10.1 against 3.0 in season A and 13.5 against 3.0 in season B. The same holds for the control value 8.3 in season B.
- Remark 1: because of this, "p 0.005" for season A in the table says less than it seems. Season B and the four later seasons carry the claim.
- Remark 2: the blind control (2021 CK46) failed. That limits what a miss means. It does not weaken a pass.

**Corrections needed**
1. "Not checked: ZTF after June 2021": now checked, four seasons, see above.
2. Brightness: my stacks give r 22.3 to 22.65 (g scaled by 0.5 mag), the record r 22.13. Different handling; neither is calibrated on stars by me.
3. Say plainly that season A's control comparison is not a valid p value, and why it still cannot cause a false pass.
4. TESS Sectors 34, 61 and 88 remain the open test. Places from my integrator, geocentre: RA 115.501 Dec +4.162 (JD 2459242), 117.400 +2.707 (2459976), 119.402 +1.225 (2460705).

## Claim 5: S18 1-3 (867.1, 1973.5), ZTF and DECam

**(b) Unused ZTF season: PASS.** Rule pushed at 15:22 UTC, before any list or image. IRSA then gave errors (502, 504, dropped connections) for most requests until about 15:40. For the deciding season G (MJD 59760 to 60060, July 2022 to April 2023) the list came for 32 of 50 six-day windows: 204 images, 197 downloaded. Path: the record's final state vector, my integrator, no free parameter. Same stack as for claim 4, with the quality check fixed beforehand this time.
- 149 usable images (g 52, r 53, i 44). **T = 15.9**, 1 arcsec east of the path; S/N exactly on the path 14.0. Highest of 224 controls: 3.6. r of the stack 22.57 (allowed 21.7 to 22.8; record r 22.20). 87% of the images are positive on the path.
- Seasons H, I, J (2023 to 2025) and my stack of the record's own seasons were not run: no time, and IRSA failed for the first list. So no ZTF normal points, and the second test of my rule was replaced by the DECam fit below.

**(a) Own orbit, without ZTF.** This replaces the second test of my rule, which needed ZTF stacks. I measured the five DECam sources again and fitted them with the TESS track (`s18_fit.py`).
- Three nights of 2018 (four images, 33 days) plus TESS, four fresh starts, all the same: chi2 4.1, a 56.4 +- 16, e 0.40 +- 0.11, i 16.890 +- 0.009, node 304.65 +- 0.22. The record's ZTF orbit (a 54.32, e 0.355, i 16.885, node 304.774) lies inside these errors. The DECam sources and the TESS peak are therefore one object, with no ZTF image involved.
- That fit predicts 2014-08-13 on a line of 744 x 4.6 arcsec. The record's 2014 source lies on it (chi2 0.53; limit 5.99). By my rule it counts as the object.
- Joint fit with the 2014 source: chi2 4.69 (4.10 without it). a 54.328 +- 0.12, e 0.3550 +- 0.0022, i 16.8844, q 35.042 +- 0.04, node 304.776, peri 116.56 +- 0.66. **The record's ZTF orbit has a 54.321, e 0.3548, i 16.8845, q 35.045, node 304.774, peri 116.48.** Two data sets with no image in common give the same orbit. This is the strongest check I have for any of the five claims.

**(c) Positions measured again** (Gaia DR3 tie, 20 to 34 stars): S/N 14.6, 15.6 (2018-10-02 z), 16.8 (2018-11-03 r), 11.2 (2018-11-04 g), 14.0 (2014-08-13 z). Widths 0.85 to 1.06 of the stars. Mine minus record: 0.04 to 0.17 arcsec east, -0.15 to 0.11 north. Other nights at the 2018-11-03 place: at most 1.6 on three images.

**(d) Known?** By place in space on five dates 2019 to 2026 (MPCORB of 23 December 2026 and comets, 13,392 distant orbits): nearest 2011 UR411 (a 62.6, e 0.44, observed 2011 to 2015), 0.68 au and 1.1 deg away in mid-2025 and more than 2.5 au away in 2019: not the same. By elements: (181868) 1999 CG119 = NSC0266 (other perihelion direction, as the record says) and 2026 ER137 (a 57.4, e 0.357, i 16.96, node 299.0, 33-day arc, r 37.0): node 5.8 deg off and never within 2.6 au. Han et al. tables: no row with i near 16.9 and r near 35.4 (TNO-9 is claim 2, Candidate-1 is claim 1). I ran no sb_ident for this object; the record did.

**(e) TESS against the record's ZTF orbit:** within 4.8 arcsec at all nine points.

**Corrections needed**
1. The formal errors are too small, as the record's "Doubts" says. My DECam positions lie 0.36 to 0.56 arcsec east of the ZTF orbit in 2018 and 4.05 east, 1.21 north in 2014. Give the DECam-based errors (a +- 0.12 au, peri +- 0.7 deg) or make the joint fit.
2. The 2014 source: "probable, not certain" can become "fits the orbit" (joint chi2 rises by 0.6).
3. Exposure times: the record adds 45 s for the middle. The exposures are 80, 81, 91, 200 and 138 s long, so the middle is 40 to 100 s after the start. The error is at most 0.05 arcsec; I used the header times.
4. The DECam rule was not written again for this peak (the record says so). With S/N 11 to 17 on three nights within 0.5 arcsec, and the orbit result above, this gap does not change the outcome.

## Errors and limits of my own work
- CPU time was short (survey running, nice 15), so several checks are thin. For a few minutes more than one of my processes ran at once (downloads and one compute job).
- My first DECam magnitudes used the header zero point and were wrong by 0.5 mag in g. With Gaia stars (`calib.py`; colour polynomials written from memory) g and r agree with the record to 0.1 mag. z is not calibrated.
- S/N depends on the noise box: the 2024 pass for claim 1 is 6.0 or 4.75.
- The ZTF quality check was added after the first run (see claim 4).
- The CCD places in later sectors use the repository's `search/known.py` for the TESS pointing. The orbits are mine.
- Worker E's scratch folder `/root/work/fu13` was emptied at 14:23 UTC by someone else while I worked. I rebuilt the exposure list from my notes and from CADC.
- `push.sh` writes "Claude Opus 5.6" as co-author; this review was made by Claude Fable 5.2.

## Not checked
- Any image by another telescope: VST 2018 (claims 1, 2), CFHT, HSC, Pan-STARRS1, SkyMapper.
- DECam exposures that the Legacy viewer does not serve (2017, 2022, 2023, 2025). `astroarchive.noirlab.edu` resets the connection; I did not go around it. Data Lab TAP failed; its image service holds only old raw frames at these places.
- The TESS pixels themselves: S/N values, the star-residue question for the three Sector 13 peaks, and the later sectors (27, 67, 94, 105; 34, 61, 88).
- SkyBoT, MPChecker, MPEC texts, embargoed lists, MPC isolated tracklets (I relied on the records for those). JPL sb_ident for comets. Han et al.'s paper itself: I used only the tables in `LITERATURE.md`.
- Whether TNO-9 and the two candidates have ground positions published elsewhere.
- Resonance of claim 2 (a 39.6 au).
- Claim 5: ZTF after April 2023, the record's own ZTF seasons and tests, its control, DECam magnitudes, sb_ident. 18 of 50 list windows of season G got no answer.
- The update of `s0007_784_1742.md` at commit 9600494 (identity checks for 2025 and 2026): I read that it exists; I did not check its numbers. My own check by place for 2025 and 2026 is in the section on lists above.
