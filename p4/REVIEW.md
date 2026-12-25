# Review of P4 (A36): places, orbit, rules

25 December 2026, 06:45 UTC, reviewer (Claude, Fable model). **AI work. No astronomer has checked it. Nothing was sent to anyone.** `RESULT.md` read after my own numbers. Scripts: `review/`.

## Verdict
**I could not break the claim.** My measurement gives the same places within 0.03 arcsec (0.06 for SDSS); the stated errors are fair. My orbit program fits them with one orbit. The orbit of 2015 to 2024 alone leads to the sources of 2001 and 2000. The source of 2001 is not asteroid 363977, not fixed, not a chip defect. P4 stays a **linked candidate**.
I would drop two positions (29 October 2015; SDSS i of 19 September 2001). The pass rules hold without them.

## 1. My places
Own code: `sep` detection, windowed centroid, own Gaia DR3 tie. Offsets east, north, arcsec.

| Image | My S/N | Error, mine; theirs | Second minus mine |
|---|---|---|---|
| sdss-1659 r, 2000-09-03 | 7.6 | 0.09; 0.09 | +0.01, -0.01 |
| cfht-602494 R, 2001-09-11 | 27.2 | 0.017; 0.02 | +0.01, -0.00 |
| sdss-2576 r, 2001-09-19 | 8.3 | 0.10; 0.10 | +0.02, -0.06 |
| 488158-N1 z, 2015-10-29 | 6.4 | 0.11; 0.11 | +0.03, +0.02 |
| DECam 2016 and 2017, six images | 13.3 to 19.9 | 0.04 to 0.09; 0.05 to 0.12 | all within 0.03 |
| 1321786-S11 i, 2024-08-26 | 10.4 | 0.09; 0.08 | -0.02, +0.01 |

CFHT B: S/N 23.3, first minus mine -0.00, -0.01. SDSS 1659 g: 7.2; 1659 i: 6.4; 2576 g: 5.6. From my orbit all are under 0.1 arcsec except 21 August 2017 (-0.17, +0.16). **SDSS 2576 i: my detection finds nothing; light summed at the written place gives S/N 5.0 by the noise map, 4.3 by empty places nearby.**

## 2. My orbit
Own program: Sun, eight planets (DE440s), own integrator, six free numbers, my places.

| Set | Positions, nights | Chi-square, free | Chance | Largest, sigma | Group rule (largest shift) |
|---|---|---|---|---|---|
| `accepted.json` | 11, 9 | 12.9, 16 | 0.68 | 1.9 | passes (2.1 arcsec) |
| without 2015 | 10, 8 | 12.8, 14 | 0.54 | 2.1 | passes (2.2) |
| without 2015 and SDSS | 8, 6 | 11.1, 10 | 0.35 | 2.1 | **fails** (2001: 12.8) |

The group rule is my linear form of `shift10.py`. `tasks/mpc-final.md` holds in every row.
Their 13 positions in my program: chi-square 17.14 for 20, largest 2.02 sigma, the same as `splits.py` and layup report. Mine, heliocentric: a 41.345 au, e 0.08952, i 31.06183 deg; theirs 41.346 ± 0.002, 0.08951, 31.06182.

**Each year left out and predicted from the rest:** misses 0.04 to 0.27 arcsec (2024: 0.46, predicted to 0.50); chances 0.016 (21 August 2017) to 0.93.
**Orbit of 2015 to 2024 alone:** it misses 2000 by 2.5 arcsec (1 sigma 3.0 x 0.2), CFHT 2001 by 2.2 (2.7 x 0.2), SDSS 2001 by 2.1; chances 0.50, 0.62, 0.68.

**Unrelated source by chance.** CFHT chip: 0.0025 sources of S/N 10 or more per square arcsec, of any kind; 3-sigma area 15 square arcsec; 0.04 expected. Fixed sources drop out by the motion below. SDSS, with CFHT in the fit: 0.0015 per square arcsec times 0.5 (2001) and 0.25 (2000): under 0.001 each.

## 3. Something else?
- **Asteroid 363977**, JPL Horizons, CFHT, 09:33:26 UTC: RA 329.386413, Dec -7.573798, 33 arcsec per hour west, 15 south. That is 73 arcsec from the source. It is in R and B, 0.07 and 0.09 arcsec from the JPL place.
- **R to B, 198 s:** the source moved 0.151 arcsec west, 0.009 south (error 0.026). Orbit: 0.153 west, 0.04 south. A fixed source is 5.8 sigma away; the asteroid moves 2.0 arcsec. The pointing changed by 2.6 pixels, so no chip defect.
- **B brightness**, Gaia G scale: P4 R 21.98, B 21.31; the trailed asteroid 22.16, 22.01. P4 is bluer than the asteroid by up to 0.5 mag. Not settled.
- DECam g: my values spread by 0.6 mag between 2016 and 2017, theirs by 0.27. Unexplained.
- Not checked: DECam ghosts, known objects, code line by line.

## 4. Rules
- Commit times fit the written order. That only headers of the 2000 and 2001 files were read before the predictions cannot be proven.
- **29 October 2015** counts only because the shape limit was read again after the number was seen (95th against 97.5th percentile). `RULES.md` forbids that. Long shape, S/N 6 to 7, one Pan-STARRS detection within 0.1 arcsec. Leave out.
- 25 July 2017 r: the repair matches the written rule (neighbour 3.4 arcsec away). Keep.
- **SDSS 2576 i:** at or under S/N 5 by my numbers. Leave out.

## 5. Times
- CFHT: the asteroid lies 0.06 arcsec behind its JPL place along its path: 6 s, with about 6 s of error. For P4 under 0.01 arcsec.
- SDSS: TAI minus UTC was 32 s; applied; my times agree with theirs to 0.3 s. The moment the header means is untested: at most 54 s, 0.04 arcsec.

## Corrections asked for
1. Give both counts: with and without 29 October 2015 and SDSS 2576 i.
2. Say that the group rule rests on the SDSS positions of S/N 7 to 8.
3. Name the g spread; keep the B doubt.
