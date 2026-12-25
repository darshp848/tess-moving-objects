# Last check of the added positions of A19, A32, A5 and A24

- **TMOA19: PASS.** File `c8b8d4b9c61afda8`, 6 added positions. Main doubt: four of its five nights have a single faint position, found near a predicted place.
- **TMOA32: PASS.** File `1370031e328463ad`, 2 added positions. Main doubt: both come from one night, one chip and one camera, 14 years before all others.
- **TMOA24: PASS.** File `693f677273c9de49`, 2 added positions. Main doubt: one night only, and one of the two lies 2.3 combined errors east of the old orbit.
- **A5: no file.** The second measurement could not fetch its two images, so nothing is added.

25 December 2026, session `mpc-final-3`. Made by AI programs (Claude). **No astronomer has checked this work.** This session sent nothing to anyone. The files were read from branch `report-3`, commit 491c78cf.

**A PASS here is about the positions, not about sending them.** The Minor Planet Center's pages speak against a second file with the same temporary name, and since 11 December 2026 it processes archive images only from verified submitters (section 4). **Ask the help desk first.** No position already sent was found to be wrong, so there is no `ALERT.md`.

## Part 2: the files

| | TMOA19 | TMOA32 | TMOA24 |
|---|---|---|---|
| Positions sent before + added; nights | 8 + 6; 11 | 14 + 2; 12 | 28 + 2; 18 |
| Arc | April 2013 to January 2021 | April 2005 to April 2025 | July 2014 to August 2024 |
| Chi-square / free, `splits.py` and layup | 13.5 / 22 | 10.9 / 26 | 46.5 / 54 |
| Chance | 0.92 | 1.00 | 0.76 |
| rms per axis, arcsec | 0.043 | 0.036 | 0.063 |
| Largest residual, sigma (limit 3.5) | 1.82 | 1.70 | 2.06 |
| Largest difference of the two programs, arcsec (limit 0.1) | under 0.0001 | 0.0001 | 0.0001 |
| Worst added position against the old orbit, combined errors (limit 3.5) | 0.51 | 0.25 | 2.25 |
| Worst night left out: miss, arcsec (chance) | 0.12 (0.79), 5 Mar 2014 | 0.16 (0.92), 15 Apr 2005 | 0.17 (0.03), 31 Jul 2023 |
| Largest shift of a group of nights, 3 sigma, arcsec (limit 10) | 0.57 | 2.2 (2005) | 0.23 |
| Least rise of chi-square after a real shift of 10 arcsec (limit 9) | 2,693 | 181 | 16,567 |
| Flags of `splits.py` | none | none | none |
| Distance from the Sun at the positions, au | 23.8 to 30.1 | 19.8 to 29.9 | 16.0 to 20.3 |
| Known object or isolated tracklet | no match in the lists reached | the same | the same |
| Errors in the file | 0 | 0 | 0 |

**Orbits** (around the Sun, ecliptic J2000, formal 1-sigma errors; all numbers of both programs in `orbits.json`):

| Object | Epoch, JD TDB | a, au | e | i, deg | q, au | Error of the place on 1 Feb 2027, arcsec |
|---|---|---|---|---|---|---|
| TMOA19 | 2458508.5 | 264.8526 +- 0.089 | 0.924142 +- 2.5e-05 | 108.22354 | 20.0911 +- 0.0002 | 0.47, 0.1 |
| TMOA32 | 2459272.5 | 53.2755 +- 0.0015 | 0.629096 +- 9.4e-06 | 24.65393 | 19.7601 +- 6.5e-05 | 0.1, 0.02 |
| TMOA24 | 2458376.5 | 22.2148 +- 0.00035 | 0.331065 +- 6.2e-06 | 30.12832 | 14.8602 +- 9.8e-05 | 0.09, 0.04 |

**The added positions against the orbit from the old ones alone** (measured minus predicted, arcsec):

| Object | Image | East, north | Error of the prediction | In combined errors |
|---|---|---|---|---|
| TMOA19 | decam-193623-N20 | -0.11, -0.15 | 0.54, 0.69 | -0.20, -0.21 |
| TMOA19 | decam-289797-N19 | -0.16, -0.06 | 0.45, 0.51 | -0.34, -0.12 |
| TMOA19 | decam-420184-N1 | -0.03, -0.07 | 0.30, 0.35 | -0.11, -0.19 |
| TMOA19 | decam-420185-N1 | -0.01, -0.18 | 0.30, 0.35 | -0.03, -0.51 |
| TMOA19 | decam-862902-N3 | +0.01, +0.06 | 0.09, 0.07 | +0.11, +0.46 |
| TMOA19 | decam-960161-S26 | -0.02, -0.02 | 0.09, 0.11 | -0.22, -0.16 |
| TMOA32 | 789146p | +0.15, -0.03 | 0.62, 0.39 | +0.25, -0.08 |
| TMOA32 | 789147p | +0.14, -0.07 | 0.62, 0.39 | +0.22, -0.17 |
| TMOA24 | decam-1320908-N18 | +0.23, +0.09 | 0.03, 0.04 | +2.25, +0.96 |
| TMOA24 | decam-1320909-S29 | +0.05, +0.03 | 0.03, 0.04 | +0.49, +0.28 |

- **Each night left out:** done with both programs for all 41 nights; the misses agree within 0.0003 arcsec. The list is in `orbits.json`.
- **File check, line by line:** all ten places are those of `second-2` to every written digit. The errors are the larger of the two. The times are my own header readings. Stations, programs and exposures are right. No position is there twice and none was sent before. One comment line per file (the web address) is longer than 80 characters. The official ADES tools were not run.
- **TMOA24:** the first of its two images lies 0.23 arcsec east, the second, two minutes later, 0.05. The two measurements of each agree within 0.004 arcsec, so this is in the image (seeing 1.6 arcsec), not in the programs.
- **What the added positions change:** the error of A19 for February 2027 is now about 0.5 arcsec. Without them the group of January and February 2019 could be moved by 17 arcsec (`arcs-1`); now none by more than 0.6.
- **Not independent:** both measuring sessions, this one and its reviewer are Claude models. The places were searched near a predicted place; `second-2` did not know which of its places were real.

**Reviewer** (Fable model, own orbit program, saw files and code but not my numbers; `review.md`):
- **Verdict: PASS for TMOA19, TMOA32 and TMOA24** by the rules it checked, and it would send all three.
- **Own fits:** chi-square 13.5 for 22, 10.9 for 26 and 46.5 for 54, the same as here. The added positions lie within 0.51, 0.25 and 2.24 combined errors of the old orbit. Its elements are for other dates, so they are not digit by digit the same.
- **Largest shift of a group:** 0.57, 2.2 and 0.23 arcsec, the same as here. It did this and the left-out nights only in the linear form, without real refits.
- **File check:** no error in any of the ten lines; every line counts by the rule; the comments are true.
- **Its remarks on my programs:** `part2.py` does not test the clause about doubts (I did that by reading), and `shift10.py` would count a refit that did not converge as a rise. The control answers the second: after a shift at the 3-sigma limit chi-square rises by 9 on average of both directions, in every group, as it should.
- **Not checked by it:** known objects, the flags of `splits.py`, the range of orbits. I gave it station places written from memory that differ by some km from those in `splits.py`; the effect is under 0.001 arcsec.

## Part 1

### 1. Times, and which positions count
I read the header of each of the 21 images from the public servers again. Start (`DATE-OBS`; CFHT: `UTC-OBS`) plus half of `EXPTIME`, all in UTC. **All 21 middles agree with `arcs-1` within 0.001 s.** Telescope, filter and program agree too. `second-2` read the times by itself and agrees within 0.1 s.

"Counts" is the rule of the task: seen by `second-2`, within 0.15 arcsec per axis and 3 combined errors, time within 1 s, no doubt that it is something else.

| Object | Image | Middle, UTC (header) | arcs-1 minus header, s | Station | Filter | Program | second-2 | S/N first, second | second minus first E, N, arcsec | Counts by the rule? |
|---|---|---|---|---|---|---|---|---|---|---|
| A19 | 1534609p | 2012-03-28T07:25:40.636 | -0.000 | T14 | r.MP9601 | 12AH07 | M12 not usable: masked column in the trail | - | - | no |
| A19 | 1534610p | 2012-03-28T07:31:28.909 | 0.000 | T14 | r.MP9601 | 12AH07 | M30 seen | 8.0, 11.4 | -0.177, -0.003 | no: 0.177 arcsec apart in RA, limit 0.15 |
| A19 | decam-193623-N20 | 2013-04-03T04:31:15.574 | -0.000 | W84 | z | 2013A-0741 | M16 seen | 6.0, 7.2 | +0.005, -0.006 | yes |
| A19 | decam-286349-S5 | 2014-02-19T06:34:24.261 | 0.000 | W84 | g | 2014A-0620 | M11 not seen: a source of S/N 5 at the same place in 2017 | - | - | no |
| A19 | decam-289629-N19 | 2014-03-04T03:43:38.122 | 0.000 | W84 | g | 2014A-0608 | M05 not usable: moving-object mask bit | - | - | no |
| A19 | decam-289670-N19 | 2014-03-04T05:54:16.142 | -0.000 | W84 | g | 2014A-0608 | M20 not usable: the same | - | - | no |
| A19 | decam-289711-N19 | 2014-03-04T08:23:39.886 | -0.000 | W84 | g | 2014A-0608 | M08 not usable: the same | - | - | no |
| A19 | decam-289797-N19 | 2014-03-05T01:25:40.832 | -0.000 | W84 | g | 2014A-0608 | M26 seen | 5.4, 7.4 | -0.051, +0.034 | yes |
| A19 | decam-289843-N19 | 2014-03-05T03:56:17.530 | -0.000 | W84 | g | 2014A-0608 | M32 not usable: the same | - | - | no |
| A19 | decam-289885-N19 | 2014-03-05T06:10:55.075 | -0.000 | W84 | g | 2014A-0608 | M03 not usable: the same | - | - | no |
| A19 | decam-414278-N14 | 2015-02-25T09:05:17.088 | -0.000 | W84 | r | 2015A-0110 | M04 seen, by a reading of its rule 4 | 5.7, 5.4 | -0.010, +0.031 | by the numbers yes; a doubt puts it out |
| A19 | decam-420184-N1 | 2015-03-10T04:26:46.642 | 0.000 | W84 | i | 2015A-0163 | M24 seen | 5.4, 7.2 | +0.011, +0.007 | yes |
| A19 | decam-420185-N1 | 2015-03-10T04:27:45.737 | -0.000 | W84 | i | 2015A-0163 | M10 seen | 6.9, 9.5 | -0.001, +0.012 | yes |
| A19 | decam-862902-N3 | 2019-06-06T23:08:52.307 | -0.000 | W84 | g | 2019A-0305 | M18 seen | 7.0, 8.3 | +0.003, -0.017 | yes |
| A19 | decam-960161-S26 | 2021-01-26T05:33:30.216 | 0.000 | W84 | i | 2020B-0241 | M31 seen | 13.7, 17.6 | +0.001, +0.001 | yes |
| A32 | 789146p | 2005-04-15T06:01:35.275 | -0.000 | T14 | i.MP9701 | 05AL02 | M09 seen | 13.6, 17.5 | +0.006, -0.001 | yes |
| A32 | 789147p | 2005-04-15T06:13:48.838 | 0.000 | T14 | i.MP9701 | 05AL02 | M33 seen | 9.3, 13.7 | -0.007, -0.014 | yes |
| A5 | c4d_150308_025451 | 2015-03-08T02:52:48.660 | 0.000 | W84 | VR | 2015A-0371 | M13 not measured | - | - | no |
| A5 | c4d_150308_025752 | 2015-03-08T02:55:47.353 | -0.000 | W84 | VR | 2015A-0371 | M27 not measured | - | - | no |
| A24 | decam-1320908-N18 | 2024-08-24T09:13:18.235 | 0.000 | W84 | i | 2019A-0305 | M01 seen | 10.5, 14.0 | +0.001, -0.005 | yes |
| A24 | decam-1320909-S29 | 2024-08-24T09:15:19.357 | 0.000 | W84 | i | 2019A-0305 | M17 seen | 10.2, 13.4 | +0.002, +0.004 | yes |

**10 of 21 count: 6 for A19, 2 for A32, 2 for A24, none for A5.** They are exactly the ten in the files.
- **A5 gets no new position.** `second-2` could not fetch its images.
- **A19, 19 February 2014 (286349) must not be sent.** `second-2` finds a source of S/N 5 at the same place in 2017 and in the stack. So it may be a fixed star or galaxy. `arcs-1` had accepted it with doubts.
- **Five images of A19 of March 2014** show the source at S/N 10 to 17 in `second-2`. They are out only because the archive flags them as "seen in one exposure and not in others", which a moving object causes. The rule was fixed, so they stay out.
- **A19, 25 February 2015 (414278) passes the numbers but was left out.** `second-2` names a possible fixed source: a stack shows light there, and the stack holds the same night. By the letter of the rule that puts it out. I measured another night (803305, 15 December 2018): a fixed source of this brightness would have S/N 11.6 there; there is 1.3 (1.7 at most within 0.75 arcsec). So the position is most likely good. The rule was not changed for it.
- **A19, 6 June 2019 (862902) is in, with two doubts to know.** `arcs-1` says a cosmic ray on top is possible; a fixed star lies 3.6 arcsec away. In the pixels the light is spread over several of them, none over 5 times the noise, and the star is three star widths away. The place fits the old orbit within 0.06 arcsec. I see no reason to take it out.
- **A19, 3 April 2013 (193623)** is faint (S/N 6 to 7), but it lies 0.18 arcsec from the prediction, whose error is 0.5 to 0.7.

**Times tested with asteroids** (own fit to Gaia DR3, own centroid, against JPL; plus = taken later than the header says). `arcs-1` had tested other nights; these are the nights it had left open, and 5 March 2014.

| Image | Asteroid | Time error, s | Rough error, s |
|---|---|---|---|
| 286349, 19 Feb 2014 | 3369, 10506, 54496 | +1.0, +0.2, +2.0 | 0.5, 0.7, 1.6 |
| 289797, 5 Mar 2014 | 81298, 89034 | +2.8, +2.7 | 0.5, 0.9 |
| 1320908, 24 Aug 2024 | 73213, 28876 | +1.7, -1.1 | 0.3, 0.6 |
| 1534609p, 28 Mar 2012 | 25100 | -9 | 3, and more from the trailed stars |

The rough errors leave out errors of the star catalog and the chip map (0.02 to 0.05 arcsec, 2 to 5 s). So the times are right within about 5 s; for 2012 within about 15 s. These objects move at most 0.03 arcsec in 10 s.
Not tested: 26 January 2021 (no numbered asteroid brighter than V 20 in the field), and the second image of 24 August 2024. In 1534610p too few stars matched for a result. The target of the 2012 images, the near-Earth object 2012 ES10 (V 23), was not found clearly.

### 2. Whose images?
Details and sources: `programs.md`.
- **2014A-0608 (HiTS)** is the only program found whose team searched these nights for moving objects (Pena et al. 2018: 7,700 orbits, 15 trans-Neptunian). Its list page answered 503, so **A19 was not compared with the list**. No orbit in its published figure has a tilt between 87 and 153 degrees; A19 has 108. That is weak: two-day orbits are poor and the figure ends at 150 au.
- **05AL02** is the *Wide* part of the CFHT Legacy Survey, field W2. The Canada-France Ecliptic Plane Survey used the *Very Wide* part, so most likely not these images. Its nearest block is 21 degrees away. None of its published orbits fits A32.
- **12AH07:** Tholen, near-Earth objects; the target was 2012 ES10. **2014A-0620** (Casey) and **2013A-0741** (Schlegel): title not found. **2015A-0110** and **2015A-0163:** Orphan stream of stars. **2015A-0371:** light echoes. **2019A-0305:** DELVE. **2020B-0241:** galaxy clusters. We found no search for moving objects by these teams. That does not prove there was none.

### 3. Already known?
**No known object matches.** Details, controls and gaps: `known.md`, `known.json`.
- **Listed objects of all classes, all 12 nights.** All 1.6 million orbits of the Minor Planet Center (24 December 2026) were carried to each night. Within 3 arcmin of a position that counts there is one body: the main-belt asteroid 2015 PV270, 167 arcsec from A19 on 3 April 2013. It moves almost six times faster. SkyBoT says the same. On other nights 2022 SM251 (42 arcsec) and 2011 PD24 (162) are near A19, and 2024 RB200 (144) is near A5; all move differently.
- **Test bodies:** the own calculation puts Eris within 0.4 arcsec and the asteroid 81298 within 52 arcsec. So the 3 arcmin limit is good to about 1 arcmin for asteroids. SkyBoT returned Eris on the ten nights asked.
- **JPL's search service gave no usable answer** for all classes (time-outs), so the JPL check with a test object that the task asked for was **not done**. SkyBoT and the Center's orbits stand in for it. SkyBoT first failed on five nights; I asked again and it answered for all of them. On 5 March 2014 its nearest body is 427 arcsec away.
- **Isolated tracklets** (file of 25 December 2026, 2.5 million): none within 3 arcmin of the path of A19, A32, A24 or A5 in any year. So none within a week of an added date either. The nearest are 669, 850, 395 and 888 arcsec off. Planted tracklets were all found.
- **A19 and A32 with the improved orbit, all years,** with the programs of `identity-3`: nothing kept among 242,627 orbits of the Center, 31,595 of JPL, and the positions of unnumbered objects (to April 2026) and comets. Nearest in orbit: 2025 DB51 for A19 and 2017 CG56 for A32; both are clearly different.
- The lists hold objects announced up to 22 December 2026. Not read again: positions of numbered objects, OrbitSift, Giorgi, SkyDex and circulars.

### 4. Does the Minor Planet Center want them in a new file with the same name?
**No page says so, and the nearest rule speaks against it.** I read both main sentences at the source on 25 December 2026; more in `mpc-pages.md`.
- "Observations of the same object on different nights must be given the same temporary designation only if they are reported in the same message and you are absolutely positive that all the nights refer to the same object." (docs.minorplanetcenter.net, Reporting Observations)
- "As of December 11, 2026, the Minor Planet Center (MPC) only processes observations from publicly available archives if the MPC has verified the submitter." (the same site, How to submit archival observations). It adds: "we can process single submissions of scientifically interesting objects."
- It also asks not to report single positions per night. Of the added A19 nights five have one position.

The lead assistant has already decided not to submit the files under the old names and to ask the help desk (`report-3/HOW.md`). I agree. Two questions belong in that letter: old name or new name, and is the submitter verified for archive images?
