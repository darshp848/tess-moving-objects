# SPEED: the same search in less time (session R, branch `speed`)

## For the lead (18:50 UTC, 24 December 2026)
**A field takes 4.5 minutes instead of 13.6 on the same 4 cores, and the peak lists are the same.** (S19 1-2, inside a row of fields. The first field of a row also waits for its own load.) Nothing changes unless you switch it on. Survey sessions: adopt nothing until the lead has written an entry in `PROTOCOL.md`.

- **To take it:** `git fetch origin speed && git checkout origin/speed -- search` on `lead`. Or `git apply speed/fast.patch`. The patch was checked against `lead` and the survey branches b, d, h, j, m and n (at 18:10 UTC). It does not apply on `survey-c` and `survey-e`: they hold an older `search/load.py` and must merge `lead` first.
- **Switch:** `TESS_FAST=1` in front of the usual command. Without it the old code runs. `TESS_FAST=load,clean,search,depth,report,ahead` picks parts.
- **Overlap:** add `next=SECTOR,CAM,CCD` to the command and that field loads while this one is computed. Or put fields in a text file: `TESS_FAST=1 python -m search.chain QUEUE.txt PART`. Add `slow` for the slow range alone (about one minute of computing). The queue was tried with three lines, one of them a field that does not exist: it was tried twice, passed over and named at the end.
- **Same results:** both test fields pass every point of the pass line below.
- **Connections:** my task allowed 4 to one host, so the new loader uses 4. `TESS_CONN=8` gives the old number, which `CLAUDE.md` allows. I have not run it with 8. (My runs of the unchanged code used its own 8, over the limit in my task. The list of known objects asks JPL with 6 at a time, old and new.) For sectors from 27 on it should matter, because the load is then the slowest part.
- **Memory:** at most 7.6 GB in use, with the next field loading. Do not run a second heavy job beside it.
- **Suggestion for the `PROTOCOL.md` entry:** "From field X on, run with `TESS_FAST=1`. Peak lists agree with the old code to 0.0001 in z on S22 1-4 and S19 1-2, so old and new fields stay comparable and none is run again."

## Seconds per field, before and after
Measured, one job at a time. "Old" is `origin/lead` without changes. "In a row" is the new code with the next field loading at the same time.

| Step | S22 1-4 (sparse) old | new, alone | new, in a row | S19 1-2 (crowded) old | new, alone | new, in a row |
|---|---|---|---|---|---|---|
| load | 118 | 201 | 145 (first of the row) | 104 | 145 | **0** |
| list of known objects | 196 (146 of it once per 13 sectors) | 29 | 0, made while loading | on file | on file | on file |
| clean, fast range | 217 | 78 | 104 | 185 | 85 | 78 |
| search, fast, both ways | 217 | 91 | 100 | 239 | 101 | 124 |
| depth, report, pictures, fast | 270 | 53 | 27 | 148 | 39 | 27 |
| slow range, all | 161 | 60 | 51 | 141 | 47 | 42 |
| **sum** | **1,180** | **512** | **429** | **817** | **419** | **272** |

The new loader had 4 connections, the old one 8, and the network changed from hour to hour (112 to 157 MB/s with 4, about 210 MB/s with 8). So load times are not a fair comparison. CPU time per frame is: 0.26 s before, 0.12 s now. "New, alone" for S22 is made of two runs: the load of the first one, the rest from the second.

**The old records miss time.** `seconds` leaves out the list of known objects and the report. In S22 1-4 that was 196 s and 151 s. The report read the 1 MB list again and worked out all places again for every single peak.

## What each change does

| Change | Seconds saved per field | Same result? | Idea from |
|---|---|---|---|
| Next field loads during the computing | the load, 104 to 201 | cubes are bit-identical | plain engineering, no paper |
| Report: places of known objects once per field, not once per peak; image stamps in C | about 60 to 140 | equal | Fable review of the code and my timing |
| Clean: work in pieces that fit the cache, medians by a sorting network, filter in C | 100 to 139 fast, 25 to 32 slow | N and D cubes equal in every value compared (each 25th bin) | memory traffic as the limit: Novotny et al. 2023, arXiv:2311.05341, Sections 2 and 3 |
| Search: track list, noise sample and refinement in C | about 70 | to about 1e-5 | own timing: they took more than half of the search |
| Search: a lower bound of the variance for each small piece, so that hopeless pieces are dropped before the variance is read | about 30 (with the next two) | map is bit-identical | early stopping: Kumar & Zackay 2026, arXiv:2607.07700, Section 5.4. I use an exact bound, not their statistical cut |
| Search: first look in 8-bit numbers, 16-bit sums only where needed | see above | map is bit-identical, by a bound on the largest possible sum | small numbers: Zackay & Ofek 2017, arXiv:1411.5373, Section 6; Stanescu et al. 2025, EPSC-DPS2025-1403 (abstract only) |
| Search: byte sums split in odd and even bytes; one plan for both directions | see above | bit-identical | same |
| Depth: planted objects only in the two strips that are cleaned; no copy of the 5 GB cube | 65 to 100 fast, 40 to 60 slow | figures equal | Fable review |
| Known-object list beside the load | 29 to 50, and 146 once per 13 sectors | same program | - |

Seconds per part of the search are from single tiles, so they are rough. The literature search is in `speed/LITERATURE-SPEED.md`, with paper, section, licence, and what was not found.

## Tests against the pass line

| Point | S22 1-4 | S19 1-2 |
|---|---|---|
| Old code on this machine against the file | equal, z within 0.003 (147 peaks) | equal (187 peaks) |
| 1. peaks of z 6.5 and more, fast and slow, forward and reversed | 147 of 147, also those that fail the cuts; largest difference under 0.0001 | 187 of 187, the same |
| 2. additional peaks over 7.5 | none | none |
| 3. planted objects found, old / new | fast 281 / 281, slow 203 / 203 of 400 each | fast 273 / 273, slow 195 / 195 of 400 each |
| ... found by one code only | none | none |
| 4. depth figure | equal | equal |
| all raw hits of the tiles, before the cuts | 1,579 of 1,579 within 0.00001 | 3,880 of 3,881 within 0.0001; one differs by 0.004 in z and 0.06 pixel |
| **Result** | **pass** | **pass** |

**A third field, S23 1-2, against its record on file** (no old run on this machine, no planted objects): fast range 501 of 501 peaks equal, depth equal, 261 s for the field with nothing loading beside it. Slow range: the record is older than the change of the slow cuts at 10:50 UTC, so the verdicts differ for 11 peaks and the list after removal of duplicates is not the same. All 93 recorded peaks are in the new raw hits, within 0.0001.

**A field with 10-minute frames, S35 1-1, against the record of survey session B, made on another machine** (18:50 UTC): 166 of 166 peaks equal, both ranges, both directions; depth figures equal. Load 376 s with 4 connections, then 167 s for everything else. The record says 356 s with 8, then 505 s for the steps it lists. On the same field the slow range was also run on this branch with the switch off: 20 of 20 peaks equal, so the old path is unchanged.

Loader on other data: two bins each of S2 1-3, S33 1-3 (10-minute frames) and S61 1-4 (200-second frames) are bit-identical.

## What failed or brought nothing
1. **First version of the cleaning step: failed point 1.** It took the 32 strongest components from another solver and summed in pieces. Only 0.2% of the 8-bit values changed, by one step. Still, in S22 1-4 one forward peak (z 6.74) and one reversed peak (z 6.66) that pass the cuts were not matched, and two others came in. The last component is decided by rounding, and weak peaks follow it. The step now uses the old solver and the same order of sums. That costs about 7 s per field. Records: `results/speed/failed_clean_v1_*`.
2. **First version of the 8-bit first look: not exact.** Sums were cut at 127, and 5 raw hits of 1,579 in S22 1-4 changed. None was in the final list, so the pass line was met. I replaced it all the same, because a real object beside a bad segment could have been lost.
3. **Sharing sums between tracks (ESAM, Gupta et al. 2024, arXiv:2412.10678, Section 2.1): no gain here.** I counted before writing code: 63 to 67% of the pairs of segment sums are unique, and 88 to 90% of the groups of four. A third level would cost as much as it saves, unless tracks are rounded more coarsely.
4. **Smaller blocks of rows in the grid sum** (2 or 4 instead of 8): slower.
5. **Not tried, because they change results:** statistical early stopping, a coarser first grid, a hexagonal grid of speeds, randomized decomposition, one background per bin instead of per frame. The first and third might give a factor of 1.3 to 1.5 on the grid sums, which now take about a quarter of a field.

## What the whole archive would cost
Frames counted for camera 1 CCD 1 in 21 sectors: about 1,200 per CCD in Sectors 1 to 26, 3,500 in 27 to 55, 11,000 from 56 on (21, 62 and 194 GB). The bucket holds sectors up to 111 now. I spread 1,600 fields evenly over them. That gives about 190 TB.

| Machine | Time | Kind of number |
|---|---|---|
| 4 cores, old code, 8 connections | about 27 days | estimate from two measured fields |
| 4 cores, new code, 4 connections at 145 MB/s | about 16 days | estimate from measured steps |
| 4 cores, new code, 8 connections at 193 MB/s | about 12 days | estimate, new loader not run with 8 |
| 64 cores, 16 fields at a time | about 13 hours of computing, but only if 4 GB/s arrive. At 193 MB/s the download alone takes 11 days | estimate |
| one graphics card | 1 minute or less of computing per field (guess), the same 11 days of download | guess. For comparison: Han et al. 2026, arXiv:2611.18452, give 90 s per CCD on an H200 for the slow range |

- **By sector:** Sectors 1 to 26 cost about 4.6 minutes a field, 27 to 55 about 6 to 7, from 56 on 17 to 22. Three quarters of the total goes to Sectors 56 and later, all of it waiting for data.
- **So the next gain is the network, not the code.** More connections need the owner's agreement, because the rule is 8 to one host. More cores or a graphics card do not help before that. Several small machines, each with its own 8 connections, share the work without loss: 9 machines would need about a day and a half.
- These numbers are for loading and searching only. Vetting, follow-up and time between fields come on top. Session V measured about 9 of 39 machine-hours without a running field.

## What I did not check
- No full field with 200-second frames was run with the new code, only the loader on two bins. The number of time bins is about the same there, so I expect no difference in the later steps.
- No planted objects in S23 1-2 and S35 1-1.
- No completeness by magnitude was fitted. The planted objects were compared one by one instead, which is stricter.
- Backward orbits, very short sectors and frames with infinite pixels: the last only on made-up data.
- Another processor. The code needs AVX-512, as before. S35 1-1 and its record come from two cloud machines, whose processor types I did not compare. On a different type, rounding and so the weakest peaks could differ. That holds for the old code too.
- The old code was timed once per field. Times vary by perhaps 10 to 20%: my own small tests ran beside some of the timings of S22 1-4.
- A run with 8 connections, and two new-code fields at once on one machine.
- A Fable subagent reviewed the patch (18:05 UTC). Its points on infinite pixels, two loaders for one field, a library that did not follow `stack.c`, and records with the switch off are fixed. It did not run the pipeline.

## How to repeat the tests
`speed/compare.py` and `speed/records.py` (peak lists), `speed/raw_hits.py` (hits before the cuts), `speed/planted.py` (planted objects), `speed/equal_cubes.py`, `speed/test_kernels.py`, `speed/test_tile.py`, `speed/grid.py`, `speed/test_load.py` (pieces), `speed/monitor.py` with `speed/steps.py` (times). Records are in `results/speed/`, logs in `speed/log_*.txt`.

## Pass line (written 16:51 UTC, before any change to the code and before any baseline result was read)

Test fields: **S22 1-4** (sparse, 1,248 frames) and **S19 1-2** (crowded, 1,155 frames). Both have been searched before. The reference is the unchanged code of `origin/lead` run on this machine from download to peak list. It is first compared with the lists on file.

A version passes only if all of this holds, on both fields, fast and slow range, forward and reversed:
1. **Peaks.** Every peak of the reference list (final list: after cuts, local S/N and removal of duplicates) with z of 6.5 or more is in the new list within 0.1 in z, 0.5 pixel and 0.1 pixel a day. The new z may be under 6.5 by that 0.1. The place is the one at mid-sector.
2. **No additional peak over 7.5** in the new list.
3. **Planted objects.** At least 200 for each range, put into the images before star subtraction, same objects for both versions, blind search, same rule for "found" as in `PROTOCOL.md` (3 px, 0.35 px/day, z 7.5, cuts). The number found may differ by at most the counting error of the pairs: |only old - only new| <= sqrt(only old + only new), and never by more than 2% of all planted.
4. **Depth figure** (`depth.py`, S/N of V 20.5): median within 2% of the reference where that step is changed.

Also reported, without a limit: all raw hits per tile before the cuts, and new peaks between 6.5 and 7.5.
A version that fails stays in this file as failed. If a limit turns out to be tighter than the difference between two runs of the unchanged code, I say so and do not move the limit.

Times are wall-clock from the machine, one heavy job at a time. CPU use, network and memory are sampled every second (`speed/monitor.py`).
