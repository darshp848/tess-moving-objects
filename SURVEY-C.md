# SURVEY-C: result of survey worker C

24 December 2026, 18:17 UTC. Private. Nothing was sent to anyone.

**Answer.** 23 CCD-sectors were searched. 156 forward peaks reached z 7.5. 110 match a catalogued object directly, 12 more are objects that lists or other sessions name, 23 are artefacts, and 11 were left. Of those 11, two are confirmed from the ground, one was tested and is probably false, and eight are open or weak.

## The two confirmed objects
| | S3 1-1 slow (2022.9, 1983.5) | S21 1-1 slow (1333.9, 1213.3) |
|---|---|---|
| z in TESS | 11.7 | 10.7 |
| Ground | DECam: 19 images on 9 nights, 2015 to 2020, pass rules written first | Bok: 3 images on 3 nights, 2016 to 2018, pass; ZTF sums S/N 16.6 |
| a, e, i, q | 66.21 au, 0.469, 22.7 deg, 35.2 au | 39.42 au, 0.271, 22.4 deg, 28.7 au (barycentric) |
| Distance from the Sun | 36.7 au (Oct 2018) | 30.5 au (Feb 2020) |
| V | 22.1 to 22.3 | g 22.6, r 22.1 |
| Others | No match in the lists searched on 24 December 2026 | No catalogued orbit fits, but **an unlinked tracklet of 24 February 2026 lies on the path: others have measured it** |
| Second reading | a Fable subagent measured all 20 images again: within 0.13 arcsec, same orbit, claim supported | a Fable subagent finds it on five clean nights, two in images not tested before; claim supported |
| File in `results/followup/` | `s0003_1_1_2023_1984_ground.md` | `s0021_1334_1213_ground.md` |

"No match" means the lists named in each file. For the first one the reviewer also asked the JPL position service, SkyBoT (one of three nights answered) and the Huang et al. list: no match. The DES object list could not be reached. Git proves "rule before look" only for its first rule; the later rules and results came in one commit. All of this is work of AI agents. No astronomer has looked at it.

## Objects found blind that turned out to be reported already
- **2026 XB1 = GCT0204:** S3 1-3 (z 8.4) and S30 1-3 (z 7.1) linked by a box written first, then DECam on three nights.
- **Centaur GCT0088:** S30 1-3 (z 11.6) and S3 1-1 (z 15.4), linked; DECam on three nights and ZTF.
- **GCT0349:** S34 1-1 (z 10.2) linked to worker D's S7 1-1 peak (z 16.7).
- **TESS TNO-8** and object A5 of the lead's list, both in S34 1-4, linked to S7 1-4. Worker N had them before me, with the same code.
- 2026 GZ20, 2026 EH139, 2026 ES136, 2026 EN130, 2026 ER137: near matches with short-arc orbits. Only GZ20 was tested by an orbit fit (worker M).

## Open or weak peaks
| Field | x, y | z | V | State |
|---|---|---|---|---|
| S36 1-4 fast | 792.1, 791.9 | 10.9 | 22.3 | Clean. Worker E's code sees it too (6.6 forward, 3.3 reversed; V nearer 22.6; best at 10 to 12 au). ZTF, nothing: too shallow at that brightness. Not found in S63 1-2, which holds 64% of the weighted orbits: counts moderately against it |
| S48 1-2 slow | 629.7, 1664.7 | 8.7 | 22.7 | Compact. ZTF too shallow in that season. S21 1-1 holds 86% of its orbits and has no linking peak: counts mildly against it |
| S3 1-1 slow | 1311.0, 1565.8 | 8.2 | 22.7 | Doubtful. One faint DECam source on two nights moves as TESS asks, but S30 1-1 shows nothing where z near 8 was expected |
| S3 1-3 fast | 315.1, 432.0 | 9.8 | 22.1 | **Probably false.** Two DECam images deep enough show nothing. Worker E's code does see it in TESS |
| S21 1-1 slow | 1537.1, 617.1 | 7.6 | 22.7 | Not found in S48 1-2, where 90% of its orbits fall |
| S34 1-3, S21 1-1, S4 1-2 (two), all fast | see `peaks_7p5.csv` | 7.6 to 8.1 | 22.6 | 15 to 16 px/day. At this speed crossing asteroids make false peaks (Fable review). Not followed |

## Counts
Sum over all fields after cuts, at z >= 6.5 / 7 / 7.5 / 8 / 9:

| Range | Forward | Forward without a direct catalogue match | Reversed |
|---|---|---|---|
| 6 to 18 px/day | 939 / 173 / 51 / 39 / 31 | 912 / 146 / 25 / 14 / 8 | 589 / 50 / 7 / 2 / 1 |
| 1 to 6 px/day | 200 / 129 / 105 / 91 / 69 | 95 / 34 / 20 / 15 / 5 | 59 / 16 / 5 / 2 / 0 |

In the fast range the forward surplus below z 8 is not evidence of objects: the Fable review shows that reversed tracks undercount false peaks there. S22 1-3 slow gets nine more reversed and three more forward peaks at 7.5 with the later segment test, all in one strip of columns; they are not in the table.

## Area and depth
- 23 CCD-sectors of 143 square degrees each: 3,283 square degrees, counting repeated sky every time.
- 50% recovery, scaled from the lead's blind test in S22 1-4 (V 22.03 fast, 21.59 slow) with each field's own injections: fast 22.0 to 22.3, median 22.1; slow 21.4 to 21.9, median 21.7. **This is a scaling, not a blind recovery test in each field.**
- Known objects brighter than V 21.5, on the CCD at least 17 days: slow range 23 of 25 found, fast range 11 of 18. The two slow and three of the seven fast misses have orbits from 2 to 3 days of data or code 6; the other four fast ones move steeply across the ecliptic, outside the search grid. See `results/part-c/known_misses.md`.

| Field | Range | Forward 6.5 / 7 / 7.5 | Reversed 6.5 / 7 / 7.5 | Median S/N at V 20.5 | V at 50%, scaled | Minutes |
|---|---|---|---|---|---|---|
| S22 1-3 | fast | 24 / 4 / 0 | 25 / 3 / 1 | 28.9 | 22.0 | 10 |
| S22 1-3 | slow | 4 / 2 / 1 | 7 / 3 / 1 | 20.8 | 21.4 | 2 |
| S3 1-3 | fast | 21 / 6 / 3 | 11 / 2 / 0 | 35.2 | 22.2 | 9 |
| S3 1-3 | slow | 9 / 6 / 6 | 1 / 1 / 1 | 26.7 | 21.7 | 2 |
| S4 1-4 | fast | 25 / 4 / 0 | 14 / 0 / 0 | 30.1 | 22.0 | 5 |
| S4 1-4 | slow | 8 / 5 / 4 | 1 / 0 / 0 | 23.3 | 21.5 | 2 |
| S4 1-3 | fast | 25 / 3 / 2 | 14 / 1 / 0 | 31.8 | 22.1 | 6 |
| S4 1-3 | slow | 15 / 12 / 9 | 1 / 0 / 0 | 22.8 | 21.5 | 2 |
| S9 1-4 | fast | 32 / 10 / 2 | 21 / 2 / 1 | 34.4 | 22.1 | 9 |
| S9 1-4 | slow | 7 / 6 / 6 | 0 / 0 / 0 | 25.3 | 21.6 | 2 |
| S30 1-3 | fast | 47 / 14 / 2 | 16 / 2 / 0 | 29.3 | 22.0 | 14 |
| S30 1-3 | slow | 10 / 9 / 7 | 2 / 0 / 0 | 21.0 | 21.4 | 2 |
| S10 1-4 | fast | 57 / 15 / 4 | 18 / 1 / 0 | 32.0 | 22.1 | 13 |
| S10 1-4 | slow | 9 / 9 / 9 | 0 / 0 / 0 | 24.2 | 21.6 | 2 |
| S21 1-3 | fast | 32 / 6 / 3 | 7 / 1 / 0 | 30.9 | 22.0 | 9 |
| S21 1-3 | slow | 9 / 7 / 6 | 1 / 1 / 0 | 24.1 | 21.6 | 2 |
| S29 1-4 | fast | 41 / 10 / 1 | 10 / 2 / 1 | 29.8 | 22.0 | 12 |
| S29 1-4 | slow | 2 / 1 / 1 | 1 / 0 / 0 | 20.7 | 21.4 | 2 |
| S30 1-4 | fast | 33 / 12 / 4 | 5 / 0 / 0 | 32.4 | 22.1 | 12 |
| S30 1-4 | slow | 7 / 5 / 5 | 0 / 0 / 0 | 25.8 | 21.7 | 2 |
| S28 1-4 | fast | 29 / 4 / 1 | 6 / 0 / 0 | 29.0 | 22.0 | 12 |
| S28 1-4 | slow | 5 / 4 / 1 | 0 / 0 / 0 | 21.6 | 21.5 | 2 |
| S36 1-4 | fast | 18 / 6 / 5 | 14 / 2 / 1 | 34.4 | 22.1 | 11 |
| S36 1-4 | slow | 9 / 7 / 6 | 4 / 1 / 0 | 27.4 | 21.7 | 2 |
| S34 1-3 | fast | 32 / 10 / 5 | 20 / 4 / 1 | 36.8 | 22.2 | 12 |
| S34 1-3 | slow | 11 / 7 / 6 | 0 / 0 / 0 | 28.7 | 21.8 | 2 |
| S34 1-4 | fast | 17 / 5 / 1 | 17 / 0 / 0 | 36.1 | 22.2 | 12 |
| S34 1-4 | slow | 6 / 3 / 2 | 1 / 1 / 0 | 27.4 | 21.7 | 2 |
| S37 1-4 | fast | 54 / 8 / 6 | 14 / 0 / 0 | 35.2 | 22.2 | 16 |
| S37 1-4 | slow | 13 / 11 / 10 | 3 / 1 / 1 | 27.2 | 21.7 | 3 |
| S3 1-1 | fast | 64 / 11 / 2 | 38 / 3 / 1 | 39.6 | 22.3 | 14 |
| S3 1-1 | slow | 8 / 4 / 3 | 2 / 1 / 0 | 31.2 | 21.9 | 2 |
| S23 1-1 | fast | 107 / 14 / 1 | 100 / 8 / 1 | 33.1 | 22.1 | 10 |
| S23 1-1 | slow | 7 / 1 / 1 | 11 / 2 / 0 | 22.9 | 21.5 | 2 |
| S21 1-1 | fast | 49 / 7 / 3 | 39 / 4 / 0 | 38.4 | 22.3 | 11 |
| S21 1-1 | slow | 10 / 7 / 6 | 4 / 0 / 0 | 33.3 | 21.9 | 2 |
| S4 1-2 | fast | 60 / 11 / 2 | 34 / 3 / 0 | 37.5 | 22.2 | 8 |
| S4 1-2 | slow | 13 / 5 / 4 | 1 / 0 / 0 | 32.7 | 21.9 | 2 |
| S48 1-2 | fast | 30 / 4 / 2 | 26 / 2 / 0 | 37.2 | 22.2 | 13 |
| S48 1-2 | slow | 10 / 5 / 4 | 1 / 0 / 0 | 30.5 | 21.8 | 2 |
| S36 1-1 | fast | 52 / 1 / 0 | 42 / 2 / 0 | 40.4 | 22.3 | 12 |
| S36 1-1 | slow | 9 / 5 / 2 | 4 / 0 / 0 | 33.1 | 21.9 | 2 |
| S34 1-2 | fast | 50 / 4 / 1 | 53 / 2 / 0 | 41.2 | 22.3 | 12 |
| S34 1-2 | slow | 13 / 6 / 5 | 6 / 2 / 1 | 33.5 | 21.9 | 2 |
| S34 1-1 | fast | 40 / 4 / 1 | 45 / 6 / 0 | 35.5 | 22.2 | 12 |
| S34 1-1 | slow | 6 / 2 / 1 | 8 / 3 / 1 | 28.0 | 21.7 | 2 |

## Not done
- S63 1-2: run in the fast range only, as a second look at one peak (no match). Three known objects found. Counts in `results/followup/s0063_1_2_search.json`, not in the sums above.
- S43 1-1: searched in the fast range for one box only (no match), stopped before the final count. No result file.
- Part C fields taken by other workers are in their files. All 128 fields were claimed by 17:26 UTC.
- S28 1-4, S34 1-3 and S34 1-4 were also run by workers M and N. I did not know about the extra workers until 15:27. These are repeats, not extra area.

## Problems
- 11:07: a side job used up the memory and stopped S4 1-4 and S4 1-3. Both were run again in full.
- Before 12:50 my known-object check lacked the lists of recent reports. All fields before that were checked again.
- `tools/c/from_peak.py` used the wrong frame until 10:15 (found by a reviewer). No survey link was made with it before that.
- S22 1-3, S3 1-3, S9 1-4 and S4 1-4 ran with commit 35ee0c5, the rest with 0af6b87.

## Not checked
- Whether the PRF, the orbit limits and the sky positions, which injections share with the search, hide a common error. Known objects are the only outside test.
- Peaks between z 6.5 and 7.4 against known objects. They are in the JSON files.
- Crossing asteroids along each fast peak, one by one.
