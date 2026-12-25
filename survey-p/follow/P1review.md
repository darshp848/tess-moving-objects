# P1: review of the two-sector link, and of RESULT.md

25 December 2026, 05:39 to 05:45 UTC. AI reviewer session (Fable); no astronomer has checked this. Nothing was sent to anyone. Script: `P1review/`.
**Verdict: the link holds as a link between two TESS peaks. I could not break it in this time. Words: "linked candidate in TESS, not seen from the ground". Not "object"; "Centaur" only with "if".**

## The link
- **Box first: yes.** `P1/box_s0070.json` reached origin at 02:36:04 UTC and is unchanged. Field result: 05:28. `FIELD-RULE.md` took S70 1-3 in, out and in again (02:24, 02:36, 03:31), each time before it was loaded. The reasons came from P1's ground results, not from Sector 70.
- **The test is not loose in speed.** Twelve other forward peaks lie in the box; all fail the speed step. Of 315 forward peaks 10 have P1's speed within 1 px/day; only the linked one (z 11.5) is above z 7.6.
- **The test is loose in place.** The linked peak, moved 100 to 400 px, lands in the band 16 times of 200 and links 7 times.
- **The chance number.** `match_s0070_1_3.json` gives 0.0 chance links from shifted forward and reversed peaks (65,200 tries; only about 75 reached the orbit step). 0.035 is another thing: the share of shifts at which the linked peak itself still links. 0.03 is a fair order of size, not the file's count.
- **Saturn.** In Sector 83 P1 moves by -260.9 and +12.8 arcsec a day along and across the ecliptic; Saturn by -265.0 and -0.5 (own number, geocentre). P1 drifts 15 px across Saturn's motion in the sector, so a reflection that follows Saturn rigidly does not fit. Changing scattered light is not excluded. Sector 70 and asteroid light: not checked.
- **Ground:** eight nights that count show nothing (expected S/N 7.6 to 54, highest 3.7). The DECam region is 77% usable.

## RESULT.md against the files
1. "77 fast forward peaks, 60 of them known": the file has 52 known; 60 is the count at z 8.
2. P1 speed in Sector 70 is 10.55 px/day, not 10.4.
3. Fresh sky: 1,170, 1,172 and 1,186 square degrees in one text; the table sums to 1,185 with Sector 42, about 1,040 without.
4. "Chance links expected: 0.03": see above.
5. "No reviewer has tried to break the link": one has now, briefly.
