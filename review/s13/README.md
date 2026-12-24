# S13 camera 1 CCD 3, slow peaks p1 (868.5, 1928.2) and p2 (994.7, 1995.3): independent review (session R)

24 December 2026, 13:52 to 14:25 UTC. Private. Nothing was sent or submitted to anyone. Own code throughout (copied from `review/peak3/` and changed; the originals were not edited).

## Verdict
- **p2: confirmed from the ground, and already known.** It is TESS TNO-9 of Han et al. 2026 (arXiv 2611.18452). "No known object found" in `SUMMARY-G.md` must be changed.
- **p1: confirmed from the ground; probably Candidate-1 of the same paper** (a TESS-only candidate there). Not proven. "No known object found" must name this.
- Both ground objects are the TESS peaks (0.07 px and 0.31 px, rates within 0.05 px/day). Not star residue.
- No word "new" or "discovery" is supported for either.

## Test 1: blind measurement
What: from G's records only the image names, filters and places rounded to 2 arcsec. Rules in `rules.txt` (13:52 UTC) before any pixel. Real DECam CCD pixels and masks
from the Legacy Surveys viewer (ls-dr10, ls-dr11), Gaia DR3 from the ESA archive moved to the image date, own 6-parameter tie (148 to 690 stars within 6 arcmin, rms 0.01 to 0.02 arcsec per axis),
fixed-width Gaussian centroid, 80 injections per image, mid-time from the header (OPENSHUT + EXPTIME/2). `measure.py`, `assemble.py`, `my_positions.json`, `stamps.png`.

Result: every reachable image has one star-like source inside 2.5 arcsec (0.4 to 1.7 arcsec from the rounded place).

| Object | Image | Mid UTC (header) | RA | Dec | error (arcsec) | S/N | mag |
|---|---|---|---|---|---|---|---|
| p1 | c4d_180713_035806 g N3 | 2018-07-13 03:58:51.8 | 290.010826 | -38.829493 | 0.028, 0.025 | 25.6 | |
| p1 | c4d_180713_041303 r N3 (50 s) | 2018-07-13 04:13:28.3 | 290.010501 | -38.829527 | 0.023, 0.018 | 29.2 | |
| p1 | c4d_190606_084903 g S6 | 2019-06-06 08:49:49.0 | 293.816401 | -38.594062 | 0.024, 0.023 | 21.7 | g 22.03 +- 0.05 |
| p1 | c4d_191005_015224 i N23 | 2019-10-05 01:53:09.4 | 291.303484 | -38.660066 | 0.033, 0.034 | 15.4 | i 21.58 +- 0.07 |
| p1 | c4d_221009_024630 z S22 | 2022-10-09 02:47:15.1 | 299.402518 | -38.407516 | 0.078, 0.075 | 7.4 | |
| p1 extra | c4d_230617_064551 r S5 | 2023-06-17 06:46:27.2 | 304.483473 | -38.045230 | 0.016, 0.018 | 34.3 | |
| p2 | c4d_190517_073453 z S24 (80 s) | 2019-05-17 07:35:33.1 | 293.504562 | -38.945152 | 0.029, 0.028 | 17.4 | |
| p2 | c4d_190606_084903 g N16 | 2019-06-06 08:49:49.0 | 293.103389 | -39.130237 | 0.022, 0.024 | 23.0 | |
| p2 | c4d_190623_085732 z S19 | 2019-06-23 08:58:17.1 | 292.623274 | -39.261570 | 0.040, 0.031 | 17.7 | |
| p2 | c4d_190820_033640 z N1 (84 s) | 2019-08-20 03:37:22.4 | 290.820467 | -39.366025 | 0.30, 0.30 | 17.4 | |
| p2 | c4d_191005_013804 i N7 | 2019-10-05 01:38:49.3 | 290.295691 | -39.042692 | 0.025, 0.022 | 22.2 | i 21.24 +- 0.05 |
| p2 | c4d_210921_023423 z S29 | 2021-09-21 02:35:08.5 | 296.307839 | -38.330849 | 0.052, 0.056 | 12.4 | |
| p2 | c4d_221009_024232 z N18 | 2022-10-09 02:43:17.7 | 299.120271 | -37.659379 | 0.045, 0.044 | 11.5 | |
| p2 | c4d_240627_082800 z N31 | 2024-06-27 08:28:45.9 | 307.117555 | -36.371254 | 0.076, 0.080 | 7.7 | z 21.17 +- 0.14 |

- Not reached: p1 c4d_190808_010736 i (not in either viewer layer at the place; G used an NSC DR2 catalogue position, so no pixel check of it exists here or in G).
- p2 2019-08-20: the source is 12.2 px from the CCD edge, inside columns 0 to 13 that the data-quality mask flags. It is plain in the pixels (S/N 17).
  Measured with the flag ignored (`measure_edge.py`), 0.30 arcsec added per axis (my guess, written in `rules.txt` at 14:03 before any fit). G's record does not mention the edge.
- Same place on other nights (`empty_check.py`, `empty_more.py`): forced S/N between -2.5 and +2.2 in 32 images of other nights at 12 places (2 or 3 each);
  p1 2018 place 14 images, -1.0 to +1.5; p2 2024 place 5 images, -0.7 to +1.1. All places empty by rule B. (The "listed" counts include neighbouring CCDs that do not hold the place.)
- Motion inside a night: p1 moved 0.92 arcsec west between the two 2018 images 14.6 min apart; my orbit gives the same (residuals +0.03 and -0.02).
- Other peaks in the search radius: p2 2019-05-17 has a second source (smoothed S/N 7.1) at 2.2 arcsec; the brighter one at 0.7 arcsec was taken by the rule.
- Magnitudes only for 4 images: the catalogue service (datalab.noirlab.edu, Legacy Surveys DR10) answered with a connection-pool error for the others. Not retried later.

What follows: both objects are real point sources at the listed places. G's p2 positions agree with mine to 0.05 arcsec, G's p1 to 0.13 arcsec (`compare.md`).

## Test 2: one orbit, and each night left out
`fit_orbit.py`: own n-body (Sun, 8 planets, DE440s), no starting orbit from G or E (starts built from two of my positions). `my_orbit_p1.json`, `my_orbit_p2.json`.

- **p2**: chi2 12.5 for 10 degrees of freedom (p 0.25). a 39.623, e 0.2472, i 16.699, node 16.460, q 29.83, r 30.47 au (heliocentric, JD 2458650.5).
  Largest residual 0.15 arcsec (2021, Dec, 2.7 sigma). Each night left out and predicted from the other seven: misses 0.01 to 0.18 arcsec, except 2024 (0.80 arcsec against a predicted error of 0.40).
  In sigma: at most 1.9, except 2021-09-21 Dec at -2.97 (miss 0.18 arcsec, predicted error 0.02). Inside my 3 sigma line, barely. G's residual on that night is also its largest (0.14).
  The edge night left out: miss 0.00, -0.14 arcsec, so the edge shift is about 0.14 arcsec in Dec; the fit without it has chi2 12.3 / 8.
- **p1**: chi2 2.1 for 4 degrees of freedom (p 0.72). a 52.669, e 0.3616, i 18.530, node 47.358, q 33.63, r 33.90 au.
  Left out: 2019-06-06 miss 0.13 arcsec (predicted error 0.65), 2019-10-05 0.04 (0.56), 2022 0.02 (23), 2018 1.5 (9; three nights left, no freedom). All pass, but the 2018 and 2022 tests are weak because the errors are large.
  **Extra test** (rule and place written 14:15 before the pixels): 2023-06-17 r, predicted to 0.18 x 0.07 arcsec, found at +0.08, -0.12 arcsec, S/N 34. Pass. This is the strong one for p1. The same place in two z images of other nights (2017, 2021): forced S/N -1.1 and +1.4.

What follows: no wrong link. Unrelated sources would not fit to 0.1 arcsec over 5 years.

## Test 3: is it the TESS peak?
`tess_check.py`, `tess_check.json`. Ground-only orbit, seen from TESS (Horizons vectors of -95), SPOC WCS with SIP of the frames nearest BTJD 1655.45, 1668.93, 1682.35
(mid: `tess2019185095930-s0013-1-3-0146-s_ffic.fits`, BARYCORR 0.00568 d), full-frame column = x + 44.

| | predicted x, y at tref | peak x, y | distance (px) | mean rate over the sector (px/day) | peak rate | rate difference |
|---|---|---|---|---|---|---|
| p1 | 868.52, 1928.29 | 868.50, 1928.23 | 0.07 | 4.017, +0.170 | 4.062, +0.152 | -0.044, +0.018 |
| p2 | 994.78, 1995.60 | 994.70, 1995.30 | 0.31 | 4.442, +0.002 | 4.484, -0.031 | -0.042, +0.033 |

Both pass (1 px, 0.3 px/day). The speed at tref itself is 0.28 and 0.31 px/day higher in x than the peak's vx, because the track speeds up through the sector; the
peak's rate is a mean rate (PROTOCOL "refinement at constant mean velocity"), so the mean is the fair comparison. If the instantaneous rate were meant, p2 would miss the 0.3 line by 0.01.
What follows: the ground objects are the TESS peaks. The orbit uses no TESS data, so star residue cannot produce this agreement. The frame time convention (0.004 d) is worth 0.02 px.
A mistake of my own, found and fixed: Horizons returns a time list sorted; my first run mixed the rows (place 6 px off, rate absurd). Rows are now matched by their printed JD.

## Test 4: known objects
- **JPL sb_ident** (`known.py`, `jpl_ident.json`), observer W84, box of 2 arcmin half-width, asteroids and comets, asked 14:11 to 14:20 UTC on 24 December 2026, at my places of
  p1 2018-07-13, 2019-06-06, 2022-10-09 and p2 2019-05-17, 2019-10-05, 2024-06-27. Result: nothing for p1. For p2 one asteroid on 2019-10-05: 2021 CN8, 132 arcsec away, V 24.0,
  moving about 30 arcsec per hour. Not the object. **This search cannot see TNO-9**: Han et al.'s objects are not in JPL's list at these places.
- **GCT list** (540 rows, local copy of 13:12 UTC, `gct_check.json`), by orbit pole only: nearest to p1 are GCT0305 = 2026 DX87 (0.59 deg; a 41.8, e 0.10) and GCT0436 (1.15 deg; a 40.5, e 0.01);
  nearest to p2 is GCT0604 (1.67 deg; a 39.39, e 0.209, i 18.31, H 8.6). None fits. Worker E's tool had flagged GCT0436 for p2 ("REPORTED", 14.6 px); G's p2 record does not name it, though the orbit rules it out (i 18.5 against 16.7, r 40 against 30.5).
- **Han et al. 2026** (`han_check.py`, `han_check.json`; paper numbers from `LITERATURE.md` Tables 1 to 3 and `NOTE-FOR-G.md`; I did not open the paper itself). My ground-only orbits carried to JD 2460000.5, barycentric:

| | a | e | i | q | distance from the Sun | CCD at the paper's sectors |
|---|---|---|---|---|---|---|
| p2, mine | 39.219 +- 0.001 | 0.2399 | 16.703 | 29.81 | 31.00 (July 2023), 31.31 (July 2025) | on camera 1 CCD 3 in S67 (x 1273, y 1692) and S94 (x 126, y 1701) |
| TNO-9 | 39.22(7) | 0.2394(27) | 16.702(3) | 29.83(5) | 31.2 | S67 1-3, S94 1-3; V 21.7 (G: V about 21.7) |
| p1, mine | 51.985 +- 0.002 | 0.3533 | 18.547 | 33.62 | 34.59 (July 2025), 34.74 (June 2026) | on camera 1 CCD 3 in S94 (x 285, y 1997) and S105 (x 670, y 1890) |
| Candidate-1 | 64 (+53 -14) | 0.54 +- 0.22 | 18.6 | 29 +- 4 | 34.6 | S94 1-3, S105 1-3; V 21.9 |

  **p2 = TNO-9: same object, already published by others.** Four elements agree inside the paper's errors (i to 0.001 deg), the distance agrees, and my orbit puts it on the named CCD in both of the paper's sectors.
  **p1 and Candidate-1: probably the same.** Inclination (0.05 deg), distance (0.0 to 0.1 au) and the CCD in both sectors agree; a, e, q agree within the paper's wide errors (0.9, 0.8, 1.2 sigma).
  Not proven: the paper prints no positions, and its S94/S105 track was not measured by me. Candidate-7 (i 15.5, r 31.3, same CCDs) is not p1 or p2.
  p3 and Candidate-3 were not part of my task; not tested.
- G's lists (MPC Distant.txt, SkyDex, Giorgi, isolated tracklets) were not rerun by me.

## Test 5: wording. Mistakes, with file and line (branch `origin/fable-followup-2` at 38dbe89 unless said)
1. `SUMMARY-G.md` line 9 (p2): "confirmed from the ground; no known object found". Wrong now: p2 is TNO-9 of Han et al. 2026. Should read "confirmed from the ground; already known (TESS TNO-9, Han et al. 2026)".
   The same in `results/followup/s0013_1_3_995_1995.md` line 62 ("No match in any list") and its title. `NOTE-FOR-G.md` on the same branch says so since about 14:00; the summary of 14:13 does not.
2. `SUMMARY-G.md` line 8 and `results/followup/s0013_1_3_869_1928.md` lines 1 and 5 (p1): "no known object found". Should add "probably Candidate-1 of Han et al. 2026 (TESS only there); not proven".
3. Both known-object tables (`..._869_1928.md` from line 30, `..._995_1995.md` from line 61) list what was searched, which is right, but leave out Han et al. 2026, although `FOLLOWUP.md` line 24 warns about that paper and `LITERATURE.md` line 74 holds its table. That list was the one that mattered.
4. `results/followup/s0013_1_3_869_1928.md` line 23: "the viewer's headers hold no time". They do (OPENSHUT, DATE-OBS, EXPTIME in the primary header). The assumed 90 s is wrong for c4d_180713_041303 (50 s): G's middle is 19.7 s late, 0.02 arcsec. Same assumption in `s0013_1_3_rules_G.txt` line 20. Small, no effect on the verdict.
5. `results/followup/s0013_1_3_869_1928.md` line 23: positions not tied to Gaia (said by G). Mine differ by up to 0.13 arcsec. The orbit is the same within 0.005 au in a.
6. `results/followup/s0013_1_3_995_1995.md` line 5 says "Whether it is already known was not checked here", line 62 says it was checked. One of them should go.
7. `results/followup/s0013_1_3_995_1995.md` line 10: chi2 1.21 for 16 numbers with 0.2 arcsec assumed does not test the errors (G says so). With measured errors of 0.02 to 0.08 arcsec my chi2 is 12.5 for 10: the orbit holds.
8. `results/followup/s0013_1_3_995_1995.md`, row 2019-08-20: no word that the source sits 12 px from the CCD edge in masked columns.
9. `s0013_1_3_rules_G.txt` lines 8, 17, 20: for p1, G's own rule (b) asks for places from a 2019-only orbit written before the pixels of other years. G measured 2022 first and predicted 2018 from 2019 + 2022. The blind 2022 test is E's. Said in G's text, but the verdict line does not say that it leans on E's test.
10. Worker E, `s0013_s0011_rules_e.txt` (branch `origin/survey-e`) lines 52 to 53 and 66: two tested places (p2 2019-05-17; p2 2021-09-21) were not in the pushed file before their results.
11. The task text says "five images" for p1; G's table has six rows, one of them a catalogue position (NSC DR2), five measured in pixels.
No "new", "first" or "discovery" was found in the two records or in the two summary lines.
Rules before results, and no silent rule change: see `compare.md`, last section.

## Not checked
- The Han et al. paper itself (numbers taken from this repository's notes). Their TESS track of Candidate-1 in S94 and S105: not measured; that would settle p1.
- G's claim of a second TESS sector (S27 1-4, 0.07 and 0.33 px), added to `SUMMARY-G.md` at 14:13: not tested.
- p1 2019-08-08 i (NSC position) and E's 2019-06-03 g image: not measured. p3: nothing.
- Magnitudes for 10 of 14 images; colours; the size of the edge distortion in the 2019-08-20 image (0.30 arcsec is a guess; the fit suggests 0.14).
- Colour terms and refraction beyond one assumed colour (BP-RP 1.25); trailing (at most 0.09 arcsec in 90 s).
- Other-night emptiness in 2 to 14 images per place, not in all listed ones.
- MPC lists, SkyDex positions, Giorgi table, isolated tracklets: G's results were read, not redone. sb_ident with a 2 arcmin box only.
- A second telescope. All images are DECam from one server.

## Files
`rules.txt`, `find_exposures.py`, `fetch.py`, `measure.py`, `measure_edge.py`, `empty_check.py`, `empty_more.py`, `assemble.py`, `my_positions.json`, `stamps.png`, `orbit.py`, `fit_orbit.py`,
`my_orbit_p1.json`, `my_orbit_p2.json`, `tess_check.py`, `tess_check.json`, `known.py`, `jpl_ident.json`, `gct_check.json`, `han_check.py`, `han_check.json`, `predict_extra.py`, `compare.py`, `compare.json`, `compare.md`.
Downloads are under `/home/user/work-r/s13/` (not in the repository).

---

# Addition, 15:32 to 15:57 UTC: p3 (1527.8, 1959.3), and the word for p1 = Candidate-1

Full record: `p3/README.md`. Short form:

- **p3: confirmed from the ground; very probably Candidate-3 of Han et al. 2026.** Not unknown.
- Blind measurement (`p3/rules.txt`, 15:33 UTC, before any pixel): all six images of G's list on five nights (2019-06-01 g, 06-07 g, 07-31 r, 2022-06-29 g, 2022-10-09 z twice) hold one star-like source inside 2.5 arcsec, S/N 7.1 to 21.2, errors 0.03 to 0.12 arcsec. Same places empty on other nights (25 images, forced S/N -5.0 to +1.5). Mine minus G at most 0.10 arcsec; times to 0.4 s.
- Orbit from my six positions alone: chi2 8.4 for 6 (p 0.21); a 193.75, e 0.8630, i 21.222, q 26.535, r 27.63 au. Each night left out: all inside 3 sigma; the two 2022 nights miss by 1.5 to 1.7 arcsec along the track (2.7 sigma) when predicted from the rest.
- TESS Sector 13: 0.21 px from the peak; mean rate difference -0.019, 0.000 px/day. Pass.
- JPL sb_ident (W84, 2 arcmin, 2019-06-01, 2019-07-31, 2022-10-09; asked 15:42 to 15:46 UTC): nothing.
- Against Candidate-3 (barycentric, JD 2460000.5): mine a 182.3, e 0.8545, i 21.245, q 26.512; paper 173 +- 23, 0.846 +- 0.019, 21.2, 26.52 +- 0.08; distance 26.5 to 26.7 against 26.6; on S67 1-2, S95 1-1 and S105 1-2 as the paper names.
- Added check, not blind: 2022-09-10 z (c4d_220910_044242) shows the object at S/N 5.9, 0.08 and -0.15 arcsec from my prediction. G reports S/N about 2 there and calls it mild tension (`s0013_1_3_1528_1959.md` line 38). Not reproduced.
- **p1 = Candidate-1: "very probably" is the fair word.** G's TESS test (sum along the ground orbit's track in S94 1-3 and S105 1-3; rule pushed 14:37, result 14:59) shows that our object is there at the paper's brightness. It could hardly have failed for a real object with a good orbit, and it cannot show that the paper's detection is at the same place, because the paper prints no positions. The identity rests on inclination, distance, sector, CCD and flux. "Is" should stand only with that said in the same sentence. Same for p3.
- Mistakes with file and line: `p3/README.md`, Test 5.
