# S1 bright: what is it? (worker M's helper, 24 December 2026)

Peak: TESS Sector 1 camera 1 CCD 2, fast range, x 89.7 y 635.1, z 33.1, V about 20.1.
Worker B found the link with the Sector 29 peak (`s0029_1_1_875_edge.md` on `survey-b`). The orbit work here starts from that link.
Rules, with the time of each entry: `m_s1bright_rules.txt`. Numbers: `m_s1bright.json`. Scripts: `code/m_s1bright/`.

## Status: linked candidate, NOT "confirmed from the ground"
- A faint source with diffuse light round it moves along the orbit of the TESS peak on ten public DECam images from seven nights (8 September to 17 October 2017).
- **Doubt 1.** I saw it on these nights before I had a rule for it. The rule written afterwards (TEST G1) needed two images not yet measured there. It was **not passed**: one place is on a chip edge, the other holds a cosmic ray.
- **Doubt 2.** All ground places come from one autumn. No ground image after 2017 that was looked at shows it.
- For it: the chance test with the search over all offsets included (TEST G2) passed, and so did the fixed-source test (TEST G3).
- It looks like an active body (a comet or an active Centaur): the light is spread out. This is a reading of the pictures, not a tested class.
- No catalogued object was found at its place (checked 24 December 2026, list below). That does not show it is unknown.

## Entry by worker M, 18:12 UTC: blind second measurement passed
A second helper with its own code, who had not seen this file, was given 25 sets of places (one true, 24 decoys) and named the true one: statistic 16.7, best decoy 3.9, limit 5.6, rule written before (`m_s1bright_blind/`). **So the moving source in the DECam images is real.** Doubt 1 is answered for the source, not for its link with the TESS peaks. Same images, so not new data. The word stays "linked candidate": the rules of this file that were written before the look were not passed, and no image outside autumn 2017 shows the source.

## Places (DECam, DR10 calibrated chips)
Errors are about 1 sigma per axis. "Core" is the seeing-width magnitude, "5 arcsec" the light inside 5 arcsec radius (neighbours not removed, so rough). O-C is measured minus orbit G2.

| Mid time UTC 2017 | Image | Band | RA | Dec | Error (arcsec) | S/N | Core mag | 5 arcsec mag | O-C E, N (arcsec) |
|---|---|---|---|---|---|---|---|---|---|
| 09-08 00:17:26 | c4d_170908_001556 | z | 312.48316 | -41.86124 | 0.12 | 8.0 | 21.84 | 20.11 | 0.30, 0.14 |
| 09-12 01:41:39 | c4d_170912_014009 | g | 312.29549 | -41.84489 | 0.17 | 6.1 | 23.64 | 22.23 | 0.20, 0.22 |
| 09-12 01:57:14 | c4d_170912_015544 | r | 312.29489 | -41.84486 | 0.13 | 8.9 | 22.70 | 21.49 | -0.10, 0.12 |
| 09-23 00:04:46 | c4d_170923_000316 | z | 311.90069 | -41.74490 | 0.11 | 6.7 | 22.39 | 20.23 | 0.02, -0.13 |
| 09-23 00:55:43 | c4d_170923_005413 | r | 311.89961 | -41.74447 | 0.09 | 10.7 | 22.98 | 21.23 | -0.09, -0.16 |
| 09-24 23:58:05 | c4d_170924_235635 | z | 311.84809 | -41.71785 | 0.17 | 5.6 | 21.95 | 20.16 | 1.05, 1.35 (left out of the fit) |
| 09-25 23:46:34 | c4d_170925_234504 | i | 311.82357 | -41.70400 | 0.10 | 9.5 | 22.58 | 20.73 | -0.33, 0.24 |
| 10-11 00:32:31 | c4d_171011_003101 | g | 311.65644 | -41.42156 | 0.19 | 4.6 | 24.11 | 22.92 | -0.08, 0.47 |
| 10-17 02:06:38 | c4d_171017_020508 | i | 311.69715 | -41.27567 | 0.10 | 8.6 | 22.78 | 21.04 | 0.12, -0.45 |
| 10-17 02:08:38 | c4d_171017_020708 | g | 311.69715 | -41.27555 | 0.19 | 3.9 | 24.50 | 22.47 | 0.08, -0.16 |

Several residuals are 2 to 4.5 times the listed error, so the errors are too small, probably because the source is not a point. The orbit errors below are formal ones times 1.5.
Pictures: `m_s1bright_places.png` (red circle: 5 arcsec round the TEST F place; the source sits near its lower left edge) and `m_s1bright_stack.png`.

## Orbit G2 (both TESS tracks and nine ground places; barycentric, epoch JD 2458337)
a 25.020 +- 0.009 au, e 0.5193 +- 0.0002, i 27.817 +- 0.002, node 77.491 +- 0.007, argument of perihelion 224.95 +- 0.13 deg, q 12.027 +- 0.002 au, distance 12.213 au on 7 August 2018. chi2 51 for 46 to 48 degrees of freedom.
- In this fit the Sector 29 track is off by about 35 arcsec (1.7 TESS pixels). It was allowed a free shift of 30 arcsec, because it runs along the chip edge.
- Sector 1 plus the ground places alone, without Sector 29, predict the Sector 29 track to 72 arcsec, 2.4 sigma along the uncertain direction (chi2 5.4 for 2). That agrees, but not tightly.
- The ground places alone (39 days, only a broad range of distance and radial speed taken from Sector 1) lead to the middle of Sector 1, ten months later, within 124 arcsec; the error there is 108 x 16 arcsec (chi2 5.6 for 2, about 1 in 16 by chance). That agrees, but not tightly. The search region came from the TESS orbit, so this is not a fully separate proof.
- Leaving out one night at a time predicts that night to 0.1 to 1.1 arcsec (24 September: 1.7).
- The code agrees with JPL Horizons to 0.01 arcsec for Chariklo and Bienor on nine dates.

## Tests, in order
| Test | Rule written | Result |
|---|---|---|
| SkyMapper 20 Aug 2018, i and z (5 sigma 19.96, 19.33) | before the look | **Not passed.** Nothing of S/N 5; best 2.0 and 1.1. Too shallow by the rule to count against. A point of i 19.85 would give about 5.5, so this fits a spread-out source better than a point |
| DECam point source, 12 images, window about mag 19 to 22 | before the look | **Not passed on any night.** By that rule it counts against a point source as bright as in TESS |
| Same-night pairs in that window | before the look | None passed |
| TEST E, spread-out source, 5 images | before the look; changed twice after faults in my code, both entries dated | **Not passed.** Little power at 20 arcsec width. Two nights had their best value at the same offset, which led to TEST F |
| TEST F, forced places on six other images | before those places were measured | **Not passed as written.** p < 0.02 on three images from two nights (as asked), but the sum has p = 0.003 and the rule asked for 0.001 |
| TEST G1, two images not yet measured | before the look | **Not passed.** 19 Sep 2017: chip edge. 28 Jun 2019: one source of S/N 18, 1.6 pixels wide where stars are 6.7: a cosmic ray |
| TEST G2, sum over ten images for 289,441 offsets | after the source was seen, before this sum | **Passed.** Found offset 44.8, next offset 15.0. With a wrong shift per image, 200 tries: highest 22.2 |
| TEST G3, same sky place on other nights | after the source was seen, before this check | **Passed.** 9 of 10 places empty (S/N under 3.5 on two or more nights). The 8 September place shows S/N 11.5 on 30 October 2013; not clear |

Why the first search missed it: the core is mag 22 to 24.5, fainter than the window set from the TESS brightness, and the masks of TEST E cut the core out.

Spread of the light (median of nine images): inside 5 arcsec there is 2.78 +- 0.19 times the light inside 1.5 arcsec; stars on the same images give 1.15. Light of neighbours was not taken off, but the median of nine sky places should remove most of it.

In June 2019 no real source was seen. A core of g 23.6 would have given S/N 6, one of g 24.5 only 2.7. The region was 7 x 30 arcsec and one star of mag 17.8 covers part of it.

## Known objects: no match (24 December 2026)
- JPL small-body identification, asteroids to V 26 and all comets, 6 arcmin half width: none at 2017-09-23 00:55 and none at 2018-08-20 11:38 UTC. A 12 arcmin box to V 22.5 on four dates (2018 to 2024) gave only asteroids with other motions, and no comet.
- MPC orbit file: 10,202 orbits with aphelion over 9 au. With q 9 to 15 au and i 24 to 32 deg the nearest orbit pole is 6.6 deg away.
- 3,117 reported orbits: the near poles all have a of about 40 au or more.
- Han et al. 2026 table: only the first rows were read, none near.

## Control
JPL (as seen from the telescope) lists 14 known asteroids brighter than V 21.8 in the box round c4d_170923_005413 (r). Four that fall on DR10 chips were opened. All four are in the source list of the same code, 0.1 to 0.3 arcsec from the JPL place: 398640 (S/N 143), 468594 (61), 824867 (56), 846051 (24). Two of these places also show something of S/N 7.6 and 9.0 on the one other night looked at, one is empty, one was not measurable. Two more on chips were not opened. The control covers times, places and point sources on one image. It does not cover spread-out sources, and SkyMapper had no control.

## Not checked
- `astroarchive.noirlab.edu` is blocked (connection reset), so the full list of DECam exposures and the images outside DR10 were not seen. These are the best place for a clean test: the orbit gives the place to about 0.1 arcsec in autumn 2017 and 3 x 12 arcsec in June 2019.
- NOIRLab Data Lab TAP gave server errors (16:52 to 17:05 UTC and again at 17:47), so NSC DR2 single-epoch values were not read.
- TEST S (late 2018) was not run. With orbit G2 the place is on no chip of the DR10 list on those nights.
- SkyMapper 2017, 2019 and 2021 images were listed, not opened. ESO raw frames (2013 to 2015, none near the TESS dates) were listed, not opened.
- No second person or second code has measured the DECam places. A review by someone who has not seen this file would help.
- Whether the brightness changed between 2017 and 2018 was not tested: TESS (V about 20.1 in large pixels) and the DECam core cannot be compared directly.
