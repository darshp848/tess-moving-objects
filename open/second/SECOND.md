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
