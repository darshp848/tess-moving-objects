# N1: outside review, 24 December 2026, 17:08 to 18:10 UTC

Reviewer did none of the N1 work. Task: break "confirmed from the ground, no known match in the lists checked".
Scripts, logs and pictures: `results/records/review_n1/`. Nothing was sent to anyone. No login was used.
Order of work: only the measured places and exposure numbers were taken from `n1_rules.txt`; `n1.md` was read after my CFHT measurement and my orbit fit were done.

## Verdict
**I could not break it.** The source in the CFHT frames of 13 and 14 December 2009 is there, is star-like, moves at the stated rate inside each night, is absent at the same sky place on the other night, and lies where the TESS + ZTF orbit puts it. No catalogued object matches in the lists I checked on this date. "Confirmed from the ground" holds by the wording of `CLAUDE.md` and of rule C2. The words "no known match in the lists checked" hold too. Nothing here says that nobody else has seen it.

Three numbers in `n1.md` and `STATUS.md` need a correction (last section). One weak point stays: the orbit error (a +- 0.001 au) rests on the ZTF stacks, and I repeated one ZTF season of eight (S/N 24.1 at the exact place, controls 4.1 at most).

## 1. CFHT MegaCam, 13 and 14 December 2009 (own download, own tie, own photometry)
- 20 cutouts (4 arcmin radius) from CADC, exposures as listed. Header: PI Yuji Urata, run 09BT04, target `GRB091208B`. This is follow-up of a gamma-ray burst, not a search for moving objects. The MPC isolated tracklet file has no line at the place on those nights (section 4).
- Tie: `sep` detections, affine fit per chip and frame to Legacy Surveys DR10 PSF sources moved to 2009.95 with their Gaia proper motions. 5 to 70 stars per chip, rms 0.01 to 0.10 arcsec per axis. Gaia DR3 stars moved to epoch (not used in the fit) lie within 0.05 arcsec in the mean. Header WCS is 15 to 23 arcsec off, as the helper wrote.
- Photometry: aperture radius = star FWHM, local sky ring, zero point from Legacy r or z PSF stars in the same frame (scatter 0.05 to 0.09 mag).

| | 13 Dec r | 14 Dec r | 13 Dec z | 14 Dec z |
|---|---|---|---|---|
| Frames with the source | 5 of 5 | 5 of 5 | 4 of 5 (one at the chip edge, not measured) | 5 of 5 |
| S/N per frame (formal) | 20 to 24 | 21 to 26 | 8 to 11 | 13 to 14 |
| My place minus the helper's r place moved at -85, -21 arcsec/day (E, N arcsec) | -0.07, -0.04 | -0.08, -0.02 | 0.00, +0.01 | -0.11, -0.01 |
| Motion inside the night, first to last frame (E, N arcsec) | -1.02, -0.22 | -0.92, -0.21 | -0.97, -0.23 | -0.93, -0.21 |
| Expected from -85, -21 arcsec/day | -0.90, -0.22 | -0.91, -0.22 | -0.91, -0.22 | -0.90, -0.22 |
| Rate fit (arcsec/day E; N) | -90 +- 7; -19 +- 4 | -83 +- 4; -20 +- 2 | -88 +- 6; -21 +- 1 | -86 +- 5; -18 +- 3 |
| Magnitude (Legacy stars) | r 22.60 | r 22.56 | z 22.33 | z 22.20 |
| Half-light width / stars | 0.74 to 0.86 | 0.86 to 0.91 | 0.64 to 0.68 | 0.75 to 0.87 |
| Same sky place, other night, S/N per frame | 0.0, -0.3, 0.1, 0.1 (one frame at chip edge) | 0.9, **5.0**, -0.2, -1.1, 0.1 | -0.6, -1.1, -0.6, 1.1 | 2.4, -0.5, -1.0, 1.3, -1.1 |
| 5 sigma depth of one frame | r 23.9 to 24.2 | r 23.7 to 24.1 | z 23.1 to 23.2 | z 22.8 to 22.9 |

- The 5.0 is one pixel at 31 sigma in frame 1147814 (half-light radius 0.5 px, stars 1.85 px): a cosmic ray. It is not in the other four frames.
- From night to night the source moves -81.58 E, -20.86 N arcsec in 0.9531 d, that is -85.6, -21.9 arcsec/day (z: -85.7, -21.9).
- The 13 December place is 14 pixels from the edge of chip 35 in frame 1147815 (5 pixels from the masked rows). The source is seen there too; the same chip place on 14 December (frame 1148017) is empty. The width ratios below 1 come from the faint-source bias of the half-light radius; a cosmic ray gives 0.26.
- Stamps: `cfht_r.png`, `cfht_z.png` (a blank panel means the place is within 40 pixels of the chip edge in that frame).

**Chance pairing.** A blind search for any straight mover up to 2000 arcsec/day in the r frames (first and last frame, at least 2 of 3 middle frames, no static source on the other night or in Legacy) finds 2 movers on each night: N1, and one other object per night (-131, -195 and +333, -498 arcsec/day; two different asteroids). So about 1 unrelated mover per night in 0.013 square degrees to r about 23.8. The 95% region of the prediction is about 244 square arcsec, so an unrelated mover falls in it with chance 1.5e-3. It must then show a one-day shift equal to the orbit's within 0.5 arcsec in both axes. The two other movers differ from that shift by 100 to 600 arcsec. With shifts spread over +-150 arcsec the chance is about 1e-5, in all about 2e-8. If all movers were within +-30 arcsec/day of rest it is still 4e-7. Note: the field was 131 degrees from the Sun, where main-belt asteroids pass their stationary points, so slow motion alone proves nothing: Horizons puts 14 catalogued asteroids slower than 6 arcsec/h within 30 arcmin of the place on that night (section 4), about 18 per square degree, and N1 moved at 3.7 arcsec/h. With three times that density for uncatalogued ones, a slow asteroid falls in the 95% region with chance 1e-3, and its one-day shift (spread over +-138 arcsec) matches within 0.5 arcsec with chance 1e-5: again about 1e-8. The match in place and in shift is what counts, not the slow motion. These are orders of magnitude.

## 2. Orbit (own n-body: Sun and eight planets at DE440s places, DOP853; no code of `search/orbit.py`)
Inputs: the helper's ten TESS track points (error 11.6 arcsec each), my four CFHT places (0.10 arcsec). Elements are heliocentric, ecliptic J2000, osculating at JD 2458855.0 TDB.

- **CFHT left out.** The helper's `n1_orbit3` (TESS + ZTF, made before the CFHT pixels) moved with my integrator: my places minus prediction +20.85 E, +21.59 N (13 Dec) and +21.00 E, +21.72 N (14 Dec). Error ellipse from its covariance: 26.3 x 0.41 arcsec at PA 45. That is 30.0 arcsec along (1.14 sigma) and -0.44 arcsec across (1.0 sigma). The helper's numbers are right.
- **ZTF left out (fit B: TESS + CFHT).** chi2 1.67 for 28 numbers, 6 free. a 27.118 +- 0.150, e 0.4510 +- 0.0028, i 24.8870 +- 0.0013, node 25.5998 +- 0.0023, peri 75.262 +- 0.077, M 0.555 +- 0.022, q 14.888 +- 0.008. CFHT residuals at most 0.05 arcsec, TESS at most 5.7 arcsec. The helper's `n1_orbit4` lies 1.9 sigma from this in a, and in one direction only (along the track). At the ZTF dates orbit4 minus B is +19 arcsec (Dec 2018, 1.7 sigma), +0.9 (Jan 2020), -15 (Mar 2020), +2.7 (Dec 2020), -2.0 (Jan 2022) along the track and at most 2.8 arcsec across (0.8 sigma). So the ZTF stacks sit on an orbit that TESS + CFHT alone allow, but B is too loose (4 to 12 arcsec) to test them sharply.
- **One CFHT night left out of B.** 13 Dec kept: 14 Dec is predicted within 0.12 E, 0.10 N arcsec (1 sigma 0.53 x 0.09). 14 Dec kept: 13 Dec within 0.12, 0.13.
- **TESS left out.** `n1_orbit4` against my CFHT places: -0.17, -0.09 and 0.00, +0.05 arcsec. The two nights disagree with the ZTF-based orbit by 0.2 arcsec in their one-day shift, about 1.5 sigma for a 0.1 arcsec error. A fit to CFHT + four pseudo-places from the helper's ZTF orbit (not my ZTF measurement) passes the ten TESS points within 6.1 arcsec, chi2 1.1 for 20 numbers.
- State of B (barycentric ICRF, au, au/day): -2.645825357884, 9.802037246100, 10.901827773280, -0.005210219371, -0.001334268910, 0.000001186122.

## 3. ZTF, one season (Oct 2020 to May 2021)
Place: `n1_orbit4` moved with my integrator, seen from Palomar at each mid-exposure. Images: 100 deepest of the season (limit 20.3 or fainter, at most 4 per night and filter; 54 g, 46 r), my own cutouts of the difference images through the loader `tools/b/ztf_stack.load`, my own sum. 84 loaded, 79 kept after a noise check.
- S/N at the exact place **24.1**, and that is the highest pixel of the 111 x 111 arcsec map (offset 0, 0). In units of the control scatter (1.06): 22.8. The helper has 21.7 for this season.
- Controls: 12,004 map places farther than 10 arcsec: highest 4.14. Motion destroyed (each image moved 15 to 40 arcsec at random, 200 draws): highest 3.54.
- Halves by date 15.3 and 18.8; g alone 13.5, r alone 20.0; 76 of 79 images positive; no image has more than 2.3% of the weight. Mixed-filter magnitude about 21.9.
- So this season is real at the place the orbit gives. The image list (names, times, depths) is the helper's saved IRSA list, because my IRSA list queries did not answer in 5 minutes.

## 4. Known object? (24 December 2026)
- **MPCORB** file fetched today 15:02 UTC, 1,603,986 orbits, newest last-observation date 2026-12-24. By elements (a 20 to 34, e 0.30 to 0.60, i 19 to 31): 42 orbits, none in the N1 plane. The closest in shape is 2014 UJ225 (a 23.4, e 0.384, i 21.3, node 18.9, H 10.4; 8 oppositions): i differs by 3.6 degrees and node by 6.7, with N1's i known to 0.001. Same plane (i within 1, node within 5 degrees, a > 8): 7 orbits, all with a of 42 to 69. By two-body place, the nearest orbit with a > 6 au or e > 0.9 (10,347 orbits) on five dates: 2009-12-14: 2015 VX164 at 0.24 degrees (a 39.6, i 16.9, 26 au from Earth, against 17.5 au for N1; 14 arcmin is far outside its error); 2015-01-15: 3.3 degrees; 2020-01-07: 3.2; 2022-01-14: 4.7; 2026-12-24: 2.2. No distant orbit follows N1. Nearer orbits are main-belt asteroids on single dates.
- **JPL sb_ident**, 0.5 x 0.5 degree box. 2020-01-07: 4 objects, nearest 312 arcsec, all at 29 to 38 arcsec/h. 2026-12-24: 7 objects, nearest 2010 LK26 at 178 arcsec (V 23.8, 18 arcsec/h, main belt); the slow ones are main-belt asteroids 15 to 20 arcmin away. **2009-12-14 (site 568): no answer, two read timeouts of 290 s**, as the helper found.
- **Replacement for 2009: JPL Horizons, object by object.** Every MPCORB orbit whose two-body place on that night is within 4 degrees of the CFHT source (V < 25 inside 1.5 degrees, V < 24.3 from 1.5 to 4 degrees): 5,113 objects, each asked from Horizons for 2009-12-14 05:28 UTC at site 568; all answered. **None within 120 arcsec.** Nearest: (368848) 2006 EF60 at 389 arcsec, 2015 HK415 at 397, (645079) 2007 EO29 at 436, all moving 7 to 9 arcsec/h. 2015 VX164 is 15.5 arcmin away at V 24.7. Limit of this check: two-body places are off by 0.5 degrees in the median over 17 years; of the objects truly within 1 degree, 68% were selected inside 1.5 degrees, 27% from 1.5 to 3 and 5% from 3 to 4, so a few percent beyond 4 degrees are missed. Comets and objects absent from MPCORB are not covered for this date.
- **MPC isolated tracklets**, file with lines up to 2026-12-23 (8,922,938 lines): no observation within 60 arcsec of the orbit4 place at its own time, 2000 to 2026. Around my looser orbit B (up to 3 sigma along the track): 2 lines of site 645 from September 2000, 516 arcsec away, not a match.
- **Worker D's `supp.json`** (30,731 orbits: SkyDex with the GCT list and Sky-Hunt links, Giorgi, JPL extras): 85 orbits within 2 degrees in i and 8 in node: a is 5 to 10 au (52, mostly Jupiter Trojans) or 39 to 71 au (33); none between. Within 0.5 degrees in i and 2 in node: one Jupiter Trojan. Of 52 with a 20 to 34, e 0.30 to 0.60, i 19 to 31, the nearest node belongs to 2026 DP89 (a 33.8, e 0.35, i 28.1, H 7.7, 60-day arc): 3.2 degrees off in i and about 2.5 mag brighter, not N1. GCT0088 (a 24.2, e 0.49, i 29.2, node 44) and Y030 (a 26.5, e 0.50, i 20.8, node 172) are different orbits.
- **Han et al. 2026**: only as listed in `LITERATURE.md`; no object at 14 to 18 au with this orbit there.
- **Who took the CFHT frames:** a gamma-ray burst programme (above). No sign that they looked for or reported a moving object.
- If this body had been reported, it would most likely show in MPCORB or in the tracklet file. It shows in neither. I found no known body and no lost arc.

## 5. Rules before results (git log and file times)
| Rule | Commit pushed (UTC) | First pixel file written | Order |
|---|---|---|---|
| Z1, Z2, Z3 | 53381e5, 16:23:06 | ZTF cutouts 16:25:11 | rule first |
| Z4a, Z4b, Z5 | 1480b6e, 16:36:04 | 16:36:25 (Z4a), 16:40:30 (Z5) | rule first, by 21 s |
| Z6a, Z6b, C1 | 198f292, 16:40:20 | CFHT u 16:40:42; Z6a 16:49:50; Z6b 17:00:47 | rule first, by 22 s |
| C2 (CFHT r) | 2601158, 16:48:06 | r cutouts 16:48:14 | rule first, by 8 s |
| C3a, C3b | 88d7b79, 16:57:06 | z cutouts 16:57:16; BASS 17:14:46 | rule first, by 10 s |
| Z7 | 8e784b5, 17:04:44 | 17:16:36 | rule first |

All six commits are on `origin/lead`. File times are the last write, so they cannot show an earlier look; image lists and headers were read before some rules, as the rules say. Departures stated in `n1_rules.txt`: Z5 used up to 200 images where the text said 90; the C2 star tie was rewritten after one chip was looked at (commit ac49361, 16:53:31, before the search). C1 failed and Z2 failed; both are reported.

## What I did not check
- The BASS nights of December 2018 and the CFHT u frames of 2020.
- ZTF seasons other than the one above, and my own IRSA image list.
- The TESS peaks themselves; the ten TESS points are the helper's.
- SkyBoT, MPChecker, NOIRLab archive (no answer from this machine; not worked around). MPEC texts, embargoed lists, Pan-STARRS and SDSS images. JPL comets apart from the two sb_ident dates that answered (2020, 2026). JPL sb_ident for 2009 (timed out; replaced by Horizons with the limit given in section 4).
- The chance estimate uses two unrelated movers; it is an order of magnitude.

## Sentences to correct
The lead took points 1 to 6 into `n1.md` and `STATUS.md` in commit 5acf306 (17:50 UTC), after reading the draft of this file. They are kept here as the record.
1. `n1.md`, Brightness: "CFHT 2009: z 22.6 to 22.9 (header zero point, not checked)". Against Legacy z stars it is z 22.33 (13 Dec) and 22.20 (14 Dec), so r - z is about 0.3 to 0.4.
2. `STATUS.md`, N1 row: "r 23.2". It is r 22.6 against Legacy stars (mine 22.60 and 22.56; `n1.md` says 22.66).
3. `n1.md`, Orbit: "26.828 +- 0.001" is formal and rests on the ZTF stacks. Without ZTF (TESS + CFHT) a is 27.12 +- 0.15, 1.9 sigma away.
4. `n1.md`, "Crossing asteroid": on 13 and 14 December 2009 the field was 131 degrees from the Sun, near the stationary points of main-belt asteroids, so the slow motion alone does not rule one out; the place and the one-day shift do (chance about 1e-7 or less).
5. `n1.md`, Not checked: "JPL for 13 December 2009 (timed out)" and "No independent reviewer has repeated this".
6. `n1.md`, table: the 13 December z row rests on 4 measurable frames in my reduction, and one 13 December r frame has the source 14 pixels from the chip edge.
7. Still open in `n1.md`, Known-object checks: add the Horizons result for 14 December 2009 (5,113 catalogued objects, none within 120 arcsec, nearest 389 arcsec), with its limit (two-body pre-selection out to 4 degrees, comets not covered).
