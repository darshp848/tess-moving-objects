# Archive hunt: nights that show each object alone

Session A, branch `archive-hunt`, 24 December 2026, written 19:15 UTC. This session sent nothing to anyone. The owner sent 11 DECam positions of peak 3 to the Minor Planet Center on 24 December 2026, no answer yet; nothing of the S17 object or peak 4 was sent.
In `FINDINGS.md` on `main` these are A2 (S17 object), A3 (peak 4) and A1 (peak 3).
All measurements and checks here were made by AI agents. No astronomer has reviewed them.

## Answer
| Object | Nights that show it alone | Best single images | Status |
|---|---|---|---|
| **S17 object** (S17 1-3; 955, 1606), r 21.9 in 2018 | **33 nights, 2009 to 2024**: 2 SDSS, 11 Pan-STARRS, 5 DECam, 9 ZTF, 6 Mt Lemmon | S/N 16 (SDSS 2009), 17, 21, 10, 13, 17 (DECam 2018 to 2024). 12 single Pan-STARRS images on 8 nights | Confirmed from the ground by several cameras |
| **Peak 4** (S19 1-4), r 22.35 | **10 nights, 2010 to 2024, all weak** (S/N 5.1 to 6.2): 5 Pan-STARRS, 2 ZTF, 3 Mt Lemmon. Three of the first seven hold in every check of this session (2010-11-07, 2011-10-23, 2013-11-28) | none, only stacks of one night | **The object is seen by three cameras.** Its single nights are at the limit |
| **Peak 3** (S23 1-2), r 22.4, outside DECam and CFHT | **19 nights, 2004 to 2026**: 1 SDSS, 5 Pan-STARRS, 11 Mt Lemmon, 2 Bok | **S/N 10 to 12 in each of four Bok images of 23 March 2025**; 12 (SDSS 2004); up to 7.8 in Pan-STARRS | Confirmed earlier with DECam; the arc now runs from 2004 to May 2026 |

No image of peak 4 from a larger telescope was found in any archive that could be asked.

**Extra, outside the task:** the same Mt Lemmon archive also shows A11, A13, A14 and A5 at their predicted places (sums S/N 17 to 31). See "Extra" below. A second code on part of the nights agrees for all four. A4 is likely there too (S/N 13.0), but fainter than expected, and the second code does not confirm it fully.

| Object | Fitted | chi2 / numbers | a (au) | e | tilt (deg) | Distance from the Sun |
|---|---|---|---|---|---|---|
| S17 object | 33 nights | 64.9 / 66 | 33.280 | 0.364 | 38.72 | 23.5 au in 2019, 26.2 au now |
| Peak 4 | 10 nights and the ZTF orbit | 14.8 / 20 | 39.183 | 0.103 | 16.80 | 35.3 au in 2019, 35.2 au now |
| Peak 3 | 11 DECam images and 19 nights | 37.7 / 60 | 45.687 | 0.164 | 27.88 | 42.2 au in 2020, 41.3 au now |

## Mt Lemmon, Bok and Spacewatch survey images (NASA Planetary Data System, CATCH service)
The rule was pushed first (`RULES.txt`, 15:55 UTC), then tested on five known distant objects, then used. One night is four images of 30 s without a filter. A night passes alone at S/N 5 or more inside a circle of 1.0" (1.25" for peak 4), with at most 10 of 1000 empty places as good, nothing fixed at the place on other nights, a star-like width, and S/N 3.5 left without its best image.
- **S17 object**: 43 usable nights. The light at the exact predicted places, added without any search, gives **S/N 24.8** where 26.3 is expected (0.94 ± 0.04 of the expected brightness; 43 of 43 nights positive). Of 545 shifted sets, none do as well (highest 5.2). **6 nights pass alone:** 2020-10-23 (S/N 6.9), 2020-11-11 (S/N 5.3), 2021-09-16 (S/N 5.3), 2022-01-06 (S/N 5.6), 2023-09-16 (S/N 6.3), 2023-12-04 (S/N 5.4).
- **Peak 4**: 24 usable nights. The light at the exact predicted places, added without any search, gives **S/N 16.7** where 14.6 is expected (1.15 ± 0.07 of the expected brightness; 24 of 24 nights positive). Of 664 shifted sets, none do as well (highest 3.0). **3 nights pass alone:** 2023-09-22 (S/N 5.2), 2024-10-25 (S/N 5.4), 2024-11-12 (S/N 5.3).
- **Peak 3**: 49 usable nights. The light at the exact predicted places, added without any search, gives **S/N 27.8** where 24.9 is expected (1.12 ± 0.04 of the expected brightness; 49 of 49 nights positive). Of 691 shifted sets, none do as well (highest 7.5). **11 nights pass alone:** 2020-01-04 (S/N 5.7), 2020-04-19 (S/N 7.6), 2020-05-18 (S/N 7.0), 2020-06-13 (S/N 5.7), 2020-12-23 (S/N 5.1), 2021-03-11 (S/N 5.7), 2021-04-05 (S/N 6.8), 2021-04-18 (S/N 6.3), 2021-06-01 (S/N 5.0), 2025-01-02 (S/N 5.7), 2026-04-12 (S/N 5.3).
- **Shifted sets counted again at the end** (`css_shift_all.py`; the first count dropped every place that had no value on one night): of 1000 sets none is as high for any of the three. The highest is 5.9 for the S17 object, 3.0 for peak 4 and 7.5 for peak 3.
- Tables with every night: at the end of the three pages in `results/followup/`.
- **Known objects first:** outside December 2023 all 6 nights with an expected S/N of 4.5 or more reached S/N 5; 4 of 6 met every condition.
- **Independent check, S17 object and peak 4** (an agent with its own code and its own rule, written before it measured; `results/archive/check_css/CHECK.md`). Added at the exact places: S17 object S/N 19.9 from 19 nights (21.8 expected); peak 4 S/N 13.5 from the 11 nights with no star near (11.8 expected), 14.0 from all 17 (14.3 expected). None of 20,000 shifted sets does as well. Of our nine single nights it measured seven: six reach S/N 5 there too (5.2 to 6.7), peak 4 on 2023-09-22 reaches 4.3 (5.2 here). Its own rule also asks for the right brightness: there S17 2020-11-11 is 2.4 sigma too faint and peak 4 on 2024-11-12 2.3 sigma too bright. It did not measure S17 2022-01-06 and 2023-09-16. For peak 4 the motion inside a night shows only weakly (S/N 14.2 along the motion, 13.8 without).
- **Independent check, second round, peak 3 and Bok** (same agent, own code). Peak 3 on 23 March 2025: S/N 16.1 in the stack (14.2 expected) and 9.9, 11.5, 9.0, 9.5 in the four single images at the exact places; width 1.05 of the stars; measured motion -2.48, +1.78 (± 0.23) arcsec/h, predicted -2.59, +1.55; chi2 11 for the predicted motion and 189 for none; the place is empty on two other nights; no camera ghost, no satellite, no known object within 15'. 2026-05-31: S/N 6.5, passes. 2026-01-14: 10.4, not counted there either. Mt Lemmon nights of peak 3: 2020-05-18, 2021-04-05 and 2021-04-18 pass (7.2, 7.2, 5.8); 2020-04-19 has 7.9 but is 2.7 sigma too bright for its rule. S17 object at Bok: S/N 4.5 and 4.4, below 5 (7.0 and 5.5 here), motion not shown.

- **Independent check, sum of peak 3 at Mt Lemmon** (same agent, a rule and 15 other nights written down first; `results/archive/check_css/ROUND6.md`): S/N 11.7 where 11.4 is expected, share of the light 1.02 ± 0.09, positive on 15 of 15 nights, none of 20,000 shifted sets as high (highest 4.3). Two single nights reach S/N 5 there: 2020-01-04 and 2026-04-12, both also on our list. The same sky on other nights gives S/N -0.4. The motion inside the nights is not shown (0.7 sigma better than standing still, where a real source gives 2.2 on average).

**Some times in the archive's list are wrong by exactly one day.** This holds for the time that the CATCH service gives for Mt Lemmon images, and for the header keyword `DATE-MID` it follows: December 2020 and December 2024 one day too early; December 2021, 2022 and 2023, 22 March 2020 and 12 and 19 March 2024 one day too late. The header keywords `MJD` and `DATE-OBS` and the date in the file name are right. We noticed because known objects were missing in December 2023. Proof: at the listed time none of 4 known asteroids on each of 7 nights was at its place; at the corrected time 5 of 5 were on 9 of 10 nights. On the tenth, 2020-12-12, a poor night, it was 1 of 5, so that night does not count. `css_dates.py` corrects the list. Anyone who uses this service should take the time from `MJD`. Every night used here was checked with known asteroids (`css_ok.py`, `css_ok2.py`). After the fact we also compared the header clock on all 162 nights that hold one of the three objects: the time used equals `MJD` to 0.1 s and agrees with the sidereal time in the header (`css_header_clock.json`). An earlier version of this page said that the header time itself is wrong. That was our mistake.

**For the other sessions.** This archive is open without an account and gives S/N 3 to 7 per night at V 22 to 22.3, from November 2019 to 2026. `tools/archive/catch.py` makes the list, `css.py` measures.

## The pages with all details
- `results/followup/s0017_1_3_955_1606_single_nights.md`, `peak4_single_nights.md`, `peak3_single_nights.md` (same folder): image names, magnitudes, single images, failures, pictures.
- `results/archive/RULES.txt`: every rule and every predicted place with the time it was written, and the result below it.
- `results/archive/single_nights_all.csv`: the positions below.
- `results/archive/*_finding_2027.csv`: where to point in 2027.
- `WANTED.md`: images that would help and cannot be had from here.
- `tools/archive/` and `results/archive/logs/`: all programs, logs and failed runs.

## What supports the S17 object
- An orbit fitted without any DECam image predicts the five DECam places to 0.06" to 0.4". With that small search region 0 of 1000 shifted places pass in each DECam image of 2018.
- Two codes measured the five DECam images (sessions A and R). They agree within 0.03".
- An independent agent measured the Pan-STARRS nights with its own code: 10 pass, with 0 of 1326 to 3751 shifted places passing on each (`results/archive/check_ps1/CHECK.md`).
- Leaving out any one telescope moves a by 0.0013 au or less.
- Nothing fixed lies at any of the 27 places: S/N 2.8 or less in the deep Pan-STARRS stacks, where a fixed source would give 7 to 24.
- Four known asteroids on the same DECam chips lie within 0.08" of their JPL places. So the times and the star tie are right.
- The nights that do not pass, added at the predicted place, give S/N 7.5 (10 Pan-STARRS nights, 9 positive).

## What supports peak 4
- **Mt Lemmon, a camera that played no part in finding it or in its orbit:** S/N 16.7 from 24 nights of 2020 to 2026 at the places predicted before, 1.15 ± 0.07 of the expected light. The highest of 664 shifted sets reaches 3.0.
- **The nights that did not pass.** 13 Pan-STARRS nights below the limit were never used in the orbit. Added at the exact predicted place, with the stars subtracted, they give **S/N 12.1 where 11.1 is expected**, at 1.09 ± 0.09 of the expected brightness. The independent agent got 12.8 from 14 nights with its own code. The check was thought of after the single nights were known; its rule was pushed before it was calculated.
- **Pan-STARRS alone gives the same orbit as ZTF alone**: a 39.184 ± 0.004 and 39.188 ± 0.011 au. Random places inside the search regions fit one orbit as well as the five nights do in 54 of 200,000 trials (after the fact).
- On 2013-11-28 the stack along the motion gives S/N 6.3 and the stack fixed on the sky 2.1.
- On this orbit it is locked in the 3:2 resonance with Neptune, like Pluto, in 21 of 21 orbits drawn from the fit and followed for 200,000 years.

## What supports peak 3 outside DECam
- **Bok 2.3 m telescope, 23 March 2025:** each of four single 30 s images shows it, S/N 10 to 12, within 0.16" of the place predicted beforehand. It moves as predicted (chi2 17, against 308 for standing still). Nothing is there on two other Bok nights. Three known asteroids of V 21.4 to 22.4 are in place in the same images. A second code finds S/N 9.0 to 11.5 in the same four images and the same motion. Picture and positions: `results/followup/peak3_single_nights.md`.
- 49 Mt Lemmon nights, see above, and the six nights of 2004 to 2014 found earlier today.

![Peak 3 in the Bok images](results/archive/peak3_bok_2025-03-23.png)

## What is weak or not settled
- **Bok: the rule was changed after the first reading.** The first rule counted fixed stars as false peaks in Bok images, so no Bok night could pass. The change (17:36 UTC) came four minutes after S/N 18.7 had been read. Under the first rule the night of 23 March 2025 fails one condition (37 of 1000 empty places reach S/N 5; 10 are allowed).
- **Mt Lemmon errors** hold a floor of 0.2", Bok errors one of 0.1". Both were set after the fact from the scatter. The peak 3 places at Mt Lemmon lie 0.2" east of the orbit on average (± 0.05"); not explained.
- **Mt Lemmon, faster runs:** from about 17:06 UTC the search around empty places used 200 places instead of 1000 on nights below S/N 4.7.
- **Peak 4, two threshold nights.** 2012-12-31: 9 of 600 empty places do as well, S/N 4.5 with the stars subtracted, 4.65 in the independent check. 2013-01-01: one of its four images carries it; 4.7 with the stars subtracted.
- **Peak 4, session R's code** passes 2010-11-07 (6.0). It gives 4.7 on 2011-10-23, and 3.4 and 4.2 for two parts of 2013-11-28.
- **Peak 4, ZTF nights** are the best 2 of 32 and read 1.6 to 1.7 times too bright. Noise helped them over the line.
- **Peak 4, changes after the fact.** The star list was placed anew for each image after a first run: empty places passing on 2013-11-28 went from 30 to 3 of 600; the five nights that pass stayed the same. For the Las Cumbres series the test as written gives S/N 7.9 where 5.2 is expected, but one block holds star light that is not explained; Tenerife alone, chosen after the fact, gives 5.1 where 5.1 is expected.
- **S17 object.** 2011-07-22 and 2011-10-05 are threshold nights; 2013-06-25 is one image. 2010-11-23 fails on width. 2012-11-02 and 2013-09-09 are 1.4 to 1.6 sigma fainter than expected.
- **S17 object, 2023-10-25:** S/N 12.9 here, 7.7 in session R's code. The place agrees within 0.03".
- **Controls** in the first DECam searches, SDSS and ZTF did not go through every cut the real detections did. Those counts are upper limits.
- **SDSS places** come from the SDSS tables, tied again to Gaia. The images of 2009-11-10 were not looked at.
- **Brightness** of peak 4 differs between sessions by up to 0.36 mag. Not resolved here.

## Archives searched
Lists cover 2000 to 2026 along each orbit unless a line says otherwise. "Shallow" means an expected S/N below about 3.

| Archive (public unless noted) | S17 object | Peak 4 |
|---|---|---|
| DECam (NOIRLab, CADC, Legacy Surveys) | z, r, i, 5 nights pass. 2014-08-13, 2017 (4 nights), 2018-10-07, 2018-11-11: off the chips, on a star or galaxy, or in a gap. 2024-09-08: cloud | none |
| Pan-STARRS1 g r i z, 30 to 60 s | 28 nights, 11 pass | 32 nights, 13 without a usable pixel, 5 pass |
| Pan-STARRS1 y | 9 nights, shallow, not measured | 14 nights, shallow, not measured |
| SDSS u g r i z, 54 s | 2009: 2 scans pass. 2006-05-27: place between the camera columns | 2005-12-06: place just off the chip |
| ZTF g r i, 30 s | 174 nights to 2019 in the list; the best 38 stacked, 9 pass | the best 33 stacked, 2 pass |
| CFHT MegaCam | u, 80 s: on a chip in 3 images, S/N 0.3, 1.2, 2.8. CaHK 2018-12-12: shallow | none |
| Subaru HSC (SMOKA, 2014 to 2026; **pixels need an account**) | **4 images hold the place on a chip: 2020-10-23 z (30, 30, 120 s), 2019-12-31 i2 (5 s). Expected S/N 15 to 40** | none |
| Subaru Suprime-Cam (2000 to 2017), MOIRCS (2005 to 2026) | none | none |
| Kiso Schmidt KWFC, 2012 to 2026 | none | none |
| Las Cumbres | 10 to 14 s frames: shallow | 58 i frames, 30 and 90 s, see above |
| ESO, raw frames | EFOSC 2026-11-09, 0.49 deg away | WFCAM J H K, 10 s, 2009 and 2012: shallow |
| Gemini | none | none |
| Hubble (ESA list) | none within 6' | none within 6' (54 queries, all answered) |
| Spitzer (seen from Spitzer, 2003 to 2020) | none within 12' (10 of 300 queries failed) | list asked again, answers too slow; stopped at 2011, no result |
| Keck LRIS, DEIMOS, ESI, NIRC2, MOSFIRE, NIRSPEC | none within 5' (all 27 yearly lists answered) | none within 5' (all 27 yearly lists answered) |
| Isaac Newton WFC; William Herschel ACAM and prime focus | none; nearest frame 0.58 deg | none; nearest frame 0.48 deg |
| KPNO (NEWFIRM, Mosaic, 90Prime, 2.1 m) | none | NEWFIRM J H Ks, 10 s, 2013-11-20: shallow. 2.1 m 2012-10-02: 0.75 deg away |
| Rubin Observatory alerts of 2026 (Fink service) | no alert within 1 deg of the path: no data there | the same |
| Mt Lemmon G96 1.5 m, 4 x 30 s a night, no filter (Catalina Sky Survey, 2019 to 2026) | 52 nights hold it, see above | 37 nights hold it, see above |
| Bok 2.3 m (Catalina, 2025 and 2026) | 2 nights, S/N 5.5 and 7.0 at the place, not counted (see its page) | none |
| Spacewatch 0.9 m (2003 to 2016) | 2 nights, 2010-06-09 and 2014-05-31 | none |
| Palomar Transient Factory (PTF, IRSA, 2009 to 2017) | 112 images in the first 160 of 289 queries, then stopped by the clock. Single images reach about r 20.6, too shallow for r 21.9; not read | 3 images of 60 s on 2 nights (2011-01-28, 2014-02-22), all 289 queries answered; too few and too shallow for r 22.35, not read |
| WISE, Tautenburg, ALMA, small ESA telescopes (0.45 to 1 m) | shallow, or pointed at something else | the same |

**Peak 3 outside DECam and CFHT:** its own table is in `results/archive/peak3/RESULTS.md`. Subaru HSC holds it on 2018-01-11 (g, 120 s) and 2025-05-05 (g, 60 s) with expected S/N of about 25 and 15 (account needed). Added since: no Suprime-Cam image; Isaac Newton WFC has 9 R images of 90 s from May 2014, but the place is 19.6' north of the centre of a 34' field, so just outside; Kiso KWFC has 13 images of 300 s from 2013-02-11 with an expected S/N of about 1 each (pixels not asked for). In the Mt Lemmon images peak 3 gives S/N 27.8 from 49 nights, see above.

## Known objects
- MPC and JPL lists, the MPC file of isolated tracklets: no object on these orbits.
- SkyBoT, a circle of 0.6 deg around every night: nothing within 3' of the S17 object that is close to its brightness (nearest 2007 BS70, V 20.7, 160" away on 2024-11-09), nothing within 2' of peak 4 (nearest 2017 QA218, V 21.8, 125" on 2013-01-01), nothing within 180" of peak 3 (nearest 2015 MY43, V 22.2, 194" on 2014-05-05). Every circle held known objects, so the service did look. One night of the S17 object (2010-06-29) was not answered.
- Han et al. 2026 (arXiv 2611.18452), 11 objects and 8 candidates: none matches. Their TNO-9 has nearly the a and tilt of peak 4 (39.2 au, 16.7 deg) but is 31 au away with e 0.24, in another part of the sky.
- OrbitSift (Cerati 2026, arXiv 2611.14330v6): none of its 11,018 published positions lies near any of the three. The nearest are 2.1 deg (S17 object), 17 deg (peak 4) and 0.20 deg (peak 3) away.
- Lists held back by their authors were not seen. So "not in the lists asked on 24 December 2026" is all that can be said.

## Extra: more objects in the Mt Lemmon images
Not part of this session's task. Time was left, and the advice of 17:55 UTC on `lead` asked for it. Same program and conditions. Rules and places were pushed before the pixels (`RULES.txt`, from 17:57 UTC). **A second code, on part of the nights, sees A11, A14, A13 and A5. For A4 it finds light at the place, but less than its rule asks. A21 rests on one code.** All nights, places and doubts: `results/followup/extra_mt_lemmon.md`.

| Object | Nights measured (counted) | S/N of the sum (expected) | Share of the expected light | Nights with positive light | Shifted sets as high; the same without places on bright sources, and the highest | Nights that pass alone |
|---|---|---|---|---|---|---|
| A14 | 44 (42) | 22.9 (24.1) | 0.95 ± 0.04 | 41 of 42 | 0 of 1000; 0, highest 3.2 | 8: 2021-01-14, 2021-11-03, 2021-11-13, 2022-02-20, 2023-02-10, 2023-04-10, 2026-02-25, 2026-05-10 |
| A11 | 52 (43) | 30.6 (26.1) | 1.17 ± 0.04 | 43 of 43 | 1 of 1000; 0, highest 3.4 | 16: 2020-01-20, 2021-01-12, 2021-09-15, 2021-10-17, 2021-11-05, 2021-11-28, 2022-01-04, 2022-12-16, 2023-11-03, 2023-12-03, 2023-12-13, 2024-09-05, 2024-09-08, 2024-09-27, 2024-09-30, 2024-10-26 |
| A13 | 40 (36) | 17.2 (19.5) | 0.88 ± 0.05 | 36 of 36 | 0 of 1000; 0, highest 3.0 | 3: 2020-12-19, 2021-02-15, 2024-03-12 |
| A4 | 53 (42) | 13.0 (15.9) | 0.81 ± 0.06 | 38 of 42 | 3 of 1000; 0, highest 3.3 | 1: 2023-02-28 |
| A5 | 57 (45) | 26.9 (25.4) | 1.06 ± 0.04 | 45 of 45 | 1 of 1000; 0, highest 3.7 | 13: 2020-01-27, 2020-02-01, 2020-02-16, 2020-10-16, 2020-11-16, 2021-12-02, 2022-11-19, 2023-02-12, 2024-04-12, 2025-02-20, 2025-03-25, 2025-12-16, 2026-03-12 |
| A21 | 3 (1) | 1.3 (3.9) | 0.33 ± 0.25 | 1 of 1 | 46 of 700 | 0 |

- **What the sum means:** the light at the places predicted by the orbit, added without any search. "Expected" is what the depth of the images and the known brightness give.
- **By the letter of the rule** ("no shifted set as high") an object fails if one shifted place falls on a bright source on a single night. That happens for A11 (2021-12-01), A5 (2020-01-27) and A4, so by the letter these three fail that clause. Both counts are given. The second one leaves out shifted places on which one night holds more than 15 sigma. This was chosen after the fact.
- **A11: the orbit of `survey-e` drifts.** Its place is about 3.9" too far west in January 2026 and 5.7" in January 2027. The orbits fitted here in steps (`a11_orbit_step2.json`, `a11_orbit_step3.json`) were pushed before the nights they predict. For any later search use `a11_orbit_all.json` (a 54.334 ± 0.008 au) or the table `a11_finding_2027.csv` (error 0.4" x 0.2" in January 2027).
- **A11 at the Bok telescope, 23 January 2025:** S/N 7.0 in four images of 30 s, 0.27" from the predicted place. Not counted, because the peak was seen before this place was made and no other Bok night shows the field.
- **Independent check of A11 and A14** (an agent, own code, own rule before its pixels, nights chosen without knowing our results; `results/archive/check_css/ROUND3.md`): A11 S/N 12.3 from 6 nights (11.0 expected), A14 S/N 12.4 from 10 nights (13.4 expected), light positive on every night, none of 20,000 shifted sets as high. For A14 the motion inside the nights is shown at about 4.6 sigma, for A11 not (1.8). It used our orbit program for the places.
- **Independent check of A13 and A5** (same way, 13 nights each; `ROUND4.md`): A13 S/N 11.7 (12.6 expected), A5 S/N 13.0 (13.9 expected), light positive on every night, none of 20,000 shifted sets as high. The same sky on other nights gives nothing. The motion inside the nights is not shown at the limit of 3 sigma set before (2.8 and 2.9; this test is weak at this brightness). A13 on 2022-01-21 is twice as bright as expected, cause unknown.
- **A11, one set not trusted:** two images of 2025-10-01 are much too bright. The rule does not exclude them. Without them the sum is 30.1 (26.0 expected).
- **A4, not fully confirmed:** 42 nights give S/N 13.0, but 15.9 is expected, and the nights differ by more than the noise allows. The second code gets S/N 5.8 from 12 nights where 8.4 is expected (share 0.68 ± 0.12; `ROUND5.md`), which fails its rule on brightness. Light at the place is likely. That it is A4 at r 22.45 is not shown.
- **A5 and A4 were read after the final file of 18:39 UTC** (A5: the last 18 nights), at places pushed before and with the same rule.
- **A5:** later places come from DECam places of 2015 to 2023, not from the ZTF orbit, which drifts too.
- **A21:** undecided, only one usable night.
- Not tried: A8 (TESS and ZTF disagree by 11"), A9 and A16 (places not known well enough for a sum without a search), A26 (too far south).

## FINDINGS: lines on `main` that can be changed
Asked for by the owner's note of 15:33 UTC. Compared with the version of `FINDINGS.md` of 19:12 UTC. As far as this session can tell, no line about these objects is wrong for the time it describes. These are out of date now:
- **FINDINGS, A5, "16 nights, 2015 to 2023".** Right text: "21 nights, 2015 to 2026" (8 DECam nights as before, and 13 Mt Lemmon nights instead of 8).
- **FINDINGS, A11, "16 nights, 2014 to 2024".** Right text: "19 nights, 2018 to 2024" (3 DECam nights of 2018, and 16 Mt Lemmon nights instead of 13). The DECam night of 2014 is called "probable only" in `OBJECTS.md` and is not in the count, so the years start in 2018.
- **FINDINGS, weak point 6, "separate code repeated only part of them".** Can be made exact: "Separate code measured 13 nights of A5, 7 of A11, 13 of A13 and 11 of A14 and sees each object in the sum (S/N 12 to 13), but only 1, 4, 2 and 1 of these nights reach S/N 5 there."
- **FINDINGS, A1.** Can add: "Separate code also sees it in the sum of 15 other Mt Lemmon nights: S/N 11.7 where 11.4 is expected."
- **FINDINGS, A2 and A3** need no change from this session. The second code measured 19 Mt Lemmon nights of A2 (S/N 19.9) and 11 of A3 (13.5). It finds the brightness off on A2 2020-11-11 and A3 2024-11-12.
- The level of trust is for the lead to decide, not for this session.

**The extra objects:**
- **FINDINGS, A11.** Can add: "43 Mt Lemmon nights of 2020 to 2026, which played no part in its first orbit, added at the predicted places (from 2023 on predicted from the earlier of these nights), give S/N 30.6 where 26.1 is expected (30.1 where 26.0 is expected without one set of images that is too bright); the light is positive on 43 of 43 nights, and 16 pass alone. A second code on fewer nights agrees (S/N 12.3 from 6 nights)."
- **FINDINGS, A14.** Can add: "42 Mt Lemmon nights of 2020 to 2026, which played no part in its orbit, added at the predicted places, give S/N 22.9 where 24.1 is expected; the light is positive on 41 of 42 nights, and 8 pass alone. A second code on fewer nights agrees (S/N 12.4 from 10 nights)."
- **FINDINGS, A13.** Can add: "36 Mt Lemmon nights of 2020 to 2026, which played no part in its orbit, added at the predicted places, give S/N 17.2 where 19.5 is expected; the light is positive on 36 of 36 nights, and 3 pass alone. A second code on fewer nights agrees (S/N 11.7 from 13 nights)."
- **FINDINGS, A5.** Can add: "45 Mt Lemmon nights of 2019 to 2026, which played no part in its orbit, added at the predicted places, give S/N 26.9 where 25.4 is expected; the light is positive on 45 of 45 nights, and 13 pass alone. A second code on fewer nights agrees (S/N 13.0 from 13 nights)."
- **FINDINGS, A4.** Can add: "42 Mt Lemmon nights of 2020 to 2026, which played no part in its orbit, added at the predicted places, give S/N 13.0 where 15.9 is expected; the light is positive on 38 of 42 nights, and 1 passes alone. A second code finds S/N 5.8 from 12 nights where 8.4 is expected, too faint for its rule, so this is likely but not fully confirmed."

## Not checked
- Subaru pixels. An account is needed, and none was made. Exact frames are in `WANTED.md`.
- TNG, Nordic Optical Telescope, Liverpool Telescope, Calar Alto, GTC, LBT: not asked, unless CADC lists them. Most of their fields are 4' to 10' wide.
- Photographic plates, and images that are still private.
- Pan-STARRS images after 2014: not public as single images.
- CADC's own places were up to 40" away from ours. An image that holds the object only at its very edge can be missing from its list.
- Rotation and colours of the S17 object.
- Two Mt Lemmon nights of peak 3 (2022-06-06, 2025-03-22: too few images of other nights; on 2023-05-13 a bright star covers the place), one of peak 4 (2020-12-18) and one of the S17 object (2025-11-14) could not be measured. Nights with a star at the place, or with no known asteroid in place, are listed on the three pages and are not counted.
- Who may send in positions measured on Catalina images, and in which form. The images are public; they are the work of the Catalina Sky Survey (University of Arizona).

## Mistakes made and corrected on the way
- The 5 s Subaru image of 2019-12-31 was first called too shallow. Wrong for an 8.2 m telescope.
- SkyBoT sometimes answers "nothing" or names a wrong object. One such answer put 2022 UD86 130" from the S17 object on 2018-10-13; JPL has it 60 deg away. All nights were asked again with a circle wide enough to always hold known asteroids.
- One entry in `RULES.txt` about the CFHT images had a wrong time. It is corrected there.
- The first run of the star match failed for eight Las Cumbres frames (see above).
- The first count of shifted sets dropped every shifted place that had no value on one single night, so it rested on 281 to 695 places instead of 1000. Counted again, the three objects still have none as high.
- The date fix for Mt Lemmon images skipped the 1.0 m telescope beside the main one. Two nights of A11 were first read one day off; the header clock showed it.
- Three Mt Lemmon nights were graded "holds" although the second code finds their brightness off (S17 object 2020-11-11, peak 4 2024-11-12, peak 3 2020-04-19). They have had their own grade since 19:10 UTC.
- The A11 places of 2023 to 2026 would have been 1" to 3" off with the first orbit. The growing offset in the nights already read showed it, and the later places were made again before those nights were read.

## The positions
RA and Dec are J2000 (ICRS), tied to Gaia DR3 moved to the date. Errors are 1 sigma. "Holds": passes in every check of this session. "Holds, brightness off": S/N 5 or more in two codes, but the second code finds it 2.3 to 2.7 sigma brighter or fainter than expected, outside its own limit. "Threshold": passes the rule, but another measurement puts it just below, or it passes a cut narrowly. "Weak": one-night ZTF stack, chosen as the best of many nights. "One code": measured only with this session's program. "Holds (changed rule)": S/N 5 or more in two codes, but it passes only with the change of the rule made after its first reading.

### S17 object

| Middle (UTC) | Station | Camera | RA (deg) | Dec (deg) | Error E, N (") | S/N | Grade |
|---|---|---|---|---|---|---|---|
| 2009-10-18 03:55:17.3 | 645 | SDSS griz | 327.618955 | +24.282949 | 0.04, 0.05 | 16.4 | holds |
| 2009-11-10 01:16:26.0 | 645 | SDSS griz | 327.567706 | +23.598593 | 0.05, 0.05 | 12.9 | holds |
| 2010-06-29 11:03:01.5 | F51 | Pan-STARRS z, 2 images | 335.554872 | +25.818561 | 0.09, 0.09 | 6.0 | holds |
| 2010-08-16 10:28:49.1 | F51 | Pan-STARRS gr, 7 images | 334.283141 | +25.995704 | 0.07, 0.07 | 9.0 | holds |
| 2010-08-21 09:02:37.9 | F51 | Pan-STARRS i, 4 images | 334.107957 | +25.945770 | 0.07, 0.07 | 9.2 | holds |
| 2010-09-16 05:58:03.0 | F51 | Pan-STARRS i, 2 images | 333.207864 | +25.494112 | 0.09, 0.10 | 6.9 | holds |
| 2011-07-22 14:29:41.1 | F51 | Pan-STARRS z, 2 images | 339.885760 | +26.135280 | 0.13, 0.15 | 5.0 | threshold |
| 2011-09-18 07:21:32.1 | F51 | Pan-STARRS gr, 4 images | 338.004575 | +25.606953 | 0.04, 0.04 | 12.3 | holds |
| 2011-10-05 07:04:34.8 | F51 | Pan-STARRS i, 2 images | 337.498999 | +25.180301 | 0.18, 0.14 | 5.4 | threshold |
| 2013-06-25 13:08:13.0 | F51 | Pan-STARRS z | 349.479863 | +25.547907 | 0.10, 0.10 | 6.1 | threshold |
| 2013-09-23 07:19:24.3 | F51 | Pan-STARRS r, 2 images | 347.327770 | +25.344468 | 0.06, 0.05 | 9.1 | holds |
| 2013-10-06 06:16:36.5 | F51 | Pan-STARRS r, 2 images | 346.918563 | +25.035719 | 0.11, 0.11 | 6.6 | holds |
| 2013-10-24 05:35:02.8 | F51 | Pan-STARRS i, 2 images | 346.467717 | +24.545743 | 0.09, 0.10 | 6.5 | holds |
| 2018-09-02 06:20:04.5 | W84 | DECam z | 9.679203 | +23.045808 | 0.04, 0.05 | 16.6 | holds |
| 2018-09-06 08:54:26.5 | I41 | ZTF gr, 5 images | 9.565604 | +23.005893 | 0.22, 0.22 | 6.5 | weak |
| 2018-09-07 08:14:12.1 | I41 | ZTF gr, 3 images | 9.537655 | +22.995562 | 0.28, 0.28 | 5.7 | weak |
| 2018-09-10 07:50:48.9 | I41 | ZTF r, 2 images | 9.450575 | +22.961554 | 0.25, 0.25 | 5.6 | weak |
| 2018-10-13 03:30:02.9 | W84 | DECam r | 8.389091 | +22.408308 | 0.04, 0.05 | 20.5 | holds |
| 2018-10-15 01:52:32.6 | W84 | DECam z | 8.326796 | +22.367279 | 0.09, 0.08 | 10.1 | holds |
| 2019-08-31 09:39:43.8 | I41 | ZTF gr, 4 images | 13.602393 | +22.257321 | 0.27, 0.27 | 5.4 | weak |
| 2019-09-21 09:19:35.6 | I41 | ZTF gir, 7 images | 13.014473 | +22.020284 | 0.28, 0.28 | 5.3 | weak |
| 2019-09-24 08:13:35.0 | I41 | ZTF gir, 8 images | 12.921766 | +21.976046 | 0.33, 0.33 | 5.2 | weak |
| 2019-10-01 08:18:38.4 | I41 | ZTF gir, 5 images | 12.695370 | +21.861368 | 0.31, 0.32 | 5.1 | weak |
| 2019-10-03 07:27:31.1 | I41 | ZTF r, 4 images | 12.630890 | +21.826860 | 0.23, 0.24 | 5.7 | weak |
| 2019-10-04 08:31:19.4 | I41 | ZTF gr, 6 images | 12.596677 | +21.808247 | 0.30, 0.30 | 5.3 | weak |
| 2020-10-23 05:32:58.4 | G96 | Mt Lemmon no filter, 4 images | 15.721155 | +20.593286 | 0.26, 0.26 | 6.9 | holds |
| 2020-11-11 04:48:59.4 | G96 | Mt Lemmon no filter, 4 images | 15.174318 | +20.192908 | 0.30, 0.30 | 5.3 | holds, brightness off |
| 2021-09-16 08:29:31.2 | G96 | Mt Lemmon no filter, 4 images | 20.480756 | +20.322883 | 0.37, 0.37 | 5.3 | holds |
| 2022-01-06 02:27:16.4 | G96 | Mt Lemmon no filter, 4 images | 18.116712 | +18.399254 | 0.30, 0.30 | 5.6 | one code |
| 2023-09-16 08:08:36.9 | G96 | Mt Lemmon no filter, 4 images | 27.222624 | +18.422281 | 0.28, 0.28 | 6.3 | one code |
| 2023-10-25 03:12:53.8 | W84 | DECam i | 26.089541 | +17.842760 | 0.10, 0.09 | 12.9 | holds |
| 2023-12-04 05:57:18.1 | G96 | Mt Lemmon no filter, 4 images | 24.999766 | +17.132834 | 0.30, 0.30 | 5.4 | holds |
| 2024-11-09 02:36:41.8 | W84 | DECam i | 28.792890 | +16.608393 | 0.03, 0.04 | 17.4 | holds |

### peak 4

| Middle (UTC) | Station | Camera | RA (deg) | Dec (deg) | Error E, N (") | S/N | Grade |
|---|---|---|---|---|---|---|---|
| 2010-11-07 12:55:48.5 | F51 | Pan-STARRS g, 2 images | 56.658908 | +37.562216 | 0.10, 0.11 | 5.1 | holds |
| 2011-10-23 14:15:24.6 | F51 | Pan-STARRS r, 2 images | 59.280203 | +37.989945 | 0.10, 0.12 | 5.1 | holds |
| 2012-12-31 09:44:28.0 | F51 | Pan-STARRS i, 2 images | 59.628121 | +38.054954 | 0.13, 0.13 | 5.1 | threshold |
| 2013-01-01 06:58:26.7 | F51 | Pan-STARRS gr, 4 images | 59.608970 | +38.047355 | 0.12, 0.14 | 5.5 | threshold |
| 2013-11-28 10:36:21.7 | F51 | Pan-STARRS gr, 6 images | 62.799325 | +38.638610 | 0.09, 0.12 | 6.2 | holds |
| 2018-09-09 11:37:03.2 | I41 | ZTF gr, 4 images | 75.784530 | +39.363615 | 0.26, 0.27 | 5.9 | weak |
| 2022-11-23 08:18:32.6 | I41 | ZTF gr, 5 images | 84.304506 | +39.683035 | 0.31, 0.31 | 5.2 | weak |
| 2023-09-22 11:29:25.3 | G96 | Mt Lemmon no filter, 4 images | 87.501679 | +39.210137 | 0.37, 0.37 | 5.2 | threshold |
| 2024-10-25 08:52:00.3 | G96 | Mt Lemmon no filter, 4 images | 89.700412 | +39.242831 | 0.30, 0.30 | 5.4 | holds |
| 2024-11-12 07:59:52.9 | G96 | Mt Lemmon no filter, 4 images | 89.369685 | +39.335350 | 0.35, 0.35 | 5.3 | holds, brightness off |

### peak 3

| Middle (UTC) | Station | Camera | RA (deg) | Dec (deg) | Error E, N (") | S/N | Grade |
|---|---|---|---|---|---|---|---|
| 2004-12-15 11:03:32 | 645 | SDSS  | 179.169585 | +28.934457 | 0.09, 0.09 | 12.4 | holds |
| 2010-02-21 14:48:04 | F51 | Pan-STARRS  | 185.547004 | +27.814575 | 0.09, 0.08 | 7.5 | holds |
| 2011-03-25 11:33:13 | F51 | Pan-STARRS  | 186.324568 | +27.701042 | 0.12, 0.09 | 5.7 | threshold |
| 2012-03-14 09:23:58 | F51 | Pan-STARRS  | 187.903942 | +27.169005 | 0.07, 0.06 | 8.9 | holds |
| 2012-04-01 11:44:59 | F51 | Pan-STARRS  | 187.540964 | +27.311611 | 0.05, 0.06 | 9.7 | holds |
| 2014-05-05 06:38:53 | F51 | Pan-STARRS  | 189.662954 | +26.469901 | 0.08, 0.07 | 8.1 | holds |
| 2020-01-04 12:47:28.8 | G96 | Mt Lemmon no filter, 4 images | 199.326312 | +22.187955 | 0.32, 0.32 | 5.7 | holds |
| 2020-04-19 06:43:45.5 | G96 | Mt Lemmon no filter, 4 images | 198.150285 | +23.304582 | 0.27, 0.27 | 7.6 | holds, brightness off |
| 2020-05-18 06:42:06.5 | G96 | Mt Lemmon no filter, 4 images | 197.631520 | +23.324252 | 0.26, 0.26 | 7.0 | holds |
| 2020-06-13 05:58:28.3 | G96 | Mt Lemmon no filter, 4 images | 197.343205 | +23.172857 | 0.30, 0.30 | 5.7 | one code |
| 2020-12-23 13:09:33.7 | G96 | Mt Lemmon no filter, 4 images | 200.541299 | +21.516575 | 0.36, 0.36 | 5.1 | one code |
| 2021-03-11 08:37:40.3 | G96 | Mt Lemmon no filter, 4 images | 200.267118 | +22.399554 | 0.34, 0.34 | 5.7 | one code |
| 2021-04-05 08:03:00.5 | G96 | Mt Lemmon no filter, 4 images | 199.796670 | +22.641170 | 0.26, 0.26 | 6.8 | holds |
| 2021-04-18 09:02:09.9 | G96 | Mt Lemmon no filter, 4 images | 199.532662 | +22.721146 | 0.30, 0.30 | 6.3 | holds |
| 2021-06-01 05:45:36.8 | G96 | Mt Lemmon no filter, 4 images | 198.798663 | +22.696170 | 0.31, 0.31 | 5.0 | threshold |
| 2025-01-02 12:44:16.4 | G96 | Mt Lemmon no filter, 4 images | 205.888559 | +19.134003 | 0.30, 0.30 | 5.7 | one code |
| 2025-03-23 10:39:15.1 | V00 | Bok no filter | 205.451312 | +20.039496 | 0.12, 0.12 | 11.6 | holds (changed rule) |
| 2025-03-23 10:50:41.0 | V00 | Bok no filter | 205.451160 | +20.039514 | 0.11, 0.11 | 11.9 | holds (changed rule) |
| 2025-03-23 10:58:45.2 | V00 | Bok no filter | 205.451057 | +20.039651 | 0.12, 0.12 | 10.0 | holds (changed rule) |
| 2025-03-23 11:06:50.0 | V00 | Bok no filter | 205.450980 | +20.039695 | 0.12, 0.12 | 10.7 | holds (changed rule) |
| 2026-04-12 07:53:44.6 | G96 | Mt Lemmon no filter, 4 images | 206.419383 | +19.553502 | 0.39, 0.39 | 5.3 | holds |
| 2026-05-31 07:24:14.3 | V00 | Bok no filter, 4 images | 205.515320 | +19.632798 | 0.21, 0.21 | 6.4 | holds (changed rule) |
