# Notes to the data tables

Made on 25 December 2026 by an AI session from the public repository, read with `git show`; nothing in the repository was changed and no image was opened. Sources are given as branch:path:line. "Derived" marks a number computed here that no file states. Rebuild everything: `python -X utf8 scripts/build_tables.py` (`common.py` reads the files, the `check_*.py` scripts are the tests behind the statements below).

## What does not hold as written (read first)

1. **"130 survey fields" are 128 planned fields plus two extra ones.** `lead:FIELDS.csv` has 128 fields, all searched. S46 1-4 and S48 1-2 are not in it. Worker D calls S46 1-4 a second epoch (`survey-d:SURVEY-D.md:6`), and says it lies near quadrature with "most of them probably faint asteroids" (`survey-d:SURVEY-D.md:66`). It alone gives 38 of the 354 fast forward peaks, 36 of the 228 unmatched ones, 28 of the 132 unmatched ones at 14 px/day and more, and no reversed one. Without these two fields (derived):

   | z >= 7.5 | forward | known | reversed |
   |---|---|---|---|
   | slow | 412 | 308 | 28 |
   | fast, under 14 px/day | 185 | 97 | 33 |
   | fast, 14 px/day and more | 129 | 26 | 18 |

2. **"23 second-look fields" is the count of 18:19 UTC and is not complete.** The files hold 32 (see fields.csv). Three finished later. Six were never read by the counting program, among them S47 1-1 (second sector of A14) and S64 2-4 (third sector of A16).
3. **"73 of 79" and "182 of 213" (well-known orbits) come from 121 fields, "91 of 106" and "199 of 248" from 130.** They must not be set side by side as parts of one sample.
4. **"Found" in 91 of 106 and 199 of 248 means a matched peak of z >= 7.5, whether or not it passes the cuts.** With the cuts, as for every forward and reversed count, it is 90 of 106 and 197 of 248.
5. **"99 against 38 to 57" is not the last list.** It is the round of 18:05 UTC. The last round (18:45 UTC, on the branch since 18:52) has 114 links against 48 to 83. `main:FINDINGS.md:62` says "in the last list 99", which is out of date.
6. **The "three test fields" with planted objects are not three of the four test fields.** Planted: S19 1-2 and S23 1-2 (test fields), S22 1-4 and S39 1-3 (survey fields). The four test fields are S19 1-1, 1-2, 1-4 and S23 1-2.
7. **These counts are sightings, not objects.** Down to V 22: 106 fast sightings of 87 objects, 248 slow sightings of 160 objects (derived).

## 1. fields.csv (182 rows)

- **Source of the list:** the per-field JSON files `results/part-*/sSSSS_C_K[_slow].json` on `lead` and `survey-b, c, d, e, h, j, m, n`, first file per field and range as in `lead:search/collect.py`; `survey-p:results/part-p/`; and the runs that program does not read. Each row names its file. Compared with `lead:results/checks/fields_done.json`.
- **Counts:**

  | set | rows | fast and slow | slow only | fast only | in the report's count |
  |---|---|---|---|---|---|
  | survey | 130 | 130 | 0 | 0 | 130 |
  | test | 4 | 4 | 0 | 0 | 4 |
  | second look | 32 | 22 | 9 | 1 | 23 (16 both, 7 slow only) |
  | survey-p | 14 | 11 | 3 | 0 | later run |
  | method test (wider) | 2 | 2 | 0 | 0 | no |

- **Reproduced:** 130 + 4 + 23 (all in `fields_done.json`, all with result files), 14 for survey-p, 25 field runs there. All 25 rows of the table in `survey-p:survey-p/RESULT.md` agree in counts at 7.5 and in the depth estimate.
- **The nine second looks outside the count:** S67 1-4, S89 2-1, S106 1-2 (finished 18:28 to 18:54 UTC); S47 1-1, S64 2-4, S65 1-1, S96 1-2 (`linker:results/part-p/`); S46 3-2 (`survey-d:results/part-d/epoch2/`); S63 1-2 (`survey-c:results/followup/s0063_1_2_search.json`).
- **S44 1-1 and S44 1-3** were run as a test of the method on the ecliptic (`wider:results/wider/PLAN.md`); by its own words not survey fields.
- **Centers:** `survey-p:survey-p/allsky_*.csv` and `fields_42_46.csv`, from the image headers, middle of the chip, J2000. For S35 2-3, S62 2-4, S64 2-4, S89 2-1 no table has a center; computed here from the headers in `known-desk:results/known-desk/meta/` (same method agrees with the tables within 0.006 deg on 26 fields). `lead:FIELDS.csv` repeats the coordinates of two years before for Sectors 27 to 39 and says they are only close (`lead:PROTOCOL.md`, "Field order"); it was not used.
- **V50_fast_estimate, V50_slow_estimate:** the estimate of `lead:results/checks/depth_by_field.py`: 20.5 + 2.5 log10(median S/N of objects planted at V 20.5 / K), K 7.79 fast and 8.25 slow. An estimate, not a blind test; S42 1-2 slow tested 0.4 mag shallower.
- Repeat runs of a field are not listed again: mask test S9 1-3, `refloor`, `chip-gap`, duplicates by two workers.

## 2. known.csv (721 rows)

- **Source:** `known_in_range` in the 130 survey files. Rule as in `lead:results/checks/known_recovery.py:11`: beyond 4.5 au, on the chip 20 days or more, V under 22.5 (the files stop there). One row per object, field and range. Test, second-look and survey-p fields are left out, as in the report.
- **found** follows the report (z >= 7.5). **found_and_passes_cuts** needs a peak that passes the cuts. They differ for four rows: (471149) 2010 FB49 S23 1-4 V 21.6 and (696315) Petraios S23 1-4 V 22.01 (fast); (729174) 2011 BR163 S21 1-4 V 21.88 and 2026 BS14 S35 1-2 V 21.62 (slow). Reason: `lead:search/field.py:43` takes the largest z of all matched peaks.
- **z** is given also for matched peaks under 7.5 (from 6.0); empty means no matched peak.
- V is the catalogue's prediction; it can be wrong by 0.3 mag (`lead:search/known.py`, head).

| Claim | Files | Result |
|---|---|---|
| fast, down to V 22: 91 of 106 | 91 of 106 (90 with cuts) | reproduced |
| slow, down to V 22: 199 of 248 | 199 of 248 (197 with cuts) | reproduced |
| brighter than V 21, missed 6 of 38 (fast) | 6 of 38 | reproduced |
| brighter than V 21, missed 4 of 64 (slow) | 4 of 64 | reproduced |
| well-known orbits 73 of 79, 182 of 213 | totals only, `wider:results/wider/recovery_by_orbit.json`, `wider:WIDER.md:23` | **cannot be recomputed** |

- **Well-known orbits:** the list of which object belongs to which class is not in the files. Session V read the number of oppositions from the Minor Planet Center's orbit file (`wider:results/wider/q.py`), which is not in the repository. So the column `well_known_orbit` says "not in the files" in every row. `object_type` (numbered, unnumbered, comet) is only read off the name and is not a replacement.
- What the totals say: 121 fields per range (`wider:WIDER.md`, "Lost objects"; `wider:results/wider/misses.json`), "sound" = two or more oppositions. Fast: 73 of 79 sound, 0 of 5 one opposition, 10 of 16 comets, together 83 of 100. Slow: 182 of 213, 3 of 21, no comets, together 185 of 234. This count needs a peak that passes the cuts.
- Rebuilding the state of the branches at 16:51 UTC gives 121 fields per range and 234 slow objects, but 99 fast ones and slightly other found counts (`scripts/check_snapshot.py`). The exact list of the 121 fields is not in the files.
- By name there are 15 comets down to V 22 in the 130 fields, 10 found; session V counts 16 in 121 fields. Its class is "not found in the orbit file", so one non-comet may be in it. Not resolved.

## 3. completeness.csv (184 rows) and completeness_v50.csv (54 rows)

- **Known objects:** from known.csv, in 0.25 mag bins, 0.5 mag bins, and the report's five bins (choose one `kind`; they overlap). Errors are 1-sigma Wilson ranges (derived).
- **Planted objects:** `lead:results/gates/injection_*.txt` (S19 1-2, S22 1-4, S23 1-2, S39 1-3; 400 each per range; 200 backward ones in S22 1-4) and `survey-p:survey-p/test_s0042_1_2.json`, `test_s0043_1_3.json`, `test_s0070_1_3.json`. The first set prints fractions with two decimals; the counts are n times the fraction and are unambiguous.
- S39 1-3: only 250 (fast) and 249 (slow) of the 400 are in the printed table; the others are brighter than V 20.5 and are not tabulated.
- **V against speed as a grid is not in the files.** By speed they give only n, the 50% magnitude and the ceiling (completeness_v50.csv). The lists of single planted objects were not kept.
- Planted V assumes V - T = 0.65.

### 50% magnitudes the files state
| What | Fast | Slow | Source |
|---|---|---|---|
| Planted, S19 1-2 | 21.98 | 21.67 | `lead:results/gates/injection_s0019_1_2_fast.txt:13`, `..._slow.txt:13` |
| Planted, S22 1-4 | 22.03 | 21.59 | `lead:results/gates/injection_s0022_1_4_fast.txt:13`, `..._slow.txt:13` |
| Planted, S23 1-2 | 22.15 | 21.84 | `lead:results/gates/injection_s0023_1_2_fast.txt:13`, `..._slow.txt:13` |
| Planted, S39 1-3 (Milky Way) | 21.16 | 20.62 | `lead:results/gates/injection_s0039_1_3_fast.txt:13`, `..._slow.txt:13` |
| Planted backward, S22 1-4 | 22.43 | - | `lead:results/gates/injection_s0022_1_4_backward.txt:9`; beyond the faintest planted (V 22.0), so an extrapolation |
| Planted, survey-p | S43 1-3 21.86 | S42 1-2 20.77, S43 1-3 21.65, S70 1-3 21.55 | `survey-p:survey-p/test_*.json` |
| Estimate, median of 134 fields (10 to 90%) | 22.06 (21.78 to 22.27) | 21.70 (21.26 to 21.99) | `lead:results/checks/depth_by_field_summary.json` |
| Real known objects, "about V 22.1" | 22.15 +- 0.04 (167 sightings) | 22.09 +- 0.05 (550) | `checks:CHECKS-LOG.md:140`; earlier 22.14 +- 0.04 (164) and 22.09 +- 0.05 (536), `main:assistant/papers-check/methods.md:56-57` |
| Real known objects, refitted here | 22.15 +- 0.04 (169), ceiling 0.86 | 22.09 +- 0.05 (552), ceiling 0.90 | known.csv, same formula (derived) |

- The report's depth table (`lead:REPORT.md:30-32`) reproduces: 22.0 to 22.15 and 21.6 to 21.8; 21.2 and 20.6; 22.1 and 21.7.
- "At most 73% are found in two of the test fields" (slow) reproduces: ceiling 0.73 in S23 1-2 and S39 1-3; 0.89 in S19 1-2, 0.93 in S22 1-4.
- Planted and real limits differ in the slow range by 0.3 to 0.5 mag. `main:assistant/papers-check/methods.md` explains it by color: V - T of about 0.95 would remove it.

## 4. counts.csv (69 rows)

- **Source:** `peaks` in the 130 survey files; peaks that pass the cuts, at least z_min; speed = length of (vx, vy). `forward_known` = the pipeline's own match to a catalogued object. The files store peaks from z 6.5.
- **Reproduced exactly** (`lead:REPORT.md:41-43`): slow 423 / 316 / 28; fast under 14 px/day 196 / 100 / 33; fast 14 and more 158 / 26 / 18. The peak lists also reproduce every `count` block in the 260 files and the totals of `lead:results/pooled.json`.
- "Known" leaves out objects identified later from other lists (the "38 more signals" of the report), so forward_not_matched is not a count of unidentified signals.
- Highest reversed peak: z 8.93 slow, 13.28 fast (derived). At 14 px/day and more the reversed count is not a fair measure of chance (`lead:REPORT.md:46`).

## 5. Other numbers

**False signals in shuffled images: 1.2 +- 0.4 per field** (fast range, z >= 7.5). `fable-review:review/reversed/README.md:354`: 7 peaks in 6 shuffles of 3 fields; 0.7 +- 0.3 under 14 px/day, 0.5 +- 0.3 above. Checked against the tables there: S7 1-4 1 + 0 + 1 (lines 129 to 131), S2 1-3 3 + 2 (217, 218), S7 1-3 0 (230). The error is the Poisson error of 7 counts only, and 30-minute sectors only. Line 355: 140 +- 53 expected in 120 fields, 195 found without a match. For 130 fields that would be 152 +- 57 against 228 (derived). Session survey-p adds one fast shuffle (S43 1-3: 1 forward peak) and two slow ones (0 and 0), `survey-p:survey-p/test_s0043_1_3.json`.

**Chance pairs.** Links between two sectors without a known object, under the limit of 0.01:

| Round | Links | (a) reversed lists, scaled | (a2) reversed, random places | (b) forward, random places | Source |
|---|---|---|---|---|---|
| 18:05 UTC, the one quoted | 99 | 57.4 | 41.4 | 38.0 | `linker` commit a550c1a5, `LINKS.md:230, 239-242`; `lead:results/OBJECTS.md:70`; `lead:REPORT.md:71` |
| 18:45 UTC, the last | 114 | 83.3 | 58.5 | 48.5 | `linker:LINKS.md:267, 276-279` |

Known objects as a test of the linker: 186 of 188 pairs pass in the 18:05 round, 200 of 202 in the last. Reversed links before scaling: 18 and 24, so (a) rests on few counts.

**Images used** (field `frames`, images left after the quality flags; sums are derived): 283,452 in the 130 survey fields (968 to 3,879 each), 477,979 in the 157 fields of the report, 84,200 in the 14 of survey-p. S63 1-2: not in the files.

**Data volume:** about 21 GB per field for Sectors 1 to 26, 63 GB for 27 to 55, 200 GB from 56 (`lead:BRIEF.md:36`; `lead:READY.md:14` says 65 GB for 27 to 39). These are estimates made before the run. The total volume read is not in the files; 76 fields x 21 GB + 54 x 63 GB would be about 5.0 TB for the survey (derived).

**Area:** 143 square degrees per field (`survey-c:SURVEY-C.md:49`; `survey-e:SURVEY-E.md:25` uses 134). survey-p: 1,172 square degrees not searched before (`survey-p:survey-p/RESULT.md:12`). The distinct sky area of the 130 fields is not in the files; many show the same sky two years apart.

**Computing time:**
- Stated: about 10 to 13 minutes per field (`lead:READY.md:13`); about 12 minutes, of which load 26%, clean 28%, search 30%, depth 17%, from 285 records (`lead:ADVICE.md:305`); median 13.8 minutes (`wider:results/wider/lost_time.md:18`).
- From the `seconds` fields (derived): median 13.7 minutes for both ranges together (12.0 for Sectors 1 to 26, 15.7 from 27), 30.0 machine-hours for the 130 fields. `seconds` leaves out the known-object list and the report, 196 and 151 s in one field (`speed:SPEED.md:29`).
- Machine: 4 virtual cores with AVX-512, 15 GB memory (`lead:STATUS.md:45`). A faster version, not used for the survey, takes 4.5 minutes instead of 13.6 (`speed:SPEED.md:4`).

**Trial orbits per field:** 64 tiles of 256 x 256 pixels, each with its own set of orbits, each orbit summed at every pixel of the tile; the same number for the reversed search.
- Slow: 58,392 orbits in S7 1-4 (`fable-review:review/reversed/README.md:30`); 62,782 in S19 1-4, 78,577 in S23 1-2, 81,988 in S50 1-2 (sums of `ntrack` in `lead:results/records/scratch/*/peaks_slow_fwd.json`).
- Fast: 15,000 to 35,000 per tile is the usual range (`survey-n:STATUS-N.md:18`), so 1.0 to 2.2 million per field (derived); far from opposition up to 268,000 per tile (`survey-n:STATUS-N.md:23`). Exact totals per field are not in the files.
- The report's "millions of possible orbits" (`lead:REPORT.md:21`) fits the fast range only; the slow range has 60,000 to 80,000.
