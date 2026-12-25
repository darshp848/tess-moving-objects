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
- *All ten nights:* JPL and SkyBoT (each returned a known test object on the nights asked) list no distant object within 58 arcmin. Three asteroids come within 3 arcmin: 2014 PY22 (123 arcsec, 2010), (693102) 2015 DX258 (176 arcsec, 2017), (417698) 2007 BD58 (125 arcsec, 2018). All are main-belt; the last two move about 9 to 10 times faster than A11, the first was judged by its class only.
- *Isolated tracklets* (file of 24 December, 8.9 million lines): none within 180 arcsec of the path of A11 from 2000 to 2026.
- No listed object has a like orbit and a place near A11.
- Not reached or not done: the full list of all asteroid orbits, observations stored by the Center searched by place, unpublished lists, SkyDex (not repeated).

**File check.** Every line agrees with the records of the measuring sessions in place, time, error, magnitude and station; no position twice; night counts right. The Pan-STARRS time is in UTC (start in the image name plus half the exposure, within 1 s). The CFHT and ESO times were compared with the archives' own tables: 2012 and ESO within 0.01 s; CFHT 2017 is 2.4 to 3.3 s later, because the file uses the shutter times (at most 0.003 arcsec here). Some comment lines are longer than 80 characters; the official ADES tools were not run.

**Other doubts**
- The two oldest positions are faint: Pan-STARRS 2010 S/N 5.7, and only 0.53 times as wide as the stars (planted copies give 0.52 to 1.95); ESO 2011 S/N 7.2. Without either one the others predict it within 0.1 arcsec.
- 3 and 4 November 2018 pull against each other by about 0.2 arcsec, within their errors.
- The CFHT errors in the file are about twice those of the Claude measurement. That makes the good chi-square less of a test.
- I opened no image.
- The leave-out numbers are from `splits.py` and the reviewer; the same test with layup is still running and will be added.
- `report-2/HOW.md` says that the ESO image was aimed at the Centaur 2000 QC243. The archive names the field "2000QC243_P4013", of a program on star occultations; JPL puts the Centaur itself 10.6 degrees away at that time. So A11 is not that Centaur.

## TMOA14: not finished yet
The file `983484f01605566a` is being checked. No verdict yet.
