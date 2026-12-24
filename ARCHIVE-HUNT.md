# Archive hunt: nights that show each object alone

Session A, branch `archive-hunt`, 24 December 2026. Private. Nothing was sent, posted or submitted.
**DRAFT, written 14:42 UTC. Lists marked (running) are not finished.**

## Answer
| Object | Nights that show it alone | Best single images | Where the positions are |
|---|---|---|---|
| **S17 object** (S17 1-3, 955_1606), 23.5 au, r 21.9 | **27 nights, 2009 to 2024**: 2 SDSS, 11 Pan-STARRS, 9 ZTF, 5 DECam | S/N 16 (SDSS 2009), 17, 21, 10, 13, 17 (DECam 2018 to 2024); four Pan-STARRS nights have two images each | `results/followup/s0017_1_3_955_1606_single_nights.md` |
| **Peak 4** (S19 1-4), 35.3 au, r 22.35 | **7 nights, 2010 to 2022, all weak** (S/N 5.1 to 6.2): 5 Pan-STARRS, 2 ZTF. Four of them are safe enough to use | none: only stacks of one night | `results/followup/peak4_single_nights.md` |
| **Peak 3** (S23 1-2), 42 au, r 22.4, outside DECam and CFHT | **6 nights, 2004 to 2014**: 1 SDSS, 5 Pan-STARRS | S/N 12 (SDSS 2004), up to 7.8 in Pan-STARRS; three nights have two images each or more | `results/followup/peak3_single_nights.md` |

Each object's nights fit one orbit:
- S17 object: chi2 51 for 54 numbers. a 33.28 au, e 0.364, i 38.72 deg.
- Peak 4: chi2 8.7 for 14 numbers. a 39.18 au, e 0.103, i 16.80 deg.
- Peak 3: chi2 19.7 for the 11 DECam positions and the six nights together (12.8 without the six).

**The S17 object no longer depends on stacks of many nights.** It is confirmed from the ground by three cameras. Two codes measured the DECam nights and agree within 0.03".
**Peak 4 stays the weak case for single nights.** Every one of its nights is near the limit. Two were marked down by session R's code, and no image from a larger telescope was found.
**But the object itself is well supported.** The 13 Pan-STARRS nights that did not pass were never used in the orbit. Added at the exact place the orbit gives, with stars subtracted, they reach S/N 12.1 where 11.1 is expected, at 1.09 +- 0.09 of the expected brightness.

## What makes the S17 case strong
- An orbit fitted without any DECam image predicts the five DECam places to 0.06" to 0.4".
- An orbit fitted without ZTF predicts the 2019 ZTF places.
- 0 of 1000 shifted places pass in each DECam image of 2018 with that small ellipse. 0 of 50 on each Pan-STARRS night. 0 of 15,200 on the ZTF nights.
- Nothing fixed lies at any of the 27 places (deep Pan-STARRS stacks, S/N 2.8 or less).
- Four known asteroids on the same DECam chips lie within 0.08" of their JPL places. So the image times and the star tie are right.
- It moves between two images of the same night as the orbit says (four Pan-STARRS nights).

## What is weak or not settled
- **Peak 4, night by night.** With the stars subtracted (second method), 2010-11-07, 2011-10-23 and 2013-11-28 hold at S/N 5.3 to 5.6. 2012-12-31 and 2013-01-01 drop to 4.5 and 4.7. 2012-12-31 is the weakest: 9 of 600 empty places do as well. 2011-10-23 has S/N 4.7 in session R's code. The two ZTF nights are the best 2 of 32 and read 1.6 to 1.7 times too bright: noise helped them over the line.
- **Peak 4, single images.** One Pan-STARRS image reaches S/N 5.4, but 5% of empty places in this crowded field do the same. It is not counted.
- **Las Cumbres series of peak 4** (58 images, 2021-12-29 to 2022-01-05). The Tenerife part gives S/N 5.1 where 5.1 was expected. One block from McDonald holds star light that is not explained. It is a stack over several nights, so it gives no usable position.
- **S17 object:** 2010-11-23 fails on width. 2012-11-02 and 2013-09-09 are 1.4 to 1.6 sigma fainter than expected.
- **Controls** in the first DECam searches, SDSS and ZTF did not go through every cut the real detections did. Their counts are upper limits.
- **SDSS positions** come from the SDSS tables, tied again to Gaia. The images of 2009-11-10 were not looked at.
- Two entries in `RULES.txt` were changed after a first run (star places in the crowded field; star matching for eight Las Cumbres frames), and one entry about the CFHT images had a wrong time and was corrected. All are marked there.

## Archives searched
Lists by orbit cover 2000 to 2026 unless a line says otherwise. "Shallow" means an expected S/N below about 3.

| Archive | S17 object | Peak 4 |
|---|---|---|
| CADC moving-object search (SSOIS), final orbits | see the cameras below | see the cameras below |
| DECam | 5 nights pass. 2014-08-13, 2017 (4 nights), 2018-10-07, 2018-11-11: off the chips, on a star or galaxy, or in a gap. 2024-09-08: cloud | none |
| Pan-STARRS1 g r i z | 28 nights listed, 11 pass | 32 nights listed, 5 pass |
| Pan-STARRS1 y (30 to 80 s) | 9 nights, shallow, not measured | 14 nights, shallow, not measured |
| SDSS | 2009: 2 scans pass. 2006-05-27: place between the camera columns | 2005-12-06: place just off the chip |
| ZTF | 38 best nights stacked, 9 pass | 33 best nights stacked, 2 pass |
| CFHT MegaCam | u, 80 s: on a chip in 3 single images, S/N 0.3, 1.2, 2.8. CaHK 2018-12-12: shallow | none |
| Subaru HSC (SMOKA, asked directly, 2014 to 2026) | **Four images hold the place on a chip: 2020-10-23 z (30, 30, 120 s) and 2019-12-31 i2 (5 s). Expected S/N about 15 to 40 each. Wanted, account needed** | none |
| Subaru Suprime-Cam 2000 to 2017, MOIRCS 2005 to 2026 (SMOKA, asked directly; control field COSMOS 2004 gives 869 frames) | none | none |
| Kiso Schmidt KWFC 2012 to 2026 (SMOKA) | none (one 10 s frame 1.45 deg away) | none |
| Las Cumbres | 10 to 14 s frames only: shallow | 58 frames, see above |
| ESO (raw frames) | only EFOSC 2026-11-09, 0.49 deg away | WFCAM J H K, 10 s frames of 2012 and 2009: shallow |
| Gemini | none | none |
| Hubble (ESA list) | none within 6' | (running) |
| Spitzer (seen from Spitzer itself) | (running) | (running) |
| Keck: LRIS, DEIMOS, ESI, NIRC2, MOSFIRE, NIRSPEC | (running) none so far within 0.09 deg | (running) none so far |
| Isaac Newton WFC, William Herschel | (running) | (running) |
| KPNO (NEWFIRM, Mosaic, 90Prime) | none | NEWFIRM J H Ks, 10 s frames, 2013-11-20: shallow |
| WISE, ESA survey cameras (0.45 to 0.7 m), Tautenburg, ALMA | listed by CADC; shallow or pointed at the Sun and planets | the same |

Peak 3's own table of archives is in `results/archive/peak3/RESULTS.md`.

## Known objects
- None of the 11 objects and 8 candidates of Han et al. 2026 (arXiv 2611.18452, table "New TNOs and candidates") has the orbit of any of the three. TESS TNO-9 comes near peak 4 in two numbers (a 39.2 au and i 16.7 deg against 39.2 to 39.4 and 16.8), but it is 31 au away with e 0.24, against 35 au and e 0.10, and it was seen in Sectors 67 and 94, in another part of the sky.
- MPC and JPL lists, and the MPC file of isolated tracklets: no object on these orbits (S17 object and peak 4, 24 December 2026).
- SkyBoT, 180" around each night: (running)

## Not checked
- Subaru pixels. An account is needed, and none was made. Exact frames are in `WANTED.md`.
- Images that belong to a private group, and photographic plates.
- TNG, Nordic Optical Telescope, Calar Alto, GTC, LBT, Kiso and other smaller archives, unless CADC lists them.
- CADC's own places were up to 40" away from ours. An image that holds the object only at its very edge can be missing from its list.
- Pan-STARRS images after 2014 are not public as single images.
- Colours and rotation of the S17 object.
- The tables of other sessions, unless named here.

## Files
- Rules, predicted places and results with their times: `results/archive/RULES.txt`.
- Positions: `results/archive/s17_positions.json`, `p4_positions.json`, `peak3/results.json`.
- Orbits with covariance: `s17_orbit8.json`, `peak4_orbit3.json`, `peak3_orbit.json` (DECam only) in `results/archive/`.
- Programs: `tools/archive/`.
