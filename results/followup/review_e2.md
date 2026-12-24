# Independent review 2 of two ground follow-up claims of worker E

Reviewer: separate agent. I wrote none of the work under review. 24 December 2026, 18:16 to 19:15 UTC. Private. Nothing was sent to anyone.
My rules, pushed at 18:19 UTC before I read any pixel of the test images: `review_e2_rules.txt` (commit cbc9a07). My code: `code_review_e2/` (orbit and pixel code of review 1, `code_review_e/`, with one fault corrected; nothing of worker E's code).
Aim: to show that a claim is wrong, or that the object is already known.

## Verdicts (final, 18:55 UTC; first version pushed 18:41)

| # | Record | Verdict | Main reason |
|---|---|---|---|
| 1 | `s0009_313_693.md` | **stands with changes** | I could not break it. Three tests of my own passed, each with the place pushed first: 26 January 2019 z (S/N 11.7, 0.17 arcsec from my place), a moving pair in the two r exposures of 12 March 2018 (S/N 16.7 and 21.7), and 1 February 2020 g (S/N 26, 0.04 arcsec across the predicted line). Eight positions on six nights over 23 months fit one orbit. The record needs the corrections below. |
| 2 | `s0006_548_1259.md` | **stands with changes** | The source is there in four ZTF seasons the record did not use (S/N 5.8, 5.4, 8.1, 7.3; controls at most 3.7). The record's orbit is wrong by more than its stated errors: the source drifts east of its path, 1 arcsec in 2021-22 and 6 to 8 arcsec in 2023-25. My refit predicted the last two seasons. The elements and the 2026 place must be replaced. |

Rules: T1 to T4 pushed 18:19 (cbc9a07), T5 18:42 (b39bd494), T6 18:45 (bf16226c), each before the images it covers were read.

## Claim 1: S9 1-1 fast (313.4, 692.8)

**(a) Own orbit of the record's positions.** Four DECam positions and the TESS track (10 arcsec per point): chi2 3.20 for 26 numbers, r 25.12, i 107.55, node 349.79, q 19.1, e 0.95, 32% of draws unbound. The same as the record.
- Leave one night out, each time with TESS: 16 February lies 0.9 W, 1.3 S of the predicted place (ellipse 2.4 x 2.1 arcsec, p 0.79). 28 January: 0.03 W, 0.18 S (0.17 x 0.16, p 0.73). 29 January: 0.03 E, 0.02 and 0.31 N (0.16 x 0.15, p 0.99 and 0.46).
- The four DECam positions alone (19 days) predict the TESS track 12 to 38 days later: first point 8 E, 6 N arcsec (ellipse 5.5 x 4.0), last point 20 E, 19 N (31 x 18). A TESS pixel is 21 arcsec.

**(b) Positions measured again from pixels** (my centroid, Gaia DR3 tie, noise from a box of 240 px).

| Exposure | My RA | My Dec | S/N | Width / stars | Mine minus record (E, N arcsec) | Other nights, highest S/N within 2 arcsec |
|---|---|---|---|---|---|---|
| c4d_190128_035636 r | 154.56198 | -16.49431 | 17.7 | 0.95 | 0.01, 0.11 | 3.4 (5 images) |
| c4d_190129_024956 r | 154.52100 | -16.49745 | 18.1 | 0.97 | -0.09, 0.18 | 2.5 (4) |
| c4d_190129_025055 r | 154.52097 | -16.49743 | 15.7 | 1.05 | -0.11, -0.05 | 2.5 (5) |
| c4d_190216_023302 i | 153.70530 | -16.49081 | 12.7 | 1.06 | 0.02, -0.06 | 2.8 (5) |

All four are there, star-like and absent on other nights. No fixed star. The two exposures of 29 January are 59 s apart; the orbit moves 0.1 arcsec in that time, so they cannot show motion. The March 2018 pair below does.

**(c) Unused images, rules first.**
- **T1, 26 January 2019 z (113 s): PASS.** Predicted 154.63942 -16.48725, error 0.21 x 0.16 arcsec. Found: S/N 11.7 at 154.63947 -16.48724, 0.16 E and 0.05 N of the place, width 1.10 of the stars, z 21.9 (header zero point, rough; depth 22.8). Other nights at that place: at most 2.4 on five images. Not blind: the record had seen a weak peak here. Its value of 4.7 came from the void run; the source has S/N 11.7. This is a fourth night in 2019.
- **T2, 23 February 2019 z: NO TEST.** In the two exposures the viewer serves, the predicted place falls off the CCD (32 px beyond the top edge of decam-826554-S30, 4 px beyond the side of decam-826578-S4).
- **T3, 12 March 2018, two r exposures 23.8 min apart: PASS.** Region 2.45 sigma of 213 x 53 arcsec; 68% of it is on unmasked pixels in both exposures. 631 peaks of S/N 5 or more lie in the region in the first exposure. Exactly one pair moves as predicted (2.50 W, 0.62 N) with nothing at the other place:
  - first r (c4d_180312_060456, decam-729409-S13): 155.10437 -13.68709, S/N 16.7, width 1.09;
  - second r (c4d_180312_062843, decam-729421-S1): 155.10368 -13.68705, S/N 21.7, width 1.04, r 22.24 (header zero point; depth 23.85).
  - Measured shift 2.41 W, 0.14 N arcsec in 23.8 min (6.1 arcsec per hour). Each image shows nothing at the other's place (0.6 and 0.7). So it moves inside the night, at the rate of a body near 25 au. A main-belt asteroid moves several times faster there.
  - The g exposures two minutes before each r exposure show it at the same places: S/N 12.3 and 12.4, g 22.8 (second; the first g fit is poor, width 2.6).
  - Other nights at both places: at most 1.8 on five images each.
  - The pair lies 126 E, 22 S arcsec from the place predicted by the 2019 positions and TESS (ellipse 155 x 43, p 0.67).
  - Controls: the same search with the shift reversed gives one weak pair (S/N 5.1 and 6.8, one place off the CCD); turned by 90 degrees either way: none. So a chance pair at S/N 5 to 7 is possible; one at 16 and 22 that also fits the orbit is not expected.
  - By my rule the last clause is the joint orbit: it fits (next item).

**(d) Orbit of my own first seven positions (five nights, 12 March 2018 to 16 February 2019).** DECam alone: chi2 5.78 for 14 numbers (p 0.67, 0.15 arcsec per position). With TESS: 9.44 for 32 numbers.

| a (au) | e | q (au) | i (deg) | node (deg) | peri (deg) | r (au), 17 Feb 2019 |
|---|---|---|---|---|---|---|
| 258 +- 20 | 0.921 +- 0.006 | 20.12 +- 0.06 | 108.226 +- 0.002 | 350.132 +- 0.001 | 260.6 +- 0.2 | 25.226 +- 0.001 |

Heliocentric, ecliptic J2000, epoch JD 2458530.5, formal errors. All draws are bound. This orbit is replaced by the eight-position orbit in (d2). The record's ranges (i 106.0 to 108.5, q 18.1 to 21.6, e 0.70 to 0.995) hold this orbit; its statement "36% unbound" no longer applies.
- **TESS path:** the track lies within 6 arcsec east-west and 12 arcsec north-south of the DECam-only orbit at all nine points (orbit error there 0.4 arcsec). The largest offset is the last point (12 N). Agreed.
- **Brightness:** r 22.15 to 22.39 on four images and g 22.8 give V about 22.4 to 22.5. TESS gave V 22.2 to 22.6. Agreed. Header zero points; review 1 found them wrong by up to 0.5 mag in g, so this is rough.

**(d2) T6, 1 February 2020 g (90 s), a year after the last position: PASS.** Rule and place pushed first, from the seven-position orbit: 151.72527 -19.26025, 1 sigma 7.1 x 0.4 arcsec. Found: S/N 26.4 at 151.72482 -19.26094, 2.75 arcsec along the long axis and 0.04 arcsec across it, width 0.96 of the stars, g 22.55 (header zero point; depth 24.4). Four images of other nights (2017, g and z): at most 1.3 there. 14 of 50 shifted ellipses hold some source of S/N 5 or more, so a source in the ellipse alone proves little; one that is absent on other nights and sits 0.04 arcsec from a line known to 0.4 arcsec does.
- **Orbit of eight positions, six nights, 12 March 2018 to 1 February 2020:** DECam alone chi2 5.97 for 16 numbers (p 0.82). a 264.2 +- 0.9, e 0.9239 +- 0.0003, q 20.093 +- 0.002, i 108.2259 +- 0.0006, node 350.1316 +- 0.0003, peri 260.691 +- 0.009, r 25.2254 (17 Feb 2019). Formal errors. Barycentric ICRF state at JD 2458530.5 TDB (au, au/day): -21.76943788, 10.84984044, -6.697338412, 0.003822753251, 0.001331989852, -0.002427195722.
- TESS track against this orbit: unchanged, within 6 arcsec east-west and 12 north-south.
- Geocentric places: 2021-02-24 RA 147.5203 Dec -22.0779 (0.7 x 0.4 arcsec), 22.92 au from Earth. 2026-12-25 RA 125.756 Dec -40.275 (11 x 1.2 arcsec), 20.38 au from Earth.
- I looked for later exposures on ten dates only. The viewer lists DECam images of November 2020 to 2024 near the path; none was tested.

**(e) Known objects**, 24 December 2026.
- JPL sb_ident, asteroids and comets, Cerro Tololo, boxes of 0.06 to 0.1 deg half width at the places of 12 March 2018, 26, 28 and 29 January and 16 February 2019: only (2018 VT4) and (470262) 2007 AV30, both main-belt and 290 arcsec or more away. The record had not asked for comets.
- JPL SBDB by elements (i 100 to 116 with q 12 to 28; i 104 to 112 with node 340 to 360): (471325) Taowu, (528219) 2008 KV42, 2012 RQ22, 2025 DB51, C/1854 L1, C/1998 G1, C/2015 B2, C/2025 K3, C/2026 X1. None agrees in i, node and q together.
- **C/2026 X1 (ATLAS)** has i 108.22 against 108.23 here, node 347.1 against 350.1. It is not this object: q 2.2 au against 20.1, and JPL Horizons puts it at RA 13h45 Dec +37, 18.7 au, on 16 February 2019, about 70 deg away. The planes differ by 2.9 deg. The record says the same; I repeat it because the inclinations agree so closely and its arc is 16 days.
- Tool D's data (MPC file of 23 December 2026, 13,392 distant bodies and comets, and 3,152 reported orbits in `supp.json`): by place in space on five dates from 2019 to 2026 no body within 2.6 au (nearest: old comets on carried-on orbits). By elements the nearest are 2025 DB51 (i 104.8, node 357.2), C/2010 A4, C/2026 B3 (i 100.9), 2012 RQ22; in `supp.json` A/2025 P1 (i 117.8). None fits.
- Han et al. 2026 (tables in `LITERATURE.md`): no object with i above 38 deg; their speed range ends at 6 px/day and this track has 7.4. Not in their tables.
- So I found it in no list I could reach. That does not show that nobody has found it.

**Errors and corrections for the record**
1. "26 January z had one of 4.7 ... not measured again": the source is there at S/N 11.7. Add it as a fourth night.
2. "23 February z: on or near bad pixels and stars": in the served exposures the place is off the CCD. Either way no result.
3. "Not checked: March 2018": now checked by me, and it passes, and so does 1 February 2020. The arc is 23 months, not seven weeks. The orbit table should be replaced (a 264.2 +- 0.9, e 0.924, q 20.09, i 108.226, node 350.132; bound).
4. The Sector 35 box (x 1289 to 1396) came from the seven-week orbit. It should be made again from the 23-month orbit before that CCD is loaded. The place is now known to about 1 arcsec, so the TESS test becomes a stack at a known place with no freedom.
5. The record's S/N values are up to 27% lower than mine (15.8, 13.3, 12.9, 12.6 against 17.7, 18.1, 15.7, 12.7). Different noise measure; no effect.
6. The positions agree with mine to 0.18 arcsec.
7. The weak points named by the record (void first pass, 16 February not wholly blind, 1 of 50 shifted places) stay true as history. They no longer carry the claim: T1 and T3 are independent of them.

**Not checked (claim 1)**
- The control 2026 BS14 and its 4 arcsec offset from JPL. My image tie to Gaia DR3 is good to 0.07 arcsec on every image, so the offset is not an error of the image astrometry; I did not test the JPL orbit.
- The count of shifted places for 16 February. The TESS cube itself (I used the stored track only). Sector 35 and Sector 62.
- DECam images after 1 February 2020 (the viewer lists some of November 2020 to 2024 near the path). 6 June 2019 is not served.
- MPC isolated tracklets, SkyBoT, MPECs, embargoed lists. Shape, coma, colour beyond g - r of about 0.6.
- A zero point from catalogue stars.

## Claim 2: S6 1-2 slow (548.0, 1259.1)

All stacks are mine (stack code of review 1: ZTF difference images from IRSA, depth 19.5 or better, seeing 4 arcsec or better, at most 8 per night and filter, 224 control places in the same stack). I did not use worker E's code. I did not repeat the first failed run or the dense search; my tests do not depend on them.

**(a) The record's own three seasons, the record's orbit, my stack.**

| Season | Usable images | S/N on the path | Highest control | Peak, arcsec from path |
|---|---|---|---|---|
| 2018-19 | 137 | 13.3 | 3.8 | 0, 0 |
| 2019-20 | 120 | 13.6 | 4.0 | 0, 0 |
| 2020-21 | 170 | 15.9 | 3.8 | 0, 0 |

Together about 24.8; the record has 26.4 from 273 images. Each half season shows it (5.6 to 12.3). Reproduced.

**(b) T4, seasons the record did not use, the record's orbit unchanged: PASS in both, narrowly, and off the path.**

| Season | Usable images | Highest S/N within 3 arcsec | Where | S/N exactly on the path | Highest control |
|---|---|---|---|---|---|
| A, 2021-22 | 45 | 5.8 | 1 arcsec E | 3.9 | 3.4 |
| B, 2022-23 | 36 | 5.4 | 3 arcsec E | 0.05 | 3.4 |

From the record's seasons I expected about 8 and 7. The source is weaker and moves off the path to the east. That is what a real body does when the orbit is slightly wrong; a stack artefact of the fitted seasons would not continue at all.

**(c) Own orbit.** Centroids of eight stacks (six half seasons of the record's years, A and B) with the TESS track: chi2 2.08 for 34 numbers.

| | a (au) | e | q (au) | i (deg) | node (deg) | peri (deg) | r (au) |
|---|---|---|---|---|---|---|---|
| mine | 40.825 +- 0.006 | 0.1081 +- 0.0005 | 36.41 +- 0.02 | 32.6624 +- 0.0008 | 136.5374 +- 0.0013 | 216.86 +- 0.07 | 40.995 |
| record | 40.855 +- 0.005 | 0.1107 +- 0.0005 | 36.33 +- 0.02 | 32.6628 | 136.5367 | 217.16 +- 0.05 | 40.993 |

a, e, q and peri differ by 4 to 6 of the record's formal errors. The record warns that its errors are probably too small. They are. My orbit also rests on stack centroids, not on single positions, so its errors are rough too.

**(d) T5, forward test of my orbit, rule pushed first: PASS in both seasons.**

| Season | Usable images | Highest S/N within 2.5 arcsec of my path | Where | Highest control | Highest S/N within 2 arcsec of the record's path |
|---|---|---|---|---|---|
| C, 2023-24 | 51 | 8.1 | 1 arcsec E | 3.0 | 2.1 |
| D, 2024-25 | 54 | 7.3 | 1 arcsec E | 3.7 | 1.1 |

Both together: 10.9, controls at most 3.2. My path lay 4.6 and 7.1 arcsec east of the record's path in these seasons. The source is on mine (1 arcsec further east) and not on the record's. So the object is seen in seven seasons, 2018 to 2025.
- Place on 2026-12-25 (geocentre) from my orbit: RA 106.4248, Dec +4.4625, formal 2.3 x 1.0 arcsec; allow some arcsec more to the east. The record's place (106.4209, +4.4613, "2.3 x 0.8 arcsec") is 14 arcsec west and 4 arcsec south of it.

**(e) TESS.** The Sector 6 track lies within 2.3 arcsec east-west and 4.0 north-south of the record's orbit at all nine points. Agreed.
- Brightness: my stacks give r 22.2 to 22.5 in every season (scale of review 1: g turned into r with g - r of 0.7, 1 arcsec grid). The record has r 21.95 and g 22.70. So V is 22.3 by the record and about 22.6 by my stacks; TESS gave 21.7 to 22.1. A difference of 0.2 to 0.5 mag between TESS and the ground is left open. I did not calibrate either.

**(f) Known objects**, 24 December 2026.
- JPL SBDB by elements (i 31.5 to 33.8, node 133 to 140, a 37 to 45): 2014 YJ92 (a 43.76, e 0.296, H 8.1) and 2015 QY33 (a 43.04, e 0.03, H 7.4). Neither fits a 40.83, e 0.108, H about 6.2.
- Tool D's data, by place in space on five dates from 2019 to 2026: no body within 1.2 au except SOHO comets on placeholder orbits. By elements: 2015 QY33, 2014 YJ92, 2014 SX373 (= NSC0393), 2025 MO349 (a 46.3), 2014 RU86; none agrees in a and e.
- JPL sb_ident, asteroids and comets, geocentre, 0.1 deg half width, 2019-01-20 and 2026-12-25 (record's place; mine is 14 arcsec away, inside the box): only (411973) 2012 HU58, main belt, 300 arcsec away.
- Han et al. 2026: no row with i near 32.7 and r near 41. Agreed with the record.
- I found it in no list I could reach. That does not show that nobody has found it.

**Errors and corrections for the record (claim 2)**
1. The elements and their errors: replace them, or refit with the seasons 2021 to 2025. a is 40.825, not 40.855; e 0.108, not 0.111.
2. The place for 2026-12-25 and its error "2.3 x 0.8 arcsec" are wrong by 14 arcsec. Anyone pointing a telescope with the record's place would still catch it, but a stack on the record's path would not.
3. "Not checked: ZTF after spring 2021": now checked, four more seasons, all show it.
4. "Confirmed at the second try" is a fair description. The second try changed only the first stage, and the change was written before later images were listed. My tests are independent of that history and pass.
5. Brightness: say that the ground value depends on the stack scale (r 21.95 to 22.5).

**Not checked (claim 2)**
- Single-image positions (there are none; the source is below the single-image limit). DECam, Pan-STARRS1, CFHT. A second TESS sector.
- The control 2010 XT58. The record's first failed run. The dense search and its chance rate.
- ZTF season 2025-26. Calibration of the stack flux. MPC isolated tracklets, SkyBoT, MPECs, embargoed lists.

## Remarks
- Fault in the pixel code of review 1 (`code_review_e/dec.py`, `gaia`): a failed Gaia query left an empty cache file, and later calls then used no star tie without saying so. Corrected in `code_review_e2/dec.py`. The image ties I saw are 0.07 arcsec or less, so the effect on review 1 is small, but its positions were not run again.
- Gaia's server answered 503 several times; two other-night checks failed for that reason and are not counted.
- Small result files and logs: `code_review_e2/logs/`.
- Words: both objects are "confirmed from the ground" in the sense of `FOLLOWUP.md` (two nights or more by a rule written first). Neither is shown to be unknown to others; see the lists above and what was not checked.
