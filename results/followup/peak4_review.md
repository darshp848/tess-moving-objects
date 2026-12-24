# Independent review of peak 4

Reviewer: separate agent, own code in `/home/user/review4/`. 24 December 2026. Nothing was submitted or sent to anyone. Aim: show that the object is not real, or is already known.

## Predictions and pass rules, written before looking at pixels (12:05 UTC, 24 December 2026)

At this time I had my own ephemeris and an image list in progress (names, dates, listed depth). I had opened one cutout (2019-12-11 r, in their list) to read its header, world coordinates and noise level. I had not looked at any pixel at the predicted places, and at no stack.

Orbit under test: the state vector in `peak4_orbit.json`, not refitted. My ephemeris: Sun and 8 planet systems from DE440, light time, seen from Palomar (`eph.py`). Predicted places (Palomar, astrometric): 2019-12-11.0 UTC RA 76.56015, Dec +39.75768; 2021-12-01 08:00 UTC 81.65436, +39.77065; 2024-12-01 08:00 UTC 88.87274, +39.39452; 2026-12-25.0 92.94961, +38.93387. Motion up to 3.3"/h.

Images: all ZTF difference images listed by IRSA that hold the predicted place at least 72" from an edge, 2018 to 2026, listed depth 19.5 or deeper, cutouts of 240". I split them into "theirs" (the 497 names in `peak4_orbit.json`) and "not theirs" (all others, including any epoch after December 2024).

Measurement: per image, a Gaussian matched filter with the listed seeing, noise from the robust scatter of the cutout, flux scaled with MAGZP. Stack: inverse-variance weighted mean flux over its error. Cuts made without looking at the target place: non-finite pixels in the 15" box, noise zero or more than 3 times the value expected from the listed depth, cutout not returned.

Expected: r 22.33, g 22.93 (their values). Expected S/N for any subset is computed from these two fluxes and my noise values before the stack is made.

- **T1 (all images, exact orbit, no freedom).** Pass: S/N >= 10 at the predicted place, the highest pixel of the stack map within 1.0" of it, and none of 400 rigid shifts (15" to 100") as high. Fail: S/N < 5.
- **T2 (images not in their list).** Pass: S/N at the exact place at least 0.6 of the expected value and above every one of 400 shifted places. Fail: expected S/N >= 6 and measured < 2.5. Otherwise no decision.
- **T3 (fixed source).** In each image I also measure the sky place where the object was one day before and one day after. A star residue would stay there; a moving object would not. Pass: both stacks below S/N 3.5.
- **T4 (spread).** Pass: S/N without the ten strongest images at least 0.8 of the full value; g and r each >= 5; every season with expected S/N >= 6 shows >= 3; the scatter of single-image fluxes about the mean has reduced chi-square 0.7 to 1.4.
- **T5 (shape).** Pass: stack width within 30% of the weighted mean seeing, centre within 0.7" of the prediction.
- **T6 (other split).** Fit six orbit corrections on odd seasons only (2018-19, 2020-21, 2022-23, 2024-25) by maximising the stack S/N; predict the even seasons with no freedom. Pass: S/N >= 5 at the exact predicted place and above all 200 shifted places. The same fit is repeated at 100 shifted places to measure how much the fitting freedom alone raises the S/N.

## Results (written 12:32 UTC, after the tests)

Note on T1 and T2: I used all 30,720 places of the control map instead of 400 shifts. T5: I compared the width with the seeing times 1.41, which is what a matched-filter map of a point source should show. T6: 40 fitted control places per split (200 in all), not 100 for one split.

I could not show that the object is not real, and I did not find it in any list I could read. Code, logs and a picture are in `/home/user/review4/` (`eph.py`, `mklist.py`, `dl.py`, `load.py`, `stack.py`, `fit.py`, `known.py`, `mpc.py`, `last.py`, `stack.log`, `fit.log`, `known.log`, `review4_stack.png`).

### 1. Ephemeris and times
- My n-body ephemeris gives geocentric 2019-12-11.0 RA 76.56008, Dec +39.75773 and 2026-12-25.0 RA 92.94954, Dec +38.93392. Both agree with peak4.md to its last digit (under 0.2"). My elements from the state vector: a 39.1917, e 0.10335, i 16.8022, node 335.624, peri 122.952, r 35.339. Same as theirs.
- Palomar against the geocentre: up to 0.25". It must be used, and I used it.
- ZTF `obsjd` is the start of the exposure (it equals SHUTOPEN to 1 s in the header I read). Their code adds half the exposure. That is right. The motion is at most 3.3"/h, so 15 s is 0.014" (0.014 pixel). Time conventions cannot make or break this signal.

### 2. My own images and stack
- IRSA lists 1,529 ZTF images with the predicted place on the chip, August 2018 to September 2026. 1,258 have a listed depth of 19.5 or more. I asked for 774 g and r cutouts in this order: after 2024 first, then alternating "not theirs" and "theirs" by depth. The server was slow (about 0.6 images per second), so I stopped there. 5 have no difference image (404). 769 loaded. Dropped before stacking: 65 (27 with partial cover, 52 with noise far from the listed depth, 14 of them both). 704 used, on 371 nights. i-band was left out.
- One step was added after the first trial stack of 159 images: places above 7 sigma in a single image (bright star residues), grown by 3", are left out everywhere. Without it the stack was ruined by a few residues of thousands of sigma. The cut does not know where the target is. It removes 6.7% of the area, and the target place in 34 images.
- Noise check: the control places have a scatter of 1.00 to 1.05 in every subset. Single-image fluxes scatter about the mean with reduced chi-square 1.03 (g) and 1.09 (r). So weights and noise are right in my stack.

| Test | Result | Verdict |
|---|---|---|
| T1 all 704 images, their orbit, nothing fitted | S/N 33.0 at the exact place. Highest pixel 0.25" away. 30,720 shifted places (15" to 100"): highest 5.4, none as high | pass |
| T2 383 images not in their list | S/N 21.4, expected 25.7 (0.83). Controls reach 5.0 | pass |
| T2 104 images after 31 December 2024 (61 nights, to September 2026; no fit of theirs used them) | S/N 11.0, expected 14.7 (0.75). Controls reach 4.4 | pass |
| Their own 321 images, my code | S/N 25.1 | agrees |
| Each image at its own random place, 400 runs | highest 4.1 | - |
| T3 sky place of the object one day before / after (672 / 665 images, 57" away) | S/N +1.0 / +2.1. Two days: +0.6 / 0.0. Half a day: +0.6 / -0.1 | pass: nothing stays behind, so it is not a fixed source |
| T4 spread | Without the ten strongest images 31.3 of 33.0. Without the five strongest nights 31.3. Ten heaviest images hold 5% of the weight. 85% of images positive. Highest single image 5.2. g 16.8, r 28.4. Halves 23.8 and 22.9 | pass |
| T4 seasons 2018-19 to 2025-26 | 17.2, 11.2, 11.8, 6.4, 13.9, 10.6, 11.0, 7.3 (expected 21.4, 12.6, 14.7, 8.4, 15.9, 12.1, 12.7, 11.8). September 2026, 7 images: 4.1 | pass |
| T5 shape | Centre 0.08" W, 0.06" S. Width 3.25" against 2.69" expected for a point source after the matched filter (21% wider; E 3.35", N 3.16") | pass, a little wide |

- The extra width and the low flux in 2025-26 (0.62 of the claim, highest pixel 0.5" W) fit an ephemeris that starts to drift by a few tenths of an arcsecond after the fitted span.
- **Brightness differs.** My fluxes are 0.82 of theirs in both filters: r 22.61 +- 0.04, g 23.19 +- 0.07 (ZTF zero points, no colour term). Theirs: 22.33 and 22.93. My Gaussian filter may lose some flux in the wings, or their value is biased up because it is taken at the place of highest S/N. Not resolved. V is between 22.6 and 22.9.

### 3. Fitting freedom and the prediction test
- My fit: six orbit corrections (linear around their orbit, each pattern up to +-4" rms), 20,000 random starts, their orbit not used as a start.
- At 200 empty places the same six-number fit raises the S/N from about 1 to a median of 4.6 to 5.2, highest 6.2 to 6.7. So fitting freedom is worth about S/N 5 to 7, not 20. On the real track the fit gains 0.1 to 0.6.

| Fitted on | S/N | Predicted, exact place, no freedom | S/N | 200 shifted places, highest | Orbit shift on predicted images |
|---|---|---|---|---|---|
| odd seasons, 456 images | 27.3 | even seasons, 248 | 17.3 | 2.8 | 0.30" rms |
| even seasons, 248 | 17.9 | odd seasons, 456 | 26.7 | 3.7 | 0.31" |
| to March 2021, 356 (their split) | 23.2 | later, 348 | 15.5 | 3.0 | 1.38" rms, 2.6" max |
| all to 2024, 600 | 30.4 | after 2024, 104 | 11.1 | 2.3 | 0.30" |
| not theirs to 2024, 279 | 17.8 | theirs, 321 | 24.4 | 3.5 | 0.19" |

- T6 passes both ways.
- Is their split clean? Their logs show that all cutouts were downloaded at once, but I found no stack of the later images before the prediction run. Season C of their own rule (days 560 to 930) has no reported result. Their headline S/N 17.0 is the best value within 1.5" of the predicted path. At the exact predicted place their log (`zorb.log`) gives 11.4. The controls got the same 1.5" freedom, so the test is fair. Their fit also carried a prior from TESS that includes Sector 73 (December 2023). So "predicted up to 3.8 years ahead" was partly an interpolation.
- The cleanest test is mine above: their final orbit, with nothing refitted, on 104 images taken after its last fitted image. S/N 11.0.

### 4. Known object?
All by position or elements. Nothing was submitted.
- **JPL Small-Body Identification** (site I41, box +-0.25 deg, two-pass): 2019-12-11, 2021-12-01, 2024-12-01, 2026-12-20. 9, 3, 3 and 9 objects in the box. The nearest are 253", 418", 159" and 350" away, against an ephemeris good to under 1". No match. I did not look up the orbit classes of these objects.
- **MPC orbit files** on the cloud machine (10,382 distant orbits plus 9,405 MPCORB orbits with a > 25 au), my own two-body code. Nearest on the four dates: 2019 BX15 at 0.93 deg (a 41.7, r 43 au), 2010 WD81 at 0.93 deg in 2021 (r 56 au, Han's TNO-2, on the same TESS chips), 2004 VV130 at 3.3 deg, 2024 PE10 at 0.41 deg (a 13.9, H 19.5). None is this object. On the date of each orbit's last observation, peak 4 was never closer than 3.9 deg to it (19,785 orbits). So it is not a lost short-arc object in these files.
- **By elements** (a 38 to 40.5, i 15 to 18.5, node within 40 deg): 15 orbits. The nearest are 1997 QJ4 (e 0.231, perihelion direction 29 deg away), 2026 HE20 (a 39.9, e 0.112, i 15.95, node 6 deg away, perihelion direction 76 deg away) and 2015 FZ563 (a 38.2, e 0.107, i 16.6, but H 9.35 and perihelion direction 97 deg away). No match. I did not single out 2026 GX25; it is not in my window.
- **Pluto:** 144 to 147 deg away. Node 110 against 336. Not Pluto or a satellite.
- **Han et al. 2026.** TNO-9 (a 39.22, i 16.70) was seen in Sectors 67 and 94 with camera 1. At those times peak 4 was 29 and 27 deg from the Sun (RA 86 to 90, Dec +39). TESS camera 1 looks near the anti-Sun point. So TNO-9 was on the other side of the sky. Not the same. The same holds for Candidate-1 (i 18.6, r 34.6 au, Sectors 94 and 105; peak 4 was 27 and 43 deg from the Sun). Sector dates for 67, 94 and 105 are from memory, good to about two weeks. Han publishes no positions, so this is the only test possible.
- **GCT list** (509 orbits, read again from the SkyDex repository): nearest in plane is GCT0301 (a 39.5, e 0.259, i 16.80, node 314, peri 306). Different orbit. GCT0018 (a 38.7, i 16.71) has its node 53 deg away. No match.
- **SkyDex isolated-tracklet links** (186 rows): S254 has i 18.0, node 343.8 and dates 2019-12-04 to 2020-01-03. I looked up its two tracklets in the MPC isolated-tracklet file: RA 169.4, Dec +3.3, magnitude 24. That is 100 deg from peak 4. No match.
- **Giorgi, Zenodo 25157200** `Table_S1_catalogue.csv` (2,230 rows, 2,201 with elements): 23 orbits with a similar plane, none with a similar a, e and perihelion. Their listed places in 2015 to 2017 are at Dec -31 to +31, none near RA 68 to 72, Dec +39 to +40, where peak 4 was then. No match.
- **Not possible:** SkyBoT answered "403, your IP address is blocked" from this machine (host `vo.imcce.fr`; I did not go around it). MPChecker refuses requests that do not come from its own form; I sent one read request and stopped.

### 5. Verdict
- **The object is real.** A point-like source moves along the published orbit in ZTF difference images on 371 nights over 8 years. It is in images their fit never used, at the exact predicted place, at S/N 21 (383 images) and S/N 11 (104 images after 2024).
- **Wording.** "Confirmed from the ground" fits the rule they wrote down first (stacks by season, then one orbit). It does not fit the stricter wording of FOLLOWUP.md (two nights that each pass): no single night or image shows the object (highest single image 5.2 in my data, 5.8 in theirs). I would write: "confirmed from the ground by stacked ZTF images; no single-night position". It rests on one telescope and one kind of image.
- **Not known** to JPL, the MPC files on this machine, the GCT, SkyDex-link and Giorgi lists, as read on 24 December 2026. That does not show that nobody has found it.

### Sentences in peak4.md to change
1. "No independent review has been done yet." Now done.
2. "summed S/N 29": fine (I get 25.1 on 321 of their images and 33.0 on 704).
3. "they show the source (S/N 17 ...)": say that 17.0 is the best within 1.5" and that the exact predicted place gives 11.4. Say that the fit had a TESS prior that includes Sector 73.
4. "g 22.93, r 22.33, V about 22.6, H about 7.1": I get g 23.19, r 22.61. Give a range: V 22.6 to 22.9, H 7.1 to 7.4.
5. "a 39.19 +- 0.01" in the text against 0.0029 in the JSON. The formal errors are too small to trust: after 2024 the source sits 0.25" to 0.5" west of the prediction. The 2026-12-25 error of 0.5" x 0.2" is untested (7 images in September 2026).
6. "Not checked: SkyBoT, JPL identification by position": JPL is now checked. SkyBoT is blocked and belongs in `STATUS.md`.
7. Han TNO-9: add the position argument above. Different e and r alone are weak for a two-sector orbit.
8. The rule named season C. Its result is missing. Say whether it was run.

### Not checked by me
- The three TESS tracks and the forced Sector 59 sum. I took them as given.
- A second telescope. None has the place (their archive search; not repeated).
- About 490 listed images that I did not fetch, and all i-band images.
- Orbits far from theirs. My fit only searched within a few arcseconds of it.
- Motion inside a night as a separate test. Why my flux is 18% below theirs.
- Resonance with Neptune. SkyBoT, MPChecker, MPEC texts, embargoed lists (Yu, Ajmera), Walton's `candidates.csv`, Sharma's list, the other Zenodo records in LITERATURE.md section 4, Gaia DR4.
