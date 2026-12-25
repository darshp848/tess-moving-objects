**PASS**, file `7c60f8dc13c95d8b` (TMOA35.psv, 11 positions on 10 nights).

**Main doubt:** the best image (1 September 2016, S/N 47) belongs to a search for distant solar system objects led by Scott Sheppard, and A35 lies in one of its published fields on three nights, so that team may already have it without having published it.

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
| Known object or isolated tracklet | no match in the lists reached | | none | met |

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
**1 October 2019: the old doubt is gone.** The 16 of 100 came from a region about 300 arcsec long (3 sigma). From all other nights of the file the error is 0.05 x 0.02 arcsec. With the measuring error the 3-sigma region is 0.29 square arcsec.
- 2 of 4,000 moved regions of that size hold any source of S/N 5 or more. None holds one that passes all rules. Limit: 1 in 100.
- The source lies 0.06 arcsec from the prediction. Five other nights show nothing there (S/N 1.9 at most); a sixth is masked.

**20 November 2018 (VST): confirmed by a list of others.** The KiDS team published a source list for its own stack of that night (data release 5, ESO archive).
- It holds one source of i 22.20 +- 0.13, 0.2 arcsec from the place for the middle of the stack (orbit without the VST night).
- KiDS lists of the same field in i (April 2014, deeper) and in r and g (2016) hold nothing within 1.9 arcsec. The nearest entries are of magnitude 25.
- 33 of 20,000 moved places have a KiDS source within 0.5 arcsec and 1 magnitude; 1 of 20,000 has one that is absent in 2014 and 2016.
- Eight Dark Energy Camera images of seven other nights (g, r, z) show nothing there: S/N 2.3 at most.
- The stack holds the frames of the file, so it is a second reading of the same light, not a second night. KiDS lists it as an ordinary source, not as a moving object.

## Whose images, and is it known?
Details, sources, controls and gaps: `known.md`, `known.json`. **No list and no listed orbit that was read holds A35.** That does not show that nobody has found it.
- **2016B-0288:** "Extreme Trans-Neptunian Objects: Towards a Super-Earth in the Outer Solar System", Sheppard. The field is decam292 in table 1 of Sheppard et al. 2019 (arXiv 1810.00013), taken once each on 1, 2 and 5 September 2016. A35 is in all three images. The task speaks of one pointing; there were three, and the other two do not hold it.
- **Would they have seen it?** Their 2016 paper describes a search for motions under 5 arcsec an hour; A35 moved 4.0 and was about 2 magnitudes brighter than the limit. They follow up and list objects beyond about 50 au; A35 was at 28 au. Our conclusion, not theirs: they may have it and not have published it, or have missed it, as one of the three images is blended and one has poor seeing. No public list of their nearer finds was found.
- **KiDS:** the list of Mahlke et al. 2018 (116,902 rows) ends in July 2016. It cannot hold the night of 2018.
- **2014B-0404** (Schlegel), **2019A-0305** (Drlica-Wagner), **2019B-1014** (Olivares): no moving-object list by these teams was found. OrbitSift (Cerati) searched the image of 13 July 2023; A35 is not in its published list, but some of its objects have no public places.
- **Listed objects, all classes, 10 nights:** the Center's orbit files, SkyBoT and JPL (all asteroids, distant objects, comets) all answered. Within 3 arcmin of A35 there is one body, 2022 FT17, 123 to 125 arcsec away on 1 October 2019. It moves 17 arcsec an hour, A35 moved 3. No match. The test object Eris was found on all 10 nights by JPL and by SkyBoT.
- **2025 VE39 is close by in 2024 (232 arcsec, similar motion) and is another object.** I tested it again: its 15 measured places of November 2025 lie 2,390 arcsec from A35, and one orbit through both fails (chi-square 233 million for 46; `ve39.json`).
- **Isolated tracklets** (file of 25 December 2026): none within 3 arcmin of the path in any year, so none at the 10 nights. 70 of 70 planted ones were found.

## Is it the TESS signal?
The orbit from the file alone passes 3.9 arcsec from the TESS track of Sector 69 at mid-sector (2.7 east-west, 2.8 north-south). The speeds differ by 0.37 and 0.42 arcsec a day. With 4 arcsec and 0.52 arcsec a day as errors of the track this is 0.7, 0.7, 0.7 and 0.8 sigma; chance 0.72. **It fits.** One TESS pixel is 21 arcsec. This does not prove that no other body made the signal.

## File check
All 11 lines were compared with the measuring files and with image headers that I read again. Times agree within 0.001 s; places, errors, bands, stations, programs and exposures are right; nothing is there twice. Six comment lines are longer than 80 characters. The official ADES tools were not run here. Stations: W84 and X11 as in the Center's list, read today.

## Reviewer (Fable model; saw file and code, not my numbers; `review.md`)
**Verdict: yes, it would report A35, once three comment lines are corrected.** Its own orbit program gives chi-square 7.2 for 16, largest residual 1.45 sigma, largest shift of a group 0.65 arcsec. Its elements are for another date (a 44.09 in 2021); carried to that date my orbit gives the same. Same main doubt. It found no error in the 11 lines and no bug that gives a false PASS. It notes that the errors look about 1.5 times too large.

**On its remarks about the comments in the file** (the rules do not cover comments; please settle them before sending):
- **"(Claude and GPT)" is not yet true** for the measurements. `HOW.md` says that GPT is still to measure the images. Wait for it, or change the line.
- **"First seen in TESS images"** is true for this project only. The 2016 team may have seen it earlier. Better: "Found by us from a signal in TESS images".
- **"cannot be repeated":** it asks to add two more frames of 1 September 2016. That is a mistake: they are of the other two fields and do not hold A35.
- **Names:** the file has the submitter's name, and this repository is public. That is for the owner to decide.

## Not checked, or weak
- Both measuring programs, this session and its reviewer are Claude models. The images were not measured again here, except 1 October 2019 with the first program.
- The positions were sorted after all results were known (`report-4/HOW.md`).
- The other teams were not asked. Only they can say whether they hold it.
- Since 11 December 2026 the Center processes archive images only from verified submitters (`mpc-final-3/RESULT.md`). This was not looked at again here.
- Single positions on 9 of 10 nights are against the Center's usual wish.
- Things in the note `known.md` were found by a subagent; I repeated only the pointings, the test of 2025 VE39 and the KiDS source list.
