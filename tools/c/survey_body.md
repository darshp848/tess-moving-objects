# SURVEY-C: result of survey worker C

24 December 2026, @NOW UTC. Private. Nothing was sent to anyone.

**Answer.** @N CCD-sectors were searched. 156 forward peaks reached z 7.5. 110 match a catalogued object directly, 12 more are objects that lists or other sessions name, 23 are artefacts, and 11 were left. Of those 11, two are confirmed from the ground, one was tested and is probably false, and eight are open or weak.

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
| 6 to 18 px/day | @FF | @FU | @FR |
| 1 to 6 px/day | @SF | @SU | @SR |

In the fast range the forward surplus below z 8 is not evidence of objects: the Fable review shows that reversed tracks undercount false peaks there. S22 1-3 slow gets nine more reversed and three more forward peaks at 7.5 with the later segment test, all in one strip of columns; they are not in the table.

## Area and depth
- @N CCD-sectors of 143 square degrees each: @AREA square degrees, counting repeated sky every time.
- 50% recovery, scaled from the lead's blind test in S22 1-4 (V 22.03 fast, 21.59 slow) with each field's own injections: fast @VF; slow @VS. **This is a scaling, not a blind recovery test in each field.**
- Known objects brighter than V 21.5, on the CCD at least 17 days: slow range 23 of 25 found, fast range 11 of 18. The two slow and three of the seven fast misses have orbits from 2 to 3 days of data or code 6; the other four fast ones move steeply across the ecliptic, outside the search grid. See `results/part-c/known_misses.md`.

| Field | Range | Forward 6.5 / 7 / 7.5 | Reversed 6.5 / 7 / 7.5 | Median S/N at V 20.5 | V at 50%, scaled | Minutes |
|---|---|---|---|---|---|---|
@ROWS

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
