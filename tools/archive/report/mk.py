import datetime; T=open('/tmp/claude-0/s/710951617327/scratchpad/tables.md').read().replace('\n### S17','### S17',1)
t=datetime.datetime.utcnow().strftime('%H:%M')
s=f'''# Archive hunt: nights that show each object alone

Session A, branch `archive-hunt`, 24 December 2026, written {t} UTC. This session sent nothing to anyone. The owner sent 11 DECam positions of peak 3 to the Minor Planet Center on 24 December 2026, no answer yet; nothing of the S17 object or peak 4 was sent.
In `FINDINGS.md` on `main` these are A2 (S17 object), A3 (peak 4) and A1 (peak 3).
All measurements and checks here were made by AI agents. No astronomer has reviewed them.

## Answer
| Object | Nights that show it alone | Best single images | Status |
|---|---|---|---|
| **S17 object** (S17 1-3; 955, 1606), r 21.9 in 2018 | **27 nights, 2009 to 2024**: 2 SDSS, 11 Pan-STARRS, 5 DECam, 9 ZTF | S/N 16 (SDSS 2009), 17, 21, 10, 13, 17 (DECam 2018 to 2024). 12 single Pan-STARRS images on 8 nights | Confirmed from the ground by three cameras |
| **Peak 4** (S19 1-4), r 22.35 | **7 nights, 2010 to 2022, all weak** (S/N 5.1 to 6.2): 5 Pan-STARRS, 2 ZTF. **Three hold in every check of this session** (2010-11-07, 2011-10-23, 2013-11-28) | none, only stacks of one night | The object is well supported. Its single nights are at the limit |
| **Peak 3** (S23 1-2), r 22.4, outside DECam and CFHT | **6 nights, 2004 to 2014**: 1 SDSS, 5 Pan-STARRS | **S/N 10 to 12 in each of four Bok images of 23 March 2025**; 12 (SDSS 2004); up to 7.8 in Pan-STARRS | Confirmed earlier with DECam; the arc now runs from 2004 to May 2026 |

No image of peak 4 from a larger telescope was found in any archive that could be asked.

| Object | Fitted | chi2 / numbers | a (au) | e | tilt (deg) | Distance from the Sun |
|---|---|---|---|---|---|---|
| S17 object | 33 nights | 64.9 / 66 | 33.280 | 0.364 | 38.72 | 23.5 au in 2019, 26.2 au now |
| Peak 4 | 10 nights and the ZTF orbit | 14.8 / 20 | 39.183 | 0.103 | 16.80 | 35.3 au in 2019, 35.2 au now |
| Peak 3 | 11 DECam images and 19 nights | 37.7 / 60 | 45.687 | 0.164 | 27.88 | 42.2 au in 2020, 41.3 au now |

## Mt Lemmon, Bok and Spacewatch survey images (NASA Planetary Data System, CATCH service)
MTLEMMON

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
| Spitzer (seen from Spitzer, 2003 to 2020) | none within 12' (10 of 300 queries failed) | list asked, archive did not answer |
| Keck LRIS, DEIMOS, ESI, NIRC2, MOSFIRE, NIRSPEC | none within 5' (all 27 yearly lists answered) | none within 5' (all 27 yearly lists answered) |
| Isaac Newton WFC; William Herschel ACAM and prime focus | none; nearest frame 0.58 deg | none; nearest frame 0.48 deg |
| KPNO (NEWFIRM, Mosaic, 90Prime, 2.1 m) | none | NEWFIRM J H Ks, 10 s, 2013-11-20: shallow. 2.1 m 2012-10-02: 0.75 deg away |
| Rubin Observatory alerts of 2026 (Fink service) | no alert within 1 deg of the path: no data there | the same |
| Mt Lemmon G96 1.5 m, 4 x 30 s a night, no filter (Catalina Sky Survey, 2019 to 2026) | 52 nights hold it, see above | 37 nights hold it, see above |
| Bok 2.3 m (Catalina, 2025 and 2026) | 2 nights, S/N 5.5 and 7.0 at the place, not counted (see its page) | none |
| Spacewatch 0.9 m (2003 to 2016) | 2 nights, 2010-06-09 and 2014-05-31 | none |
| Palomar Transient Factory (PTF, IRSA) | list asked, archive did not answer | the same |
| WISE, Tautenburg, ALMA, small ESA telescopes (0.45 to 1 m) | shallow, or pointed at something else | the same |

**Peak 3 outside DECam and CFHT:** its own table is in `results/archive/peak3/RESULTS.md`. Subaru HSC holds it on 2018-01-11 (g, 120 s) and 2025-05-05 (g, 60 s) with expected S/N of about 25 and 15 (account needed). Added since: no Suprime-Cam image; Isaac Newton WFC has 9 R images of 90 s from May 2014, but the place is 19.6' north of the centre of a 34' field, so just outside; Kiso KWFC has 13 images of 300 s from 2013-02-11 with an expected S/N of about 1 each (pixels not asked for).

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
- Two Mt Lemmon nights of peak 3 (2022-06-06, 2025-03-22: too few images of other nights; on 2023-05-13 a bright star covers the place), one of peak 4 (2020-12-18) and one of the S17 object (2025-11-14) could not be measured. Nights with a star at the place, or with no known asteroid in place, are listed on the three pages and are not counted.
- Who may send in positions measured on Catalina images, and in which form. The images are public; they are the work of the Catalina Sky Survey (University of Arizona).

## Mistakes made and corrected on the way
- The 5 s Subaru image of 2019-12-31 was first called too shallow. Wrong for an 8.2 m telescope.
- SkyBoT sometimes answers "nothing" or names a wrong object. One such answer put 2022 UD86 130" from the S17 object on 2018-10-13; JPL has it 60 deg away. All nights were asked again with a circle wide enough to always hold known asteroids.
- One entry in `RULES.txt` about the CFHT images had a wrong time. It is corrected there.
- The first run of the star match failed for eight Las Cumbres frames (see above).

## The positions
RA and Dec are J2000 (ICRS), tied to Gaia DR3 moved to the date. Errors are 1 sigma. "Holds": passes in every check of this session. "Holds, brightness off": S/N 5 or more in two codes, but the second code finds it 2.3 to 2.7 sigma brighter or fainter than expected, outside its own limit. "Threshold": passes the rule, but another measurement puts it just below, or it passes a cut narrowly. "Weak": one-night ZTF stack, chosen as the best of many nights. "One code": measured only with this session's program. "Holds (changed rule)": S/N 5 or more in two codes, but it passes only with the change of the rule made after its first reading.

{T}'''
open('/home/user/tess-moving-objects/ARCHIVE-HUNT.md','w').write(s)
