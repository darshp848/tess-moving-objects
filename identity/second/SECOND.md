# Second look with a separate program

25 December 2026, 00:30 to 00:50 UTC. Made by an AI program; no astronomer has checked it. Nothing was sent to anyone. "Not in the lists named" means only: not found in these files as they stood on this date.

**Verdict.** No position in the lists named is the same object as A19, A24, A27, A32, A2, A5, A13 or A1: nothing lies inside the limits of `RULES.md`. A14 and A11 have objects inside their wide limits. All of them come out DIFFERENT here, also the 12 pairs of A11 that the first program left NOT DECIDED. None is SAME.

## 1. Own orbits
Own program (`core.py`): DE440s, Sun, eight planets, relativity of the Sun, light time. Fitted to our positions only, from trial distances, without the older orbits as a start.

| Object | positions | chi2 / free numbers | largest residual (sigma) | a (au) | q (au) | difference from the older orbit (its sigma) |
|---|---|---|---|---|---|---|
| A19 | 8 | 10.84 / 10 | 1.8 | 264.83 | 20.091 | 0.02 or less |
| A24 | 28 | 40.71 / 50 | 1.4 | 22.2147 | 14.8602 | 0.1 |
| A27 | 17 | 17.62 / 28 | 1.8 | 66.156 | 35.1788 | 0.07 |
| A32 | 14 | 10.02 / 22 | 1.8 | 53.270 | 19.7601 | 0.09 |
| A14 | 21 | 20.53 / 36 | 1.8 | 26.857 | 14.877 | 0.00 |
| A2 | 15 | 16.91 / 24 | 2.3 | 33.4207 | 21.1839 | 0.08 |
| A5 | 13 | 14.61 / 20 | 1.9 | 47.516 | 44.486 | 0.09 |
| A13 | 10 | 11.09 / 14 | 2.2 | 69.801 | 32.008 | 0.01 |
| A11 | 7 | 12.71 / 8 | 1.9 | 54.07 | 35.069 | 0.01 |
| A1 | 11 | 12.84 / 16 | 1.6 | 45.6868 (epoch 2458941.25) | 38.2117 | 0.1 |

The places of 1 February 2027 agree to better than 0.1 arcsec for the nine objects in `mpc-final`. For A1 the comparison is with `peak3_final.md` (branch `lead`), elements only.

## 2. Own position screen
Every line was compared exactly, without a coarse filter. Satellite lines use the satellite's own position. Lines read, after 1950: isolated tracklets 8,868,644; unnumbered objects 25,791,998; comets 1,542,211; OrbitSift 11,018; Giorgi S4 2,115 and S5 30,267. Also the positions gathered from circulars (15,005), the confirmation page (212) and SkyDex (44,127).

| Object | kept: isolated | kept: unnumbered | kept: comets | kept: all other lists | nearest place in the three large lists (arcsec): isolated / unnumbered / comets |
|---|---|---|---|---|---|
| A19 | 0 | 0 | 0 | 0 | 670 / 400 / 895 |
| A24 | 0 | 0 | 0 | 0 | 390 / 119 / 1068 |
| A27 | 0 | 0 | 0 | 0 | 139 / 233 / 1367 |
| A32 | 0 | 0 | 0 | 0 | 840 / 365 / 487 |
| A14 | 8 | 13 tracklets of 10 objects | 1 | 0 | see below |
| A2 | 0 | 0 | 0 | 0 | 137 / 42 / 1049 |
| A5 | 0 | 0 | 0 | 0 | 884 / 374 / 727 |
| A13 | 0 | 0 | 0 | 0 | 311 / 192 / 299 |
| A11 | 7 | 55 tracklets of 46 objects | 72 tracklets of 9 comets | 0 | see below |
| A1 | 0 | 0 | 0 | 0 | 71 / 64 / 615 |

**Known answers.** From the ground orbits of A6 and A7 the screen finds C1M76NP (0.0 arcsec from the place of A6), C1M26YP and LA10352 (0.6 arcsec from A7).

Against the first program: the same names for A14 and A11, plus one more each (K15F34L for A14, K09WA6H for A11, names as packed in the file). Both have parts of a night spanning under 0.02 day, where the rule asks for no motion test. Probably the nights were grouped differently; this was not traced in the other program. Both are DIFFERENT.

## 3. Pairs
**The 12 undecided pairs of A11: all DIFFERENT.** For each, their published orbit was fitted again to up to 150 of their own positions. The result was then compared with our seven positions of A11 at our dates.

| Object | rms of their own fit (arcsec) | their place misses A11 at our dates by at least (deg) | nights of theirs tested / inside the limit / over 10 limits away | smallest total chi2, joint fit, 0.1 arcsec shared per night |
|---|---|---|---|---|
| 1P | 2.1 | 84 | 489 / 5 / 438 | 3e12 |
| 64P | 0.65 | 19 | 329 / 4 / 307 | 3e12 |
| 68P | 0.71 | 110 | 397 / 6 / 348 | 3e13 |
| K01Q34E | 0.40 | 12 | 64 / 1 / 54 | 1e12 |
| K02TG9D | 0.23 | 118 | 37 / 1 / 31 | 9e12 |
| K04T14K | 0.64 | 115 | 17 / 3 / 10 | 1e12 |
| K13TG0J | 0.22 | 100 | 19 / 1 / 18 | 2e13 |
| K16P67U | 0.31 | 85 | 23 / 1 / 22 | 1e13 |
| K16U09O | 0.28 | 119 | 21 / 1 / 15 | 3e12 |
| K18PE4B | 0.26 | 45 | 12 / 1 / 9 | 5e12 |
| K20BB5B | 0.29 | 56 | 11 / 1 / 7 | 3e12 |
| K24X04D | 0.30 | 59 | 12 / 1 / 11 | 2e12 |

Many of these joint fits did not converge: no orbit goes near both sets. The verdict rests on the third and fourth columns, not on the joint fit. The rule of `RULES.md` ("by its own other positions", entry of 00:29 UTC) gives the same.

**Isolated tracklets, all of them.** Our orbit and the tracklet fitted together, 0.1 arcsec shared per night and station. All DIFFERENT.

| Ours | Tracklet | motion: ours / theirs (arcsec per hour) | smallest total chi2 found |
|---|---|---|---|
| A14 | C1CLZ05 | 7.1 / 24.5 | 1.9e4 |
| A14 | C1CLZ35 | 7.1 / 25.3 | 3.0e4 |
| A14 | C1CLZ15 | 7.1 / 28.9 | 4.1e4 |
| A14 | C1CLZ25 | 7.1 / 26.9 | 2.1e5 |
| A14 | CYQNHLZ | 7.1 / 26.6 | 2.4e5 |
| A14 | 7VA72C4 | 6.3 / 28.1 | 3.1e5 |
| A14 | s093db | 5.4 / 29.0 | 1.0e6 |
| A14 | s093ff | 5.4 / 31.3 | 2.6e6 |
| A11 | C0MK5F5 | 3.6 / 36.4 | 9.4e4 |
| A11 | TUBB24C | 3.4 / 39.8 | 8.0e5 |
| A11 | CGXKGNZ | 2.2 / 51.4 | 2.0e6 |
| A11 | C0MK695 | 3.6 / 68.5 | 2.9e6 |
| A11 | 8T082EF | 3.4 / 27.2 | 4.7e6 |
| A11 | C0MK5J5 | 3.6 / 31.7 | 5.7e6 |
| A11 | CDMFV62 | 3.1 / 33.5 | 1.4e7 |

A good fit has a total chi2 near 50 (A14) or 20 (A11). The errors would have to be about 20 times larger or more.

**Designated single nights with no orbit in the orbit file** (15 objects of 1982 to 1990, one or two positions each) and all comet tracklets: total chi2 at least 2e5 with A11. By the wording of the rule, fewer than 3 positions means NOT DECIDED. The numbers say DIFFERENT: their places are missed by at least 883 arcsec in the best joint fit. Twelve of the 15 also have a listed magnitude of 15.8 to 17.5, several magnitudes brighter than A11.

**The other designated objects with an orbit** (10 for A14, the remaining ones of A11): all DIFFERENT. Their own orbits miss our places at our dates by at least 12 degrees. The closest call on one night alone is 2022 UA6 with A11: total chi2 225, their three positions missed by 3.9 arcsec where a straight line misses by 0.01; it moves 390 arcsec per hour and ours 3. For A14 it is 2025 YO6: total chi2 5e3.

## 4. What the first screen could have missed
- **The error region of A14 is too small in `RULES.md`.** With 0.1 arcsec shared per night and station, the 1-sigma long axis of A14 grows by 5 to 8 times, not 3 (2000: 84 to 591 arcsec; 2026: 117 to 537). The limit of 30 arcsec + 5 S is then only about 2 sigma. For A11 the factor is 3, as assumed.
- **So a second screen was run** (`wide.py`): all ten orbits fitted with the shared error, limit 5 sigma, inside the full error ellipse, which is long and very thin. In the ellipse: nothing for A19, A24, A27, A32, A2, A5, A13, A1. For A14 one tracklet, 2025 YO6 (moves 484 arcsec per hour, ours 5). For A11 one, 2022 UA6 (moves 390, ours 3; five other nights of it are over 10 limits away). Both DIFFERENT.
- **Again with 0.3 arcsec shared**, for A14 and A11 only: A14 seven tracklets, all fail the motion test; A11 again only 2022 UA6.
- **Test of the ellipse:** orbits of A2, A24, A27, A5 and A1 from a part of their positions predict the rest inside 1 sigma, at distances of up to 761 arcsec.
- **In place but failing only the motion limit:** none for eight objects. A14 17 and A11 75 tracklets; the slowest moves 5.4 arcsec per hour (ours 2.2): 2016 EU40, a main-belt asteroid with six oppositions. It is outside the thin ellipse.
- **Within 5 arcmin with similar slow motion:** none for A19, A24, A27, A32, A2, A5, A13, A1. What lies within 5 arcmin moves like the main belt.
- **Wrong times** (one day, half a day, one hour): none. Known answer: our own positions with dates moved by one day were all found again (288 of 288).

## Not checked
- The screen by orbits (list 1 of the rules, JPL and Giorgi S1) was not repeated. Numbered objects were compared through no list here.
- 4,467 lines of unnumbered objects, 86 isolated and 15,718 comet lines lie at dates where the place of A11 is uncertain by over 1 degree. They say nothing about A11. With the shared error of 0.3 arcsec this holds for more lines, and for A14 as well.
- Positions before 1950. Dates wrong by other amounts than those named. Positions off by more than the limits for other reasons.
- Forces by gas jets on comets were left out; comets were fitted without them. The 1P fit has an rms of 2.1 arcsec for that reason or because of old positions.
- The nearest place in a list is not a chance estimate; shifted copies were not run here.
- Lists held back by their authors, and objects not yet published, cannot be seen.
