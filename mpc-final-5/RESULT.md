**PASS**, file `96aaf3cd0389d1f7` (TMOA36.psv, 11 positions on 8 nights).

**Main doubt:** the group rule rests on two Sloan frames of one night (3 September 2000, S/N 7 to 8); without them it fails by a little (10.6 arcsec, limit 10).

**Second doubt:** other teams searched the DECaLS images and may already have this object without having published it.

25 December 2026, session `mpc-final-5`. Made by AI programs (Claude). **No astronomer has checked this work.** This session sent nothing to anyone. Rules: `RULES.md`, pushed before any fit and not changed. Numbers: `orbits.json`. No position fails, and none was dropped.

**Before sending, please settle the wording of the file (section 8).** Two points there are not right as written.

## 1. The orbit

| | `splits.py` | layup | Rule | |
|---|---|---|---|---|
| Positions, nights | 11, 8 | the same | 5, 4 | met |
| Chi-square, free, chance | 13.1, 16, 0.67 | 13.1, 16, 0.67 | chance 0.001 or more | met |
| Largest residual, sigma | 2.05 (Sloan g, 2000) | 2.05 | 3.5 or less | met |
| rms per axis, arcsec | 0.079 | 0.079 | | |
| Largest difference of the programs, arcsec | 0.00001 | | 0.1 or less | met |
| Flags | none | | none | met |
| Distance from the Sun at the positions, orbits within 3 sigma, au | 42.6 to 44.2 | | over 5 | met |
| Largest shift of a group of nights, 3 sigma, arcsec | 1.55 | | 10 or less | met |
| Least rise of chi-square after a shift of 10 arcsec | 370 | | over 9 | met |
| Errors in the file check | 0 | | 0 | met |
| Known object or isolated tracklet | no match in the lists read | | none | met |

Around the Sun, ecliptic J2000, epoch JD 2457956.5 TDB, formal 1-sigma errors: a 41.348 +- 0.005 au, e 0.08949 +- 0.00005, i 31.0618 deg, node 321.8122, peri 253.393, M 127.273, q 37.648 +- 0.006 au. No unbound orbit comes near. Place on 1 February 2027: 348.8518, +15.8267, error 0.17 arcsec.

**Each night left out:** both programs miss by the same amounts. The largest is 21 August 2017, 0.25 arcsec (chance 0.05).

## 2. The group rule, and what it rests on

| File without | Chance of the fit | Largest shift of a group, arcsec | Least rise of chi-square | Rule |
|---|---|---|---|---|
| nothing | 0.67 | 1.55 | 370 | met |
| CFHT, 2001 | 0.55 | 2.05 | 201 | met |
| 2024 | 0.52 | 0.33 | 8,238 | met |
| Sloan, 19 September 2001 | not listed | 1.56 | 368 | met |
| **Sloan, 3 September 2000** | not listed | **10.64** | **6.0** | **fails** |
| **all Sloan frames** | 0.73 | **10.67** | **5.9** | **fails** |

- The two frames of 3 September 2000 carry the rule. In the failing cases the group that can move is September 2001.
- The strip of allowed places is long and thin (10.7 by 0.8 arcsec), so the source of 2001 still has to lie on a narrow line.

## 3. The positions that were left out
Distance from the orbit of the file alone. **None speaks against the object.** Seven measured places together: chi-square 11.7 for 14 numbers, chance 0.63. They stay out.

| Image | S/N (first, second program) | East, north, arcsec | Chance |
|---|---|---|---|
| 29 October 2015, z | 6.8, 7.2 | -0.09, -0.04 | 0.89 |
| Sloan i, 19 September 2001 | 5.3, 5.2 | +0.23, +0.15 | 0.17 |
| CFHT B, 11 September 2001 | 22.4, 22.6 | -0.01, +0.04 | 0.44 |
| Sloan i, 3 September 2000 | 6.9, 7.1 | +0.05, +0.09 | 0.51 |
| Sloan g, 19 September 2001 | 5.5, 5.7 | +0.14, -0.11 | 0.62 |
| 11 August 2016, z | 4.4, 4.6 | -0.25, -0.22 | 0.39 |
| 22 August 2017, r (N26) | no fit, 17.2 | -0.02, -0.07 | 0.36 |

Nothing was measured in two test frames of 29 August 2015 (far out of focus) and on chip N27 of 22 August 2017 (place at the edge). These say nothing either way.

## 4. The old images
Details: `old-images.md`, picture `old-images.png`. **None of the four old positions is a doubt by the rule.**

**(a) CFHT, 11 September 2001**
- **Not fixed.** Images of other years, 4 magnitudes deeper, show nothing like it within 1.5 arcsec. In the B frame 198 s later it had moved 0.17 arcsec; A36 should move 0.16. A fixed source is excluded at about 6 sigma.
- **Not the asteroid** (363977) = 2005 UN165, which was 73 arcsec away and 13 times faster.
- **No sign of a chip defect or a ghost.** Four other images of that night show nothing at these pixels. No optical ghost model was made.
- **The B brightness is explained.** Measured against 35 to 48 Pan-STARRS stars, B - R is 0.9 to 1.0 +- 0.1. The images of 2017 give 0.9 to 1.1. The old "1.6 mag too bright" came from a rough zero point and a wrong assumed colour.
- **A weak point:** a rerun of the second program over the whole chip rejects the source, by 0.001 mag, because of a neighbour 1.8 arcsec away that must be 2.5 mag fainter. The blind run had accepted it. The neighbour is about 3 mag fainter in r and cannot be the source.
- In B the source is 1.2 times as wide as the stars. Not explained.

**(b) Sloan, 2000 and 2001**

| Image | Miss from all other nights, arcsec | Region (3 sigma), square arcsec | Moved regions with a source both programs accept |
|---|---|---|---|
| r, 3 September 2000 | 0.08 | 0.22 | 0 of 1,000; 0 of 199,940 |
| g, 3 September 2000 | 0.27 | 0.44 | 0 of 1,000; 0 of 199,947 |
| r, 19 September 2001 | 0.06 | 0.30 | 0 of 1,000; 0 of 199,952 |

- The limit for a doubt was 1 in 100. Deep images of other years show nothing within 1.5 arcsec of these places.
- These small regions need the CFHT position. With the later nights alone the region is about 40 square arcsec.

**(c) The orbit of 2016 to 2024 alone** (7 positions, chi-square 6.9 for 8). Error of the prediction: 3.6 to 3.9 arcsec along, 0.25 across.

| Old place | Distance, arcsec | In units of its error |
|---|---|---|
| Sloan r, 2000 | 1.44 | 0.5 |
| Sloan g, 2000 | 1.29 | 0.8 |
| CFHT, 2001 | 1.28 | 0.4 |
| Sloan r, 2001 | 1.22 | 0.4 |

All four together: chance 0.62. They are off in the same direction, as one orbit error would make them.

## 5. The time of the Sloan frames
The reading of the header is right: the written time is the middle of the exposure. 45 known asteroids in the same two runs, compared with JPL, give -4.0 +- 0.9 s (written time slightly late). Start or end of the exposure would be 27 s off and is excluded. **Error: about 5 s, which is 0.004 arcsec for A36.** Part of the 4 s may be orbit errors of the asteroids.

## 6. Whose images, and is it known?
Details, controls and gaps: `known.md`. **No match in the lists read on 25 December 2026.** That does not show that nobody has it.
- **Cheng, Li and Yang (DECaLS):** still only 2017 OF201 is public. No list and no count.
- **OrbitSift (Cerati):** 11,014 public positions, none within 3 arcmin. It holds back the positions of 110 objects. Its table of orbits from version 4 holds none that fits. 39 catalogue numbers have neither place nor orbit in the files read.
- **Giorgi:** no match. **Asteroid Institute (THOR):** no public list, so no comparison was possible.
- **Listed objects at the 8 nights:** two asteroids within 3 arcmin, both 10 to 13 times faster than A36. The test object Eris was found on all 8 nights by JPL and by SkyBoT.
- **Gap:** JPL's search over all asteroids did not answer for the three nights of 2000 and 2001. SkyBoT, our own computation and JPL places for 29 nearby bodies stand in for it.
- **Isolated tracklets:** two within 3 arcmin of the path in all years, on other dates, both with a different motion. 60 of 60 planted ones were found.

## 7. One object, and is it the TESS signal?
- One orbit fits all 11 positions, and the seven left-out places as well.
- **It fits the TESS signal.** The orbit from the file alone passes 4.9 arcsec from the middle of the Sector 83 track, about a quarter of a TESS pixel. `survey-p` gives the track 8 arcsec of error per point; that makes 1.1 sigma east-west and 0.2 north-south. All six numbers together: chance 0.96. If the error were 4 arcsec, 0.40.
- This does not prove that no other body made the signal.
- **Sector 56 did not pass its test:** S/N 2.3 where 4.5 was expected. So TESS shows A36 in one sector only, and a second sector does not confirm it. With the noise measured there, a source of this brightness would give about 1.8, so the test does not speak against A36 either. It was not tried again. The case rests on the ground images.

## 8. The words of the file
All 11 lines agree with the measurements and with headers read again: times within 0.4 s, places, errors, exposures, stations, programs. Station codes are as in the Center's list; telescopes and pixel scales are right. The official ADES check was not run here.

**Not right as written:**
1. **Magnitudes.** The file says that all four refer to Pan-STARRS DR2. For 25 July 2017 (r) and 26 August 2024 (i) the star query of the first program had failed, and a standard zero point was used. The other two came from stars of the NOIRLab catalogue. I measured all four against 80 to 100 Pan-STARRS stars each (`magnitudes.json`, for g - r 0.5):

| Image | File | Measured here |
|---|---|---|
| 21 July 2017, r | 22.24 +- 0.12 | 22.17 +- 0.07 |
| 25 July 2017, r | 22.39 +- 0.13 | 22.24 +- 0.08 |
| 21 August 2017, r | 22.28 +- 0.14 | 22.22 +- 0.09 |
| 26 August 2024, i | 22.21 +- 0.15 | 22.15 +- 0.11 |

   The values agree within about one error, and magnitude was not among the points of the file rule, so this does not make the file fail. Use the new values, or leave the magnitudes out. In g I find 22.76, 22.55 and 22.63; the failed queries probably explain part of the old spread in g.

2. **"(Claude and GPT)".** `report-5/HOW.md` says that GPT is still to measure the images. I found no such measurement on the branches read here. Wait for it, or change the line.

**True, but could be better:** "SDSS: known to about 1 minute" is too careful; about 5 s is shown. The other comment lines are true. "Other teams ... may already have this object" is right and should stay.

## 9. Reviewer (Fable model; saw file and code, not my numbers; `review.md`)
**Verdict: yes, it would report A36, after small changes to the file.** Its own orbit program gives chi-square 13.1 for 16, the same elements, and the same failure without the Sloan frames (10.7 arcsec).
- **A difference, explained:** without Sloan it finds a rise of chi-square of 27, I find 5.9. It tried directions 15 degrees apart and missed the worst one of the thin strip. A repeated fit confirms 5.9.
- It notes that `shift10.py` does not mark a refit that stops too early. This has no effect here: the rises agree with its own program.
- It asks for a time error for the Sloan lines and an observers block. The time error is a good idea, 5 s by section 5. I did not check whether the Center needs an observers block.
- It would soften "We found it from a signal in TESS images". I would keep it: that is how the search went.

## Would I report it?
Yes, once the two points of section 8 are settled.

## Not checked, or weak
- Both measuring programs, this session and its reviewer are Claude models. They share pixels and star catalogue. The 11 places were not measured a third time here.
- The rule for which positions are in was applied after all results were known (`report-5/HOW.md`).
- 5 of 8 nights have a single position. 2024 rests on one image.
- The other teams were not asked.
- `tasks/mpc-final-2.md` is not on `main`; the group rule was read in an older commit of branch `report-2`.
