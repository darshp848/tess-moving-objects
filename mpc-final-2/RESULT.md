# Last check of A11 and A14 with their new positions

25 December 2026, session `mpc-final-2`. Made by AI programs (Claude). **No astronomer has checked this work.** Nothing was sent to anyone by this session. Rules: `tasks/mpc-final.md`, `tasks/mpc-final-2.md` and `RULES.md` (pushed 00:25 UTC, before any fit).

## TMOA11: **PASS**
File checked: sha256 `f1eaf9a75d3b46bb`, branch `report-2`. (The first version of the file, checked earlier, does not count.)
Main doubt: seven of the ten nights rest on one image each, the places were searched where an orbit predicted them, and nobody else has measured the object.

| | TMOA11 |
|---|---|
| Positions, nights, years | 14, 10, October 2010 to November 2018 |
| Chi-square, `splits.py` and layup | 15.84 for 22 in both; chance 0.824 |
| rms per axis; largest residual | 0.045 arcsec; 1.94 sigma (3 November 2018) |
| Largest difference between the programs | under 0.0001 arcsec |
| **Added rule: largest shift of a group within 3 sigma** | **0.42 arcsec** (limit 10) |
| Least rise of chi-square after a shift of 10 arcsec, refitted | 5,082 (limit 9) |
| Worst night left out | misses by 0.15 arcsec (4 November 2018), chance 0.10 |
| Flags of `splits.py`; weakly tested nights | none; none |
| Distance from the Sun at the positions, within 3 sigma | 35.55 to 36.75 au |
| Known object or isolated tracklet | no match in the lists reached |
| File check | 0 errors |

Orbit (heliocentric, ecliptic J2000, epoch JD 2458392.5 TDB, formal 1-sigma errors): a 54.1863 +- 0.0019 au, e 0.353576 +- 0.000017, i 16.88197 deg, node 304.83165, perihelion 116.8239, M 351.2348, q 35.0273 +- 0.0004 au. All numbers of both programs: `orbits.json`.

**Groups (3 sigma, worst direction, arcsec):** 2010 0.42; 2011 0.26; January and February 2012 0.23; 2014 0.25; August 2017 0.14; November 2017 0.23; 2018 0.18. In the first check of 24 December the 2014 night could lie far off (it was missed by 634 arcsec); that gap is closed.

**Reviewer (Fable model, own program, did not see these numbers).** For this file: chi-square 15.84 for 22, chance 0.82, the same orbit. Its fuller report was on the first version of the file: PASS on every rule it tested. It asked for a check of the 2014 time, because the image name (09:50:40) does not fit the stated middle (09:48:38). The check of 24 December compared this line with the stored header start: they agree within 0.001 s. The name follows another convention.

**Known objects, asked 25 December 2026, 00:26 to 00:39 UTC**
- *The two CFHT images of 2012 (program 11BF25):* no listed object and no isolated tracklet within 3 arcmin that could be A11. Nearest listed distant object: 2012 UV177, 58 arcmin away. Nearest body of any kind: an ordinary asteroid at 231 arcsec on 15 February. In January to March 2012 the tracklet file has 220 lines of the Hawaii and Chile stations asked; none is within 1 degree. That team may still have seen A11 without publishing it.
- *All ten nights:* JPL (classes TNO and Centaur) and SkyBoT (each returned a known test object on the nights asked) list no distant object within 58 arcmin. Three asteroids come within 3 arcmin: 2014 PY22 (123 arcsec, 2010), (693102) 2015 DX258 (176 arcsec, 2017), (417698) 2007 BD58 (125 arcsec, 2018). All are main-belt and move 9 to 12 times faster than A11.
- *Isolated tracklets* (file of 24 December, 8.9 million lines): none within 180 arcsec of the path of A11 from 2000 to 2026.
- No listed object has a like orbit and a place near A11.
- Not reached or not done: JPL without a class filter; the JPL comet class (its control failed); the full list of all asteroid orbits, observations stored by the Center searched by place, unpublished lists, SkyDex (not repeated).

**File check.** Every line agrees with the records of the measuring sessions in place, time, error, magnitude and station; no position twice; night counts right. The Pan-STARRS time is in UTC (start in the image name plus half the exposure, within 1 s). The CFHT and ESO times were compared with the archives' own tables: 2012 and ESO within 0.01 s; CFHT 2017 is 2.4 to 3.3 s later, because the file uses the shutter times (at most 0.003 arcsec here). Some comment lines are longer than 80 characters; the official ADES tools were not run.

**Other doubts**
- The two oldest positions are faint: Pan-STARRS 2010 S/N 5.7, and only 0.53 times as wide as the stars (planted copies give 0.52 to 1.95); ESO 2011 S/N 7.2. Without either one the others predict it within 0.1 arcsec.
- 3 and 4 November 2018 pull against each other by about 0.2 arcsec, within their errors.
- The CFHT errors in the file are about twice those of the Claude measurement. That makes the good chi-square less of a test.
- I opened no image.
- The same leave-out test with layup gives the same misses (0.02 to 0.15 arcsec) for all ten nights.
- `report-2/HOW.md` says that the ESO image was aimed at the Centaur 2000 QC243. The archive names the field "2000QC243_P4013", of a program on star occultations; JPL puts the Centaur itself 10.6 degrees away at that time. So A11 is not that Centaur.

## TMOA14: **PASS**, with a large doubt
File checked: sha256 `983484f01605566a`, branch `report-2`.
Main doubt: the tie between 2009 and the later years rests on five Pan-STARRS positions of S/N 5 to 6.6, and without the single one of 24 October 2012 the object would miss the added rule.

| | TMOA14 |
|---|---|
| Positions, nights, years | 29, 11, December 2009 to January 2021 |
| Chi-square, `splits.py` and layup | 29.03 for 52 in both; chance 0.996 |
| rms per axis; largest residual | 0.053 arcsec; 1.78 sigma |
| Largest difference between the programs | 0.0003 arcsec |
| **Added rule: largest shift of a group within 3 sigma** | **5.0 arcsec** (2009; limit 10) |
| Least rise of chi-square after a shift of 10 arcsec, refitted | 31 (2009; limit 9) |
| Worst night left out | misses by 0.24 arcsec (13 January 2021), chance 0.40 |
| Flags of `splits.py`; weakly tested nights | none; none |
| Distance from the Sun at the positions, within 3 sigma | 14.90 to 18.11 au |
| Known object or isolated tracklet | no match in the lists reached |
| File check | 0 errors (see the station code below) |

Orbit (heliocentric, ecliptic J2000, epoch JD 2458464.5 TDB, formal 1-sigma errors): a 26.8640 +- 0.0006 au, e 0.446344 +- 0.000010, i 24.88946 deg, node 25.63996, perihelion 75.4828, M 357.7110, q 14.87340 +- 0.00005 au. All numbers: `orbits.json`.

**Groups (3 sigma, worst direction, arcsec):** 2009 5.0; 2012 0.37; 2013 0.31; 2018 0.63; 2021 1.2.

**What holds the groups together** (`faint-A14.json`; not part of the rules)

| Left out | Largest shift, arcsec | Rule would |
|---|---|---|
| 24 October 2012 (one position) | 8.7 (linear); after a real 10-arcsec shift chi-square rises by only 7.6 | **miss** (needs more than 9) |
| both nights of 2013 | 14 | miss |
| all five Pan-STARRS positions | 88 | miss |
| the three positions of 2021 | 17 | miss |
| the three Bok positions of 2018 | 31 | miss |
| any other single night, or either telescope of 2021 | 5.0 to 5.8 | pass by the linear test |

- **The image of October 2012.** I downloaded the two other warps of that night and measured them at the place that the orbit gives without the 2012 position (`code/twin.py`). In the accepted image the source has S/N 5.2 (the measuring session has 6.5). In the one taken 20 minutes earlier, a little deeper, S/N 6.0 is expected; there is 2.6 at the place (largest value within 1 arcsec: 3.8, at 0.75 arcsec). That is about 2 sigma too faint. It neither confirms the source nor rules it out. The third warp is masked there. Session link-1 saw 1 to 2.4 in the earlier image and did not use this night.
- **What speaks for one object.** The three Bok images of 2018 are clear detections. Predicted from all other years, their place is met within 0.20 arcsec, with an error of 0.21. The 2009 group, left out, is met within 0.8 arcsec (error 1.7), and 2021 within 0.45 (error 0.37). But the faint sources were searched near a predicted place, so this is not a blind test.
- **Would I report it?** Yes, but only with the doubt named in the report: the link to 2009 rests on faint single images. The reviewer would not report it as one object.

**Reviewer (Fable model, own program).** Chi-square 29.03 for 52, the same orbit. **Its verdict is FAIL**, for one reason: the three Bok lines carry code 695, while the Center's list has V00 for the Bok telescope and the record of the measuring session says V00. I do not follow this. The code was changed on purpose, because the Center refused V00 for dates before 12 August 2019. The file says so in a comment, 695 is the Center's code for Kitt Peak, the two places are about 0.5 km apart (no effect here), and the file of TMOA13 went to the Center with the same code and an open question about it. Someone who reads the rule strictly would call it an error. The reviewer also notes that by the total chance alone, not the rise of chi-square, a shift of 13 arcsec would still fit. `RULES.md` fixed the rise of chi-square before the fit.

**Known objects.** All eleven nights, JPL (TNO and Centaur classes) and SkyBoT, each with a known test object returned on every night: no listed distant object within 15 arcmin (nearest 2015 VX164, 929 arcsec, moving differently). Three main-belt asteroids are within 3 arcmin: 2020 HR157, (599349) 2009 WH273, 2017 SD354; they move 3 to 6 times faster. Isolated tracklets: none within 180 arcsec of the path from 2000 to 2026. The one tracklet near by, P104N5b of 23 October 2012, is 362 arcsec off and moves 4 to 5 times faster. No listed object has a like orbit and a place near A14. Not reached: as for A11.

**File check.** Every line agrees with the records. The 18 CFHT times agree with the Canadian archive within 0.01 s. All five Pan-STARRS times are in UTC: the header start of the 2012 image is 35 s later than the number in its name, as TAI should be, and the file uses the UTC value; for the other four the name plus half the exposure gives the file time within 1 s. ZTF and Bok times agree with the image names; the Mt Lemmon time was compared only with the two measuring sessions. No position twice.

**Other doubts**
- layup's first engine found no first orbit alone in 13 minutes; it was started from the `splits.py` orbit made wrong by about 1 percent. Its second engine found the same orbit without a start. The leave-out test with that second engine gives the same misses as `splits.py` for all eleven nights (0.01 to 0.24 arcsec); five of them needed the start.
- The chi-square is low (29 for 52): the errors in the file are too large on the whole, which makes every test here milder.
- The place for 1 February 2027 now has an error of 1.1 arcsec (133 before). That holds only if all groups are one object.

## How this was made
`code/run_splits.py` and `code/run_layup.py` are those of `mpc-final`, with station 809 added and a start option for layup; `shift10.py` is the added rule; `check_file2.py` the file check; `leave_layup.py`, `faint.py`, `twin.py` extra tests; `combine2.py` applies the rules and writes `orbits.json`. Known-object results: `known-A11.json`, `known-A14.json`. No position was dropped and no rule was changed.
