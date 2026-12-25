**PASS** for the rules tested so far, file `7c60f8dc13c95d8b` (TMOA35.psv, 11 positions). **First version, 04:45 UTC: known objects, lists of other teams and the reviewer are not in yet, so this is not the final word.**

**Main doubt:** the best image (1 September 2016) belongs to a program whose principal investigator is Sheppard. That name stands for a search for distant objects, so that team may have this object without having published it.

25 December 2026, session `mpc-final-4`. Made by AI programs (Claude). **No astronomer has checked this work.** This session sent nothing to anyone. Rules: `RULES.md`, pushed before any fit. All numbers: `orbits.json`.

## The orbit

| | `splits.py` | layup | Rule | |
|---|---|---|---|---|
| Positions, nights | 11, 10 | the same | 5, 4 | met |
| Chi-square, free, chance | 7.2, 16, 0.97 | 7.2, 16, 0.97 | chance 0.001 or more | met |
| Largest residual, sigma | 1.45 | 1.45 | 3.5 or less | met |
| rms per axis, arcsec | 0.053 | 0.053 | | |
| Largest difference of the programs, arcsec | under 0.0001 | | 0.1 or less | met |
| Flags | none | | none | met |
| Distance from the Sun at the positions, all orbits within 3 sigma, au | 27.58 to 27.95 | | over 5 | met |
| Largest shift of a group of nights, 3 sigma, arcsec | 0.64 | | 10 or less | met |
| Least rise of chi-square after a real shift of 10 arcsec | 2,155 | | over 9 | met |
| Errors in the file | 0 | | 0 | met |
| Known object or tracklet | still running | | none | open |

Orbit (around the Sun, ecliptic J2000, epoch JD 2460140.5 TDB, formal 1-sigma errors): a 43.980 +- 0.003 au, e 0.37285 +- 0.00004, i 19.4167 deg, node 91.4702, peri 248.947, M 0.5030, q 27.5817 +- 0.0002 au. No unbound orbit comes near. Place on 1 February 2027: 358.5134, -21.0227, error 0.2 arcsec.

**Weaker files, same group rule:**

| File without | Chance of the fit | Largest shift of a group, arcsec | Least rise of chi-square | Rule |
|---|---|---|---|---|
| 2016 | 0.93 | 0.68 | 1,864 | met |
| the VST night | 0.87 | 1.49 | 401 | met |
| 2024 | 0.99 | 1.48 | 394 | met |

**Each night left out** (both programs, same misses): worst 24 August 2024, 0.23 arcsec (chance 0.23). 1 September 2016 is hit to 0.06 arcsec where 0.20 is the error. The VST night to 0.03.

## The positions that were left out
Second program minus the orbit from the file alone. **None speaks against the object.** Together chi-square 14.0 for 12 numbers, chance 0.30.

| Night | S/N (first, second) | East, north, arcsec | Error of the prediction | Chance |
|---|---|---|---|---|
| 19 September 2013 | 5.4, 6.7 | +0.27, -0.02 | 0.20, 0.03 | 0.44 |
| 8 August 2014 | 5.2, 5.2 | -0.26, +0.05 | 0.09, 0.03 | 0.12 |
| 20 November 2018, third VST frame | 5.1, 4.9 | -0.03, +0.11 | 0.03, 0.02 | 0.43 |
| 3 June 2019 | 8.5, 8.7 | -0.11, -0.13 | 0.11, 0.05 | 0.41 |
| 7 November 2020 | 7.5, 6.3 | +0.04, +0.17 | 0.04, 0.02 | 0.24 |
| 3 July 2023 | 5.4, 5.0 | -0.19, -0.05 | 0.03, 0.03 | 0.38 |

2014 lies farthest off, 2 sigma east-west. They stay out.

## The two doubtful positions
**1 October 2019: the old doubt is gone.** The 16 of 100 came from a region over 150 arcsec long. From all other nights of the file the error is 0.05 x 0.02 arcsec. With the measuring error the 3-sigma region is 0.29 square arcsec.
- 2 of 4,000 moved regions of that size hold any source of S/N 5 or more. None holds one that passes all rules. Limit: 1 in 100.
- The source lies 0.06 arcsec from the prediction. Five other nights show nothing there (S/N 1.9 at most); a sixth is masked.

**20 November 2018 (VST): confirmed by a list of others.** The KiDS team published a source list for its own stack of that night (data release 5, ESO archive).
- It holds one source of i 22.20 +- 0.13, 0.2 arcsec from the place for the middle of the stack (orbit without the VST night).
- KiDS lists of the same field in i (April 2014, deeper) and in r and g (2016) hold nothing within 1.9 arcsec. The nearest entries are of magnitude 25.
- 33 of 20,000 moved places have a KiDS source within 0.5 arcsec and 1 magnitude; 1 of 20,000 has one that is absent in 2014 and 2016.
- Eight Dark Energy Camera images of seven other nights (g, r, z) show nothing there: S/N 2.3 at most.
- The stack holds the frames of the file, so it is a second reading of the same light, not a second night. KiDS lists it as an ordinary source, not as a moving object.

## Is it the TESS signal?
The orbit from the file alone passes 3.9 arcsec from the TESS track of Sector 69 at mid-sector (2.7 east-west, 2.8 north-south). The speeds differ by 0.37 and 0.42 arcsec a day. With 4 arcsec and 0.52 arcsec a day as errors of the track this is 0.7, 0.7, 0.7 and 0.8 sigma; chance 0.72. **It fits.** One TESS pixel is 21 arcsec. This does not prove that no other body made the signal.

## File check
All 11 lines were compared with the measuring files and with image headers that I read again. Times agree within 0.001 s; places, errors, bands, stations, programs and exposures are right; nothing is there twice. Six comment lines are longer than 80 characters. The official ADES tools were not run here. Stations: W84 and X11 as in the Center's list, read today.

## Not checked, or weak
- Both measuring programs, this session and its reviewer are Claude models. The images were not measured again here, except 1 October 2019 with the first program.
- The positions were sorted after all results were known (`report-4/HOW.md`).
