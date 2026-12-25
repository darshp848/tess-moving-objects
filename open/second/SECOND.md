# Second program: objects P, Q and T measured again
Rule 8 of `open/RULES.md`. Written 2026-12-25 by a session that got only image names and rounded places. **No astronomer has checked this. Nothing was sent to anyone.**
Measurements locked and pushed before any orbit was fitted: P and Q 2026-12-25 01:35:23 UTC, T 2026-12-25 01:35:34 UTC. The first program's files (`open/pred/C17.md`, `C76.md`, `C73.md`) were read after the locks and after the orbit fits.

## Result in short
| Object | Images with a star-like source (S/N 5 or more, empty on two other nights) | One orbit? | Distance from the Sun | Orbit |
|---|---|---|---|---|
| P | 9 of 9, 7 nights | chi2 10.91 for 12, chance 0.54 | 6.858 +- 3e-05 au | a 15.2605 +- 0.002, e 0.5830 +- 6e-05, i 20.2738 +- 1e-05, q 6.3633 +- 0.0002 |
| Q | 9 of 9, 9 nights | chi2 7.86 for 12, chance 0.80 | 27.583 +- 0.0008 au | a 44.0317 +- 0.009, e 0.3736 +- 0.0001, i 19.4149 +- 6e-05, q 27.5825 +- 0.0007 |
| T | 5 of 6, 3 nights; the sixth has S/N 4.6 | chi2 0.72 for 4, chance 0.95 | 5.17 +- 0.02 au | a 15.6 +- 0.8, e 0.673 +- 0.01, i 18.95 +- 0.04, q 5.09 +- 0.05 |

**Doubts beside this:** the places were given to me, so I tested these sources, not the whole search; I cannot say how often a wrong chain would turn up by chance. I used the same public pixels and mostly the same star catalogue as the first program. T rests on three nights within 8 days, so its a is loose.

## Measurements
Star shape from up to 60 stars of the chip. S/N = brightness over the scatter at 300 empty places; second number: from 150 planted copies. Width 1 = a star; range = 95% of planted copies. Empty checks: S/N at the same place on other images, with the S/N the object would have had. RA and Dec in degrees (ICRS), tied to Gaia DR3 with proper motions. Errors in arcsec.
| | Image | RA | Dec | Error | S/N | Mag | Width (range) | Empty checks: found / expected |
|---|---|---|---|---|---|---|---|---|
| P | 190126_025108 S19 | 140.892642 | -9.245420 | 0.07 x 0.07 | 9.6 / 10.1 | r 21.99 +- 0.11 | 1.14 (0.78-1.28) | r -0.2/27, r -0.6/12, r 2.0/15 |
| P | 190126_065453 S22 | 140.878020 | -9.243903 | 0.06 x 0.06 | 13.4 / 14.0 | z 21.92 +- 0.08 | 1.20 (0.81-1.26) | z -0.2/10, r 1.7/22, r 1.5/10 |
| P | 190127_023608 N3 | 140.809833 | -9.236109 | 0.04 x 0.04 | 18.3 / 20.0 | r 22.11 +- 0.06 | 1.01 (0.90-1.13) | r -0.6/23, r 1.5/12, z -1.1/5 |
| P | 181113_074631 S3 | 142.438554 | -6.497141 | 0.17 x 0.18 | 7.1 / 7.2 | g 23.12 +- 0.15 | 0.83 (0.70-1.49) | g -1.5/11, g 1.1/10, r -2.0/11 |
| P | 181113_075019 S3 | 142.438710 | -6.497297 | 0.14 x 0.14 | 7.3 / 7.4 | r 22.47 +- 0.15 | 1.24 (0.70-1.26) | r -1.8/11, r -1.3/13, r 1.6/14 |
| P | 181114_073845 N3 | 142.495856 | -6.567348 | 0.09 x 0.11 | 7.8 / 8.4 | r 22.80 +- 0.13 | 1.06 (0.75-1.40) | r 1.6/10, r -0.7/6, g 0.8/7 |
| P | 181016_084136 S21 | 140.005678 | -4.386595 | 0.09 x 0.08 | 10.3 / 10.2 | r 22.77 +- 0.11 | 1.00 (0.80-1.28) | r -0.6/12, r 0.6/10, g -2.1/12 |
| P | 181105_082820 S20 | 141.902197 | -5.917854 | 0.06 x 0.12 | 8.6 / 8.7 | z 22.31 +- 0.12 | 1.18 (0.77-1.38) | z 1.7/3, r -0.9/10, g 0.7/9 |
| P | 190307_020315 S7 | 137.637461 | -7.969936 | 0.04 x 0.05 | 16.1 / 16.9 | g 22.63 +- 0.07 | 1.20 (0.88-1.13) | g -1.6/16, g 0.8/16, r -1.1/12 |
| Q | 230713_102047 S2 | 351.303643 | -24.096154 | 0.09 x 0.08 | 9.7 / 9.6 | r 22.57 +- 0.11 | 1.09 (0.78-1.24) | r -0.7/11, r -2.1/11, r -0.4/13 |
| Q | 230717_093619 S2 | 351.261100 | -24.156088 | 0.05 x 0.06 | 15.0 / 14.5 | r 22.31 +- 0.08 | 1.03 (0.82-1.21) | r 2.0/11, r 0.1/10 |
| Q | 230730_073116 S6 | 351.067301 | -24.358009 | 0.05 x 0.07 | 9.2 / 9.7 | z 21.98 +- 0.11 | 1.05 (0.77-1.30) | z -0.9/6, z 0.4/10, z -0.1/8 |
| Q | 230731_064046 S7 | 351.049714 | -24.373322 | 0.05 x 0.05 | 7.9 / 8.2 | z 22.14 +- 0.13 | 1.00 (0.79-1.29) | z -1.4/5, z 0.6/8, z -0.4/6 |
| Q | 230703_095542 S9 | 351.372399 | -23.952927 | 0.14 x 0.13 | 5.0 / 4.9 | z 22.30 +- 0.22 | 0.88 (0.55-1.88) | z -0.1/5, z 1.6/6, r -0.3/9 |
| Q | 240824_092036 S19 | 353.607346 | -23.796851 | 0.12 x 0.11 | 7.2 / 8.4 | i 21.84 +- 0.13 | 0.89 (0.73-1.35) | r 0.3/13, r -0.1/19, z -2.2/12 |
| Q | 240904_025650 N17 | 353.319040 | -23.945237 | 0.10 x 0.09 | 10.8 / 9.4 | r 22.44 +- 0.12 | 1.38 (0.76-1.30) | r -1.1/8, r 0.5/15, z 0.6/9 |
| Q | 201107_031321 S17 | 339.175442 | -27.443424 | 0.12 x 0.10 | 6.3 / 6.7 | g 23.18 +- 0.16 | 0.87 (0.71-1.35) | g -2.1/10, g 0.3/7, r -0.9/12 |
| Q | 201119_012607 N16 | 339.156605 | -27.330867 | 0.07 x 0.11 | 8.7 / 8.5 | g 23.02 +- 0.13 | 0.91 (0.72-1.29) | g -0.3/12, g -0.9/8, r -0.3/14 |
| T | 210130_022954 N11 | 61.737847 | 0.803875 | 0.10 x 0.10 | 5.8 / 5.3 | z 22.32 +- 0.21 | 1.06 (0.68-1.92) | z 0.3/7, r 0.5/6 |
| T | 210131_011606 N2 | 61.767771 | 0.878286 | 0.11 x 0.14 | 6.2 / 5.8 | g 23.02 +- 0.19 | 1.41 (0.68-1.60) | r -3.0/8, r -0.2/8, g 0.5/7 |
| T | 210131_015951 N2 | 61.768710 | 0.880717 | 0.05 x 0.08 | 11.6 / 9.7 | i 22.62 +- 0.11 | 0.99 (0.84-1.36) | r -2.9/6, r -1.6/7, z -0.1/5 |
| T | 210131_023612 N2 | 61.769477 | 0.882682 | 0.08 x 0.10 | 6.7 / 8.0 | z 22.38 +- 0.14 | 1.20 (0.74-1.71) | z -0.3/5, z -0.4/6, r 1.3/6 |
| T | 210207_012850 S28 | 62.073012 | 1.442716 | 0.06 x 0.07 | 10.9 / 9.4 | r 22.64 +- 0.12 | 1.06 (0.79-1.39) | r 0.3/6, r 1.0/7 |
| T | 210216_020455 N24 | 62.682943 | 2.197979 | 0.22 x 0.20 | 4.6 / 4.6 | r 22.63 +- 0.23 | 1.07 (0.61-1.87) | r -0.4/12, z -1.1/8 |

- No flagged pixel within 3 pixels of any source. No sign of a cosmic ray: none is sharper than a star by more than the planted copies.
- Weak or not clean: **Q 3 July 2023 z** has S/N 5.0, or 4.9 from the copies, just at the limit. **T 16 February 2021 r** has S/N 4.6 and is not counted. **Q 4 September 2024 r** (1.38) and **P 7 March 2019 g** (1.20) are a little wider than 95% of the copies, still inside 0.7 to 1.4. T 31 January g has width 1.41, inside its own wide range.
- Neighbours: Q 31 July 2023 z lies 4.5 arcsec from a fixed galaxy; Q 19 November 2020 g lies 4.9 arcsec from a star ten times brighter; T 31 January 2021 g lies 3.5 arcsec from a fixed source. None is blended.
- P 5 November 2018 z: the z image of another night is too shallow (expected S/N 2.7). The empty check rests on r and g.
- Magnitudes rest on 4 to 30 Pan-STARRS stars, without colour term. For 17 July 2023 I used the star list of the field 0.07 degrees away, because the server did not answer. For the image of 14 November 2018 one empty check was exchanged before the lock, because its place was off the chip.
- One choice was changed before the lock: my program first took the brightest source, which on 31 July 2023 was the galaxy 4.2 arcsec away, and for T 31 January g a fixed source 3.5 arcsec away. It now takes the brightest within 3 arcsec, as the task says.

## Orbits
Own code: Sun, Venus, Earth+Moon, Mars and the giant planets from DE440s, light time, Cerro Tololo. Test on the known object 20000 Varuna (JPL Horizons places at the times of P, 0.05 arcsec noise): a 42.83 +- 0.03, JPL 42.82; i 17.214 +- 0.004, JPL 17.216. The fits were started from nine distances, 2.5 to 90 au. For Q the start at 5 au stuck in a nonsense solution; all others gave the same orbit.
| | Epoch (JD TDB) | a | e | i | node | peri | perihelion date (JD) |
|---|---|---|---|---|---|---|---|
| P | 2458469.0 | 15.26 +- 0.002 | 0.58302 +- 6e-05 | 20.274 +- 1e-05 | 229.755 +- 0.00046 | 234.255 +- 0.0063 | 2457972.077 +- 0.062 |
| Q | 2460018.0 | 44.032 +- 0.009 | 0.37358 +- 0.0001 | 19.415 +- 5.7e-05 | 91.456 +- 0.00042 | 248.880 +- 0.022 | 2459981.503 +- 2.8 |
| T | 2459247.0 | 15.591 +- 0.8 | 0.67332 +- 0.01 | 18.946 +- 0.037 | 143.430 +- 0.36 | 271.401 +- 4.5 | 2459108.228 +- 38 |

Distance from the Sun is for the epoch. Errors come from the fit; 40 fits with places moved by their errors gave the same sizes (`mc.json`). They are formal errors: they do not hold a shared shift of the star catalogue or an error of the model.

Each night left out and predicted from the others (arcsec, measured minus predicted):
| | Night (MJD) | Images | Miss RA, Dec | Error of the prediction | Chance |
|---|---|---|---|---|---|
| P | 58407 | 1 | -0.09, -0.05 | 0.11 x 0.13 | 0.61 |
| P | 58427 | 1 | -0.04, -0.01 | 0.05 x 0.05 | 0.87 |
| P | 58435 | 2 | +0.17, -0.10 | 0.05 x 0.05 | 0.52 |
| P | 58436 | 1 | +0.01, +0.09 | 0.05 x 0.05 | 0.75 |
| P | 58509 | 2 | -0.07, -0.03 | 0.03 x 0.03 | 0.15 |
| P | 58510 | 1 | +0.12, +0.00 | 0.04 x 0.04 | 0.10 |
| P | 58548 | 1 | +0.35, -0.25 | 0.51 x 0.25 | 0.55 |
| Q | 59160 | 1 | +0.08, +0.10 | 0.07 x 0.10 | 0.64 |
| Q | 59171 | 1 | -0.08, -0.11 | 0.12 x 0.09 | 0.61 |
| Q | 60128 | 1 | -0.16, -0.02 | 0.05 x 0.06 | 0.54 |
| Q | 60138 | 1 | +0.02, +0.10 | 0.04 x 0.04 | 0.55 |
| Q | 60142 | 1 | +0.04, -0.02 | 0.04 x 0.04 | 0.79 |
| Q | 60155 | 1 | -0.05, +0.04 | 0.04 x 0.03 | 0.59 |
| Q | 60156 | 1 | +0.04, -0.05 | 0.04 x 0.03 | 0.58 |
| Q | 60546 | 1 | -0.24, +0.08 | 0.11 x 0.05 | 0.24 |
| Q | 60557 | 1 | +0.18, -0.05 | 0.11 x 0.08 | 0.36 |

The largest miss is 0.43 arcsec (P, March 2019, prediction error 0.51 x 0.25). For nights with two images the table gives the first one; the chance uses both.
**T:** two nights do not fix an orbit, so no night was left out. The weak image of 16 February was not in the fit. The fit predicts it to 2.03 x 2.3 arcsec; the source is -1.56, -0.66 off (chance 0.744). With all six: chi2 1.31 for 6, a 15.79 +- 0.11, q 5.093 +- 0.007. This helps, but a source of S/N 4.6 stays weak.

## Other explanations
- **Fixed star, galaxy or variable:** no for all three. Each place is empty on other nights, and the sources follow one orbit over 142 days (P), nearly 4 years (Q) and 8 days (T).
- **Main belt:** no single orbit at 1.5 to 4 au fits. For T the best chi2 with the distance held is 31,536 at 3 au and 3,575 at 4 au, against 0.7. For P and Q such fits end at chi2 over a billion. These held fits may not have reached their lowest point; the free fits from starts at 2.5 au all left the main belt.
- **T as a Jupiter Trojan:** T is 5.17 au from the Sun, so this had to be asked. With a held at 5.2 au the best chi2 I found is 5,620 against 0.7 for the free fit. Not a Trojan orbit. T is near its perihelion on a long, stretched orbit.
- **A mix of different asteroids:** very unlikely for P and Q, because every night is predicted by the others to about 0.3 arcsec or better in most cases. For T it is less well tested: three nights. I did not measure the chance rate.
- **Brightness:** reduced to 1 au the values of P spread over 0.6 mag, of Q over 0.5, of T over 0.35, with assumed colours. For P the spread is larger than the errors; phase or rotation may cause it, not tested.
- JPL orbit database, asked 2026-12-25: no object near the a, e and i of P, Q or T. I did not check single-night reports, the newest lists, or comets by position.

## Compared with the first program (read after the lock)
| | Images compared | Size of the difference | Orbits |
|---|---|---|---|
| P | 9 | 0.01 to 0.13 arcsec | a 15.26 here, 15.24 there; i 20.274 both; q 6.363 and 6.364 |
| Q | 7 | 0.10 to 0.25 arcsec | a 44.03 here, 44.00 there; i 19.415 and 19.418; q 27.583 and 27.58 |
| T | 5 | 0.05 to 0.21 arcsec | a 15.6 here, 15.69 there; i 18.95 and 18.96; q 5.09 both |

All 21 are the same sources. Mid times agree within a second. All differences are inside 1.3 sigma of the joint errors.
**What disagrees:**
1. **Q, the five images of 2023:** the first program's places are shifted, in four of them by 0.22 to 0.25 arcsec, always the same way (mine are 0.15 to 0.20 east and 0.15 to 0.18 south). On the chip of 17 July the plate solution in the image header is itself off from Gaia by 0.18 east and 0.16 south. So the first program probably uses the header solution, or older star places, without a full correction. The mean proper motion of the stars explains only about 0.04 and 0.06. It should be mended before places are reported. The orbit hardly changes.
2. **Q, 3 July 2023 z:** the first program finds it stretched (axis ratio 2.2). My width is 0.88 and normal for its S/N, but I fitted one width for all directions, so I did not test the stretch.
3. **Q, 24 August 2024 i:** 21.84 +- 0.13 here, 22.1 there.
4. **T, 16 February 2021 r:** S/N 4.6 here, 5.9 there with a bad shape. Both do not count it.
5. The two Q images of November 2020 had no place in the files I read, so they were not compared.

## Files
`measured.json`, `measured_T.json` (locked), `orbit_P.json`, `orbit_Q.json`, `orbit_T.json`, `extra.json`, `mc.json`, `images_P.png`, `images_Q.png`, `images_T.png` (left: the image; right: empty checks; 16 arcsec wide, chip directions, circle at the measured place), `code/`.

## Object U, DECam only (added 2026-12-25; a known object: DSO0004 on SkyDex, reported by Frank Liao, to whom the credit belongs)
I found a source in three of the four images, locked in `measured_U.json` before I read the first program's C28 files: 23 January 2021 i (core S/N 4.8, under my limit of 5, i 23.15), 1 February 2020 g (S/N 9.4, g 23.60), 14 February 2019 i (S/N 8.4, i 22.65, 4.7 arcsec from a star of 18.6 that I took away); 24 February 2019 r shows nothing (limit 23.0 for a point). In all three the light in circles of 1.5, 3 and 5 arcsec is about 2.3, 5 and 7 times the core fit, against 0.95, 1.02 and 1.04 for stars (the 5 arcsec values have S/N 2.5 to 5.9 only), so there is spread-out light, as a comet has.
My places agree with the first program's within 0.3 arcsec. **Doubts:** in January 2021 the other nights would show a core this faint only at S/N 3 to 5 (the 1.5 arcsec circles there are empty), and in February 2019 one other night (z) shows S/N 3.1 in the 1.5 arcsec circle. Three places fix six numbers exactly, so they cannot test an orbit by themselves; I did not make a joint fit. The orbit state I was given misses the 2020 place by 42 arcsec and the 2019 place by 5.8, which the first program puts inside its own error region (chi2 2.4) and at 1.7 sigma. The ZTF part was dropped at the coordinator's request. No astronomer has checked this.

## Object V, Mt Lemmon 1.0 m telescope (I52), 5 January 2022 (added 2026-12-25)
Measured blind from a rough place (1 arcmin) and a range of motions, locked and pushed 03:22 UTC in `measured_V.json`; `open/pred/C25.md` and the TESS data were read after that. **No astronomer has checked this. It is one night on one telescope: a peak that the two TESS sectors predict, not a discovery.**
Method: 48 images of 60 s, each tied to about 107 Gaia stars (scatter 0.05 arcsec), fixed light taken away with images of the same night at least 28 minutes apart, then summed along 110 motions (8 to 18 arcsec/h west, 0 to 9 north). The time in the header is the middle of the exposure: MJD = start + 30.0 s in all 48.

| | Result |
|---|---|
| Source | one, S/N **18.3** (noise from 800 empty places in the same sum, 4 in each of 200 spots; the highest of them 3.7) |
| Place at MJD 59584.318075 UTC, seen from I52 | RA 127.633531, Dec +31.545084, +- 0.12 x 0.10 arcsec |
| Motion | 12.7 +- 0.2 arcsec/h west, 4.1 +- 0.2 north |
| Brightness | G 21.81 +- 0.06 (no filter, against Gaia G, no colour term) |
| Width | 0.97 of the star shape (planted copies 0.91 to 1.08; stars 0.95 to 1.05) |
| Halves | 11.5 and 14.4 |
| Quarters | 7.0, 9.2, 10.8, 9.6; brightness steady within the errors |
| 100 planted copies | all found, S/N 16 to 20 |
| Search with the motion reversed, same 1 arcmin | highest 4.9 |
| Search with west turned to east only | highest 4.9 |
| Known objects | SkyBoT and JPL, asked 2026-12-25: none within 4 arcmin; the five or six in 7 arcmin move 28 to 61 arcsec/h |

**204 other regions of 1 arcmin (they overlap; about 65% of the area is usable):** the middle one has a highest peak of 4.4. **11 regions hold a peak higher than V.** They come from two spots: one flash in image 41 alone and one spot in image 1 beside a star of G 11.9. My program does not throw out single bad images, so I tested the 14 strongest other peaks by quarters (`regions_V.json`, made after the lock): none is there in all four quarters, V is. Three hold at least S/N 6 without their strongest image but are missing in two or three quarters. Reversed motions give the same kind of false peaks.
In the grid search V has S/N 16.9; the fine fit on a denser grid gives 18.3. The fine fit was free to choose place and motion, so the number is slightly too high.

**Compared with the first program (read after the lock):** its place is 0.04 arcsec from mine, at the same time. It has S/N 16.5, G 21.95 (or 21.7 with a free fit), motion 13.0 and 4.2 predicted, width 1.09. No disagreement beyond the errors. Mine and its G are both about 0.5 brighter than the G 22.4 expected from TESS.

**One orbit (own code, `orbit_V.json`):** three points of the TESS S47 track (10 arcsec per axis), three given S46 places (5 arcsec) and my place: chi2 5.2 for 8, chance 0.74.
| Epoch (JD TDB) | a | e | i | q | Distance from the Sun |
|---|---|---|---|---|---|
| 2459579.83 | 13.7 +- 0.6 | 0.55 +- 0.03 | 10.96 +- 0.02 | 6.19 +- 0.08 au | 6.28 +- 0.03 au |

- TESS alone, without my place, predicts it to 4.3 x 4.0 arcsec; it lies 1.0 east and 4.1 south of that (chance 0.59).
- Main belt: with the distance held at 3 au the best chi2 is 18,402, at 4 au 3,690, at 5 au 192. No main-belt orbit fits.
- The first program gives 6.27 au, a 14.3 (12.5 to 18.7), e 0.57, i 10.9, from TESS alone.
- **Doubts:** the TESS points were made by the first program, not by me, and lie on smooth fitted tracks, so they are not independent of each other and the chance values are rough. The spacecraft place for S47 is from JPL Horizons. I did not check the newest object lists or single-night reports.

## Object W, CFHT MegaCam, 2017 to 2022 (added 2026-12-25)
Measured blind from rounded places, locked and pushed 03:55 UTC in `measured_W.json`; `open/pred/C35-cfht.md` was read after that. **No astronomer has checked this.**
Seven images on five nights, each tied to Gaia DR3 with proper motions. I kept every source of S/N 5 or more within 63 arcsec of the given place that has no Pan-STARRS source within 0.9 arcsec: 238 entries, most of them cosmic rays (much sharper than a star) and faint galaxies below the depth of Pan-STARRS. All are in the locked file.

**In each field exactly one source is star-like (width 0.7 to 1.4), between r 21 and 23, and absent from Pan-STARRS:**
| Image | Middle (MJD, UTC) | RA | Dec | S/N | r | Width | Pan-STARRS at the place, S/N in r, i |
|---|---|---|---|---|---|---|---|
| 2184196 | 58018.537454 | 14.837236 | +24.365026 | 34 | 21.96 | 0.95 | -1.3, -0.9 |
| 2184197 | 58018.538398 | 14.837198 | +24.365023 | 41 | 21.95 | 1.00 | -1.3, -0.9 |
| 2184198 | 58018.539348 | 14.837147 | +24.365026 | 37 | 21.98 | 0.97 | -1.7, -0.2 |
| 2506865 | 59079.492071 | 28.627448 | +35.442921 | 47 | 22.07 | 1.03 | 0.9, -0.3 |
| 2770934 | 59780.562891 | 38.030648 | +40.838658 | 34 | 22.04 | 1.06 | 0.5, -0.1 |
| 2780503 | 59822.534002 | 38.276116 | +41.991019 | 55 | 21.94 | 1.02 | -0.8, 1.7 |
| 2780758 | 59823.574857 | 38.258838 | +42.013257 | 87 | 22.02 | 1.01 | 0.0, -0.2 |

Error of each place 0.05 arcsec per axis (0.04 of it is an allowance I added for the plate solution). Error of r 0.01 to 0.03 plus the zero point, which scatters by 0.03 to 0.08 from star to star (0.15 to 0.18 in 2017, where the wide gri filter was compared with r). No bad pixel near any of them. In 2017 the source moves about 0.3 arcsec west in 2.7 minutes, about 6 to 7 arcsec an hour. Pictures: `images_W.png`.

**They join on one bound orbit:** chi2 0.5 for 8, so my errors are too large; the places scatter by only about 0.01 arcsec.
| Epoch (JD TDB) | a | e | i | node | peri | q | Distance from the Sun |
|---|---|---|---|---|---|---|---|
| 2458938.0 | 29.849 +- 0.003 | 0.3734 +- 0.0001 | 30.0884 | 352.713 | 25.706 +- 0.002 | 18.704 au | 19.02 au |

Each night left out and predicted from the other four:
| Night | Miss RA, Dec (arcsec) | Error of the prediction | Chance |
|---|---|---|---|
| 22 Sep 2017 | +0.96, +1.00 | 3.4 x 3.5 | 1.00 |
| 18 Aug 2020 | -0.15, -0.13 | 0.55 x 0.44 | 0.96 |
| 20 Jul 2022 | +0.01, +0.01 | 0.03 x 0.08 | 0.96 |
| 31 Aug 2022 | -0.01, +0.01 | 0.03 x 0.04 | 0.95 |
| 1 Sep 2022 | 0.00, -0.02 | 0.04 x 0.05 | 0.97 |

**Other combinations:** among sources of r 21 to 23 there is only this one. With fainter star-like sources too (5, 16, 8, 21 and 33 on the five nights, 443,520 combinations) I tried every exchange of one night (78) and of two nights (2,185): **none fits.** The best has chi2 731 for 6. I did not try combinations in which three or more nights are different; with so many faint sources some of those may fit by chance, but they would be 1 to 3 mag fainter.

**Compared with the first program (read after the lock):** same source in all four images it had measured. Differences: 0.05 arcsec in 2020 and under 0.1 arcsec in 2022, where its places are given only as rounded offsets. r agrees within 0.07. Its orbit from ZTF, TESS and the 2020 image: a 29.76 +- 0.01, e 0.371, i 30.097, q 18.72; mine from CFHT alone: 29.85, 0.373, 30.088, 18.70. The two differ in a and i by more than its given errors; the same orbit missed the 2022 places by 2.65 sigma. Its later fit with all four CFHT images it had is reported as good (chi2 19.9, chance 0.92), so this looks like a loose first orbit, not a conflict. I did not make the joint fit myself.
Its places for 22 September 2017, written before it opened those images (error 0.45 x 0.09 arcsec), lie 0.06 to 0.07 arcsec from what I measured there. When I read its file, it held no result for 2017 yet. So 2017 is a prediction that my blind measurement confirms.

**Doubts:** the places were given to me, so this tests the sources, not the search. In 2017 and 2020 the only proof that the source is not fixed is its absence in Pan-STARRS (about r 23) and the orbit; in August and September 2022 each source is also missing in the other night's image. JPL orbit table, asked today: no object near this a, e and i. JPL also knows no object within 3 arcmin of the place on 31 August 2022; SkyBoT did not answer. I did not check the newest lists or single-night reports.

## Object X, two DECam images, and the Euclid places ELC000Q (added 2026-12-25)
Measured blind from rounded places, locked and pushed 04:02 UTC in `measured_X.json`; the C44 files were read after that. **No astronomer has checked this. Euclid places of this object were already in the public MPC file of isolated tracklets (ELC000Q, November 2023, station 273); the credit for them belongs to those who sent them.**

**Sources of S/N 4.5 or more within 62 arcsec that are empty on three other nights** (under 3.5 at the place). In the April 2024 image 76% of the circle lies on the chip, in the December 2021 image 99%.
| Image | No. | RA | Dec | Error | S/N | Mag | Width | Axis ratio (stars) | S/N at the place on other nights |
|---|---|---|---|---|---|---|---|---|---|
| 240401_022619 N13 r | 1 | 144.357451 | 7.398040 | 0.04 | 13.9 | 22.86 +- 0.08 | 1.03 | 1.4 (1.16) | 0.5, -0.1, -0.1 |
| 240401_022619 N13 r | 2 | 144.356911 | 7.389581 | 0.10 | 4.9 | 24.00 +- 0.22 | 1.01 | 1.8 (1.16) | 2.4, 2.0, 2.8 |
| 240401_022619 N13 r | 3 | 144.363732 | 7.404274 | 0.10 | 4.8 | 24.01 +- 0.22 | 0.83 | 1.56 (1.16) | 1.2, 1.5, 1.8 |
| 240401_022619 N13 r | 4 | 144.354107 | 7.399613 | 0.10 | 4.7 | 24.03 +- 0.23 | 0.88 | 1.98 (1.16) | 1.4, 2.9, 1.5 |
| 240401_022619 N13 r | 5 | 144.355607 | 7.406183 | 0.10 | 4.7 | 24.04 +- 0.23 | 1.15 | 1.94 (1.16) | 2.6, 2.6, 2.5 |
| 211223_030957 N23 i | 1 | 74.452144 | -3.416214 | 0.03 | 20.1 | 21.63 +- 0.05 | 1.02 | 1.27 (1.04) | -0.1, 0.7, -0.0 |
| 211223_030957 N23 i | 2 | 74.440060 | -3.412247 | 0.08 | 5.7 | 22.99 +- 0.19 | 0.79 | 2.68 (1.04) | 2.9, 2.8, 2.3 |
| 211223_030957 N23 i | 3 | 74.458372 | -3.415935 | 0.09 | 4.6 | 23.24 +- 0.24 | 0.83 | 2.97 (1.04) | 2.6, 1.3, 1.2 |
In each image one source is clear (No. 1). The others are at the limit of the image; at S/N under 5 such sources are expected from noise and faint galaxies. No bad pixels at any of them. Both clear sources are a little longer than wide, 1.40 against 1.16 for stars, and 1.27 against 1.04; I did not measure how often planted copies give that.

**One orbit** with three points of the TESS S31 track (10 arcsec per axis), the 14 ZTF places in `C44_obs.json` (I was told ten; the file held 14), and the two clear DECam sources (0.05 arcsec):
| Run | chi2 / free | a | e | i | q |
|---|---|---|---|---|---|
| S31 + ZTF | 15.3 / 28 | 10.098 +- 0.004 | 0.4681 +- 0.0003 | 21.612 +- 0.001 | 5.371 |
| + both DECam sources, **no Euclid** | 16.6 / 32 | 10.1005 +- 0.0007 | 0.46833 +- 0.00004 | 21.6121 | 5.3702 |
| + 10 of the 159 Euclid places (0.1 arcsec) | 17.6 / 52 | 10.1006 +- 0.0001 | 0.46833 | 21.6121 | 5.3702 |
| S31 + ZTF + Euclid, **no DECam** | 15.8 / 48 | 10.1005 +- 0.0008 | 0.46832 +- 0.00004 | 21.6121 | 5.3702 |

- Residuals: DECam 0.03 arcsec or less, Euclid 0.03 or less, ZTF 1.3 or less (errors 0.3 to 1.6). The S31 track is off by 14, -6 and 25 arcsec in RA, more than its assumed 10 in two of three points; in chi2 it is still acceptable.
- **Without the Euclid places the orbit predicts the first of them to 0.4 x 0.04 arcsec, and it lies 0.05 arcsec from there.** So X and ELC000Q are the same object, if the links to ZTF and TESS are right.
- S31 + ZTF alone predicts the clear source of 2024 with a miss of 78 arcsec, along its long error axis (139 x 5 arcsec, chance 0.9), and that of 2021 with 19 arcsec (26 x 3, chance 0.8).

**Other combinations:** 5 sources in 2024 and 3 in 2021 give 15 pairs. **Only the pair of the two clear ones fits; the next best has chi2 184 for 32.** With one image alone the test is weak: without Euclid, two other sources of 2024 (No. 3, 4) and two of 2021 (No. 2, 3) also fit with a chance over 0.05. With Euclid they are out: chi2 rises by about 40 (2021 No. 3) to over 6,000; for the clear ones by 1 or less.

**Compared with the first program:** the same two sources. My places differ by 0.17 arcsec (2024) and 0.12 (2021); r 22.86 here, 22.74 there; i 21.63 here, 21.75 there; widths 1.03 and 1.04, 1.02 and 0.94; axis ratios 1.40 and 1.36, 1.27 and 1.25. Same orbit: a 10.10, e 0.468, i 21.61, q 5.37.

**Doubts:** the ZTF places and the TESS track come from the first program and are sums, not single detections; I did not measure them again. The places of the two images were given to me and came from an orbit that already held Euclid places, so the images are not independent of ELC000Q in how they were chosen, but the fit without Euclid is.

## Object Y, six CFHT images of 22 March 2018 (added 2026-12-25)
Measured blind from a rounded place, locked and pushed 04:33 UTC in `measured_Y.json`; the C54 files were read after that. **No astronomer has checked this. It is one night, six images within 8.5 minutes: they count as one sighting, not six.**
The telescope followed an asteroid, so stars are trailed. I used the stars' own shape (43 to 49 stars per image), fitted all Pan-STARRS sources within 95 arcsec together, took them away and searched what is left. 80% of the 70-arcsec circle is on the chip.

**Sources in all six images, star-shaped, not in the Pan-STARRS catalogue, brighter than r 22.8** (the locked file holds the fainter ones too):
| RA | Dec | Error | r | S/N in the six images | Width against stars | Light in Pan-STARRS pictures at the place, S/N g, r, i |
|---|---|---|---|---|---|---|
| **97.383426** | **+0.181500** | 0.034 x 0.036 | 22.02 | 9.7, 12.1, 12.2, 13.6, 15.0, 13.7 | 0.94 | 2.6, 1.1, -2.0 |
| 97.361899 | +0.191698 | 0.031 x 0.040 | 22.14 | 7.4, 9.2, 11.1, 10.2, 10.9, 10.8 | 0.93 | 10.8, 8.3, 7.1 (beside a bright star) |
| 97.362848 | +0.182727 | 0.036 x 0.055 | 22.73 | 4.6, 4.1, 6.4, 6.5, 7.8, 7.2 | 0.96 | 2.4, 3.2, 3.6 |
| 97.377125 | +0.173731 | 0.033 x 0.049 | 22.76 | 5.1, 4.2, 7.3, 6.5, 6.6, 6.9 | 0.97 | 0.0, 1.3, 4.0 |

Mean time MJD 58199.289164 (UTC). **Only the first is a good candidate:** it is the only one of the four that also shows no light in the Pan-STARRS pictures. The other three are probably faint fixed stars; the second lies in the glow of a bright star, so its Pan-STARRS values say little. Sources left over close to stars brighter than r 17.5 were not counted. Picture: `images_Y.png`.

**Compared with the first program:** the same source, 0.06 arcsec west and 0.03 south of its place (its error 0.08). r 22.02 here, about 22.0 there.

**Orbit (own code):** the 10 ZTF places as given, three points of the TESS S6 track (10 arcsec), my place (0.06 arcsec), **without S33:**
| Run | chi2 / free | a | e | i | q | Distance from the Sun |
|---|---|---|---|---|---|---|
| ZTF + S6 | 9.8 / 20 | 77 +- 7 | 0.52 +- 0.06 | 24.14 +- 0.01 | 37.1 +- 1.5 | 48.63 +- 0.03 au |
| ZTF + S6 + CFHT | 10.2 / 22 | 76 +- 4 | 0.51 +- 0.04 | 24.146 +- 0.003 | 37.3 +- 1.0 | 48.64 +- 0.01 au |
| the same + the middle S33 place (12 arcsec) | 10.3 / 24 | 75.3 +- 1.8 | 0.50 +- 0.02 | 24.146 +- 0.002 | 37.4 +- 0.5 | 48.64 +- 0.01 au |

- ZTF + S6 alone puts the object 9.0 arcsec west and 0.4 north of the CFHT source (error 16.6 x 1.6 arcsec, chance 0.83).
- **S33 1-2 against the orbit without it:** the middle place (14 December 2020) is off by +4.8 arcsec in RA and +2.2 in Dec, 5.3 in all (error of the prediction 21 x 0.6, of the TESS place 12; chance 0.95). The first and last of the three rows are off by -12.7, -19.3 and +20.7, -8.9 arcsec (assumed error 20).

**Doubts:** no second night with single images. The motion within the 8.5 minutes is too short to prove that the source moves: I get -0.7 arcsec an hour in RA and +0.8 in Dec, error about 0.4 to 0.5 each from the S/N; about +0.1 and +1.1 were expected. That it is not a fixed star rests on Pan-STARRS alone, and in this crowded field its catalogue is not complete at r 22. I have no other deep image of the place. A variable star is not excluded by these images. The chance to meet such a source on the path is not measured here: one good candidate in the searched area of about 3.4 square arcmin, and an error region (3 sigma, 16.6 x 1.6 arcsec) of about 0.2 square arcmin, gives roughly 6 in 100. This is a rough number from one source. The ZTF places and the TESS tracks are the first program's.
