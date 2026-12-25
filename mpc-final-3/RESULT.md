# Last check of the added positions of A19, A32, A5 and A24

**First version**, 25 December 2026. Part 1 only; the files to check in part 2 are not there yet, so there is **no PASS or FAIL yet**. Made by AI programs (Claude). **No astronomer has checked this work.** Nothing was sent to anyone.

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
| A19 | decam-414278-N14 | 2015-02-25T09:05:17.088 | -0.000 | W84 | r | 2015A-0110 | M04 seen, by a reading of its rule 4 | 5.7, 5.4 | -0.010, +0.031 | yes, see below |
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

**11 of 21 count: 7 for A19, 2 for A32, 2 for A24, none for A5.**
- **A5 gets no new position.** `second-2` could not fetch its images.
- **A19, 19 February 2014 (286349) must not be sent.** `second-2` finds a source of S/N 5 at the same place in 2017 and in the stack. So it may be a fixed star or galaxy. `arcs-1` had accepted it with doubts.
- **Five images of A19 of March 2014** show the source at S/N 10 to 17 in `second-2`. They are out only because the archive flags them as "seen in one exposure and not in others", which a moving object causes. The rule was fixed, so they stay out.
- **A19, 25 February 2015 (414278) hangs on a reading.** `second-2` labels it "seen", but says that by the letter of its rule 4 it would be "not seen": a stack shows light there, and that stack holds the same night. Two deep images of other nights show nothing. I measured one of them myself (803305, 15 December 2018): a fixed source of this brightness would have S/N 11.6 there; there is 1.3 (1.7 at most within 0.75 arcsec). So it is not a fixed source, and I count it.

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
Running; follows here. The isolated-tracklet file (25 December 2026) has no entry of any station within 30 arcmin of the 21 places on the same UTC day.

### 4. Does the Minor Planet Center want them in a new file with the same name?
**No page says so, and the nearest rule speaks against it.** I read both main sentences at the source on 25 December 2026; more in `mpc-pages.md`.
- "Observations of the same object on different nights must be given the same temporary designation only if they are reported in the same message and you are absolutely positive that all the nights refer to the same object." (docs.minorplanetcenter.net, Reporting Observations)
- "As of December 11, 2026, the Minor Planet Center (MPC) only processes observations from publicly available archives if the MPC has verified the submitter." (the same site, How to submit archival observations). It adds: "we can process single submissions of scientifically interesting objects."
- It also asks not to report single positions per night. Of the added A19 nights five have one position.

**Advice:** ask the Center's help desk first, with the number of the first submission: old name or new name, and is the submitter verified? A second file on a guess is not a good idea, even if every position passes here.
