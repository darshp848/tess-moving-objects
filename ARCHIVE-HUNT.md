# Archive hunt: nights that show each object alone

Session A, branch `archive-hunt`, 24 December 2026, written 17:33 UTC. This session sent nothing to anyone. The owner sent 11 DECam positions of peak 3 to the Minor Planet Center on 24 December 2026, no answer yet; nothing of the S17 object or peak 4 was sent.
In `FINDINGS.md` on `main` these are A2 (S17 object), A3 (peak 4) and A1 (peak 3).
All measurements and checks here were made by AI agents. No astronomer has reviewed them.

## Answer
| Object | Nights that show it alone | Best single images | Status |
|---|---|---|---|
| **S17 object** (S17 1-3; 955, 1606), r 21.9 in 2018 | **33 nights, 2009 to 2024**: 2 SDSS, 11 Pan-STARRS, 5 DECam, 9 ZTF, 6 Mt Lemmon | S/N 16 (SDSS 2009), 17, 21, 10, 13, 17 (DECam 2018 to 2024). 12 single Pan-STARRS images on 8 nights | Confirmed from the ground by several cameras |
| **Peak 4** (S19 1-4), r 22.35 | **10 nights, 2010 to 2024, all weak** (S/N 5.1 to 6.2): 5 Pan-STARRS, 2 ZTF, 3 Mt Lemmon. Three of the first seven hold in every check of this session (2010-11-07, 2011-10-23, 2013-11-28) | none, only stacks of one night | **The object is seen by three cameras.** Its single nights are at the limit |
| **Peak 3** (S23 1-2), r 22.4, outside DECam and CFHT | **15 nights, 2004 to 2021**: 1 SDSS, 5 Pan-STARRS, 9 Mt Lemmon | S/N 12 (SDSS 2004), up to 7.8 in Pan-STARRS. Two or more single images on 3 nights | Confirmed earlier with DECam; now an arc from 2004 |

No image of peak 4 from a larger telescope was found in any archive that could be asked.

| Object | Fitted | chi2 / numbers | a (au) | e | tilt (deg) | Distance from the Sun |
|---|---|---|---|---|---|---|
| S17 object | 27 | 51.0 / 54 | 33.280 | 0.364 | 38.72 | 23.5 au in 2019, 26.2 au now |
| Peak 4 | 7 and the ZTF orbit | 8.7 / 14 | 39.184 | 0.103 | 16.80 | 35.3 au in 2019, 35.2 au now |
| Peak 3 | 11 DECam images and 6 nights | 19.7 / 34 | 45.69 | 0.164 | 27.88 | 42.2 au in 2020, 41.3 au now |

## Mt Lemmon, Bok and Spacewatch survey images (NASA Planetary Data System, CATCH service)
The rule was pushed first (`RULES.txt`, 15:55 UTC), then tested on five known distant objects, then used. One night is four images of 30 s without a filter. A night passes alone at S/N 5 or more inside a circle of 1.0" (1.25" for peak 4), with at most 10 of 1000 empty places as good, nothing fixed at the place on other nights, a star-like width, and S/N 3.5 left without its best image.
- **S17 object**: 43 usable nights. The light at the exact predicted places, added without any search, gives **S/N 24.8** where 26.3 is expected (0.94 ± 0.04 of the expected brightness; 43 of 43 nights positive). Of 545 shifted sets, none do as well (highest 5.2). **6 nights pass alone:** 2020-10-23 (S/N 6.9), 2020-11-11 (S/N 5.3), 2021-09-16 (S/N 5.3), 2022-01-06 (S/N 5.6), 2023-09-16 (S/N 6.3), 2023-12-04 (S/N 5.4).
- **Peak 4**: 24 usable nights. The light at the exact predicted places, added without any search, gives **S/N 16.7** where 14.6 is expected (1.15 ± 0.07 of the expected brightness; 24 of 24 nights positive). Of 664 shifted sets, none do as well (highest 3.0). **3 nights pass alone:** 2023-09-22 (S/N 5.2), 2024-10-25 (S/N 5.4), 2024-11-12 (S/N 5.3).
- **Peak 3**: 30 usable nights. The light at the exact predicted places, added without any search, gives **S/N 24.0** where 20.9 is expected (1.15 ± 0.05 of the expected brightness; 30 of 30 nights positive). Of 692 shifted sets, none do as well (highest 8.5). **9 nights pass alone:** 2020-01-04 (S/N 5.7), 2020-04-19 (S/N 7.6), 2020-05-18 (S/N 7.0), 2020-06-13 (S/N 5.7), 2020-12-23 (S/N 5.1), 2021-03-11 (S/N 5.7), 2021-04-05 (S/N 6.8), 2021-04-18 (S/N 6.3), 2021-06-01 (S/N 5.0).
- Tables with every night: at the end of the three pages in `results/followup/`.
- **Known objects first:** outside December 2023 all 6 nights with an expected S/N of 4.5 or more reached S/N 5; 4 of 6 met every condition.
- An independent check with separate code is running.

**The archive's dates are wrong in some months.** The header time of these Mt Lemmon files is off by exactly one day: December 2020 and December 2024 one day too early; December 2021, 2022 and 2023, 22 March 2020 and 12 and 19 March 2024 one day too late. The date in the file name is right. We found it because known objects were missing in December 2023. Proof: with the header time none of 4 known asteroids on each of 7 nights was at its place; with the corrected date 5 of 5 were on 9 of 10 nights. On the tenth, 2020-12-12, a poor night, it was 1 of 5, so that night does not count. The reason for the fault is not known. `css_dates.py` corrects it. Anyone who uses these files should check this. Every night used here was checked with known asteroids (`css_ok.py`, `css_ok2.py`).

**For the other sessions.** This archive is open without an account and gives S/N 3 to 7 per night at V 22 to 22.3, from November 2019 to 2026. `tools/archive/catch.py` makes the list, `css.py` measures.

## The pages with all details
- `results/followup/s0017_1_3_955_1606_single_nights.md`, `peak4_single_nights.md`, `peak3_single_nights.md` (same folder): image names, magnitudes, single images, failures, pictures.
- `results/archive/RULES.txt`: every rule and every predicted place with the time it was written, and the result below it.
- `results/archive/single_nights_all.csv`: the 40 positions below.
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

## What is weak or not settled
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
| Spitzer (seen from Spitzer, 2003 to 2020) | none within 12' (10 of 300 queries failed) | list asked, archive did not answer |
| Keck LRIS, DEIMOS, ESI, NIRC2, MOSFIRE, NIRSPEC | none within 5' (all 27 yearly lists answered) | none within 5' (all 27 yearly lists answered) |
| Isaac Newton WFC; William Herschel ACAM and prime focus | none; nearest frame 0.58 deg | none; nearest frame 0.48 deg |
| KPNO (NEWFIRM, Mosaic, 90Prime, 2.1 m) | none | NEWFIRM J H Ks, 10 s, 2013-11-20: shallow. 2.1 m 2012-10-02: 0.75 deg away |
| Rubin Observatory alerts of 2026 (Fink service) | no alert within 1 deg of the path: no data there | the same |
| Mt Lemmon G96 1.5 m, 4 x 30 s a night, no filter (Catalina Sky Survey, 2019 to 2026) | 52 nights hold it, see above | 37 nights hold it, see above |
| Bok 2.3 m (Catalina, 2025 and 2026) | 2 nights | none |
| Spacewatch 0.9 m (2003 to 2016) | 2 nights, 2010-06-09 and 2014-05-31 | none |
| Palomar Transient Factory (PTF, IRSA) | list asked, archive did not answer | the same |
| WISE, Tautenburg, ALMA, small ESA telescopes (0.45 to 1 m) | shallow, or pointed at something else | the same |

**Peak 3 outside DECam and CFHT:** its own table is in `results/archive/peak3/RESULTS.md`. Subaru HSC holds it on 2018-01-11 (g, 120 s) and 2025-05-05 (g, 60 s) with expected S/N of about 25 and 15 (account needed). Added since: no Suprime-Cam image; Isaac Newton WFC has 9 R images of 90 s from May 2014, but the place is 19.6' north of the centre of a 34' field, so just outside; Kiso KWFC has 13 images of 300 s from 2013-02-11 with an expected S/N of about 1 each (pixels not asked for). In the Mt Lemmon images peak 3 gives S/N 24.0 from 30 nights, see above.

## Known objects
- MPC and JPL lists, the MPC file of isolated tracklets: no object on these orbits.
- SkyBoT, a circle of 0.6 deg around every night: nothing within 3' of the S17 object that is close to its brightness (nearest 2007 BS70, V 20.7, 160" away on 2024-11-09), nothing within 2' of peak 4 (nearest 2017 QA218, V 21.8, 125" on 2013-01-01), nothing within 180" of peak 3 (nearest 2015 MY43, V 22.2, 194" on 2014-05-05). Every circle held known objects, so the service did look. One night of the S17 object (2010-06-29) was not answered.
- Han et al. 2026 (arXiv 2611.18452), 11 objects and 8 candidates: none matches. Their TNO-9 has nearly the a and tilt of peak 4 (39.2 au, 16.7 deg) but is 31 au away with e 0.24, in another part of the sky.
- OrbitSift (Cerati 2026, arXiv 2611.14330v6): none of its 11,018 published positions lies near any of the three. The nearest are 2.1 deg (S17 object), 17 deg (peak 4) and 0.20 deg (peak 3) away.
- Lists held back by their authors were not seen. So "not in the lists asked on 24 December 2026" is all that can be said.

## Not checked
- Subaru pixels. An account is needed, and none was made. Exact frames are in `WANTED.md`.
- TNG, Nordic Optical Telescope, Liverpool Telescope, Calar Alto, GTC, LBT: not asked, unless CADC lists them. Most of their fields are 4' to 10' wide.
- Photographic plates, and images that are still private.
- Pan-STARRS images after 2014: not public as single images.
- CADC's own places were up to 40" away from ours. An image that holds the object only at its very edge can be missing from its list.
- Rotation and colours of the S17 object.

## Mistakes made and corrected on the way
- The 5 s Subaru image of 2019-12-31 was first called too shallow. Wrong for an 8.2 m telescope.
- SkyBoT sometimes answers "nothing" or names a wrong object. One such answer put 2022 UD86 130" from the S17 object on 2018-10-13; JPL has it 60 deg away. All nights were asked again with a circle wide enough to always hold known asteroids.
- One entry in `RULES.txt` about the CFHT images had a wrong time. It is corrected there.
- The first run of the star match failed for eight Las Cumbres frames (see above).

## The positions
RA and Dec are J2000 (ICRS), tied to Gaia DR3 moved to the date. Errors are 1 sigma. "Holds": passes in every check of this session. "Threshold": passes the rule, but another measurement puts it just below, or it passes a cut narrowly. "Weak": one-night ZTF stack, chosen as the best of many nights.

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
| 2023-10-25 03:12:53.8 | W84 | DECam i | 26.089541 | +17.842760 | 0.10, 0.09 | 12.9 | holds |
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

### peak 3

| Middle (UTC) | Station | Camera | RA (deg) | Dec (deg) | Error E, N (") | S/N | Grade |
|---|---|---|---|---|---|---|---|
| 2004-12-15 11:03:32 | 645 | SDSS  | 179.169585 | +28.934457 | 0.09, 0.09 | 12.4 | holds |
| 2010-02-21 14:48:04 | F51 | Pan-STARRS  | 185.547004 | +27.814575 | 0.09, 0.08 | 7.5 | holds |
| 2011-03-25 11:33:13 | F51 | Pan-STARRS  | 186.324568 | +27.701042 | 0.12, 0.09 | 5.7 | threshold |
| 2012-03-14 09:23:58 | F51 | Pan-STARRS  | 187.903942 | +27.169005 | 0.07, 0.06 | 8.9 | holds |
| 2012-04-01 11:44:59 | F51 | Pan-STARRS  | 187.540964 | +27.311611 | 0.05, 0.06 | 9.7 | holds |
| 2014-05-05 06:38:53 | F51 | Pan-STARRS  | 189.662954 | +26.469901 | 0.08, 0.07 | 8.1 | holds |
