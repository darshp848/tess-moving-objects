# Peaks that rest on very little data (worker H, 15:07 UTC, 24 December 2026)

**For the lead.** Some peaks pass all cuts although they use only a few percent of the usual amount of data. They look strong and are probably all false. Nothing was changed in the code, the cuts or the counts. This is a flag to read next to z.

## Update 16:36 UTC: counted again with 268 result files. This replaces the first table

| Weight, share of usual | Forward, known | Forward, unmatched | Reversed | z >= 9: forward known / unmatched / reversed |
|---|---|---|---|---|
| under 5% | 0 | 11 | 9 | 0 / 9 / 3 |
| 5 to 10% | 0 | 9 | 6 | 0 / 5 / 1 |
| 10 to 20% | 0 | 15 | 3 | 0 / 2 / 0 |
| 20 to 50% | 3 | 33 | 9 | 3 / 1 / 0 |
| over 50% | 433 | 265 | 67 | 355 / 57 / 2 |

**Correction.** The first version said that all reversed peaks of z >= 9 have low weight, and that there is none at normal weight. That no longer holds: four of six do. The other two are in S27 1-2 (x 152, y 1119, z 10.0 and x 143, y 1161, z 9.9), side by side, with normal weight. So a normal weight does not make a peak good. Still true: none of the 436 forward peaks with a known object is under 20%.

## First count, about 15:10 UTC

**How it was noticed.** S2 1-2 fast has a reversed peak of z 13.3 at x 1989, y 1979, in a CCD corner. Its eight segments hold a weight of 2.3 in total. The other peaks of that field hold about 567.

**What was counted.** All result files on `lead` and `survey-b` to `survey-n` at about 15:10 UTC (188 files). Peaks that pass the cuts with z >= 7.5. "Weight" is the sum of `segd`, divided by the median over all good peaks of the same file (both directions). "Known" means a match by `search/known.py` only, so "unmatched" still contains known objects that session K or worker D's list can name.

| Weight, share of usual | Forward, known | Forward, unmatched | Reversed | z >= 9: forward known / unmatched / reversed |
|---|---|---|---|---|
| under 5% | 0 | 11 | 8 | 0 / 9 / 3 |
| 5 to 10% | 0 | 5 | 6 | 0 / 4 / 1 |
| 10 to 20% | 0 | 11 | 3 | 0 / 1 / 0 |
| 20 to 50% | 3 | 22 | 3 | 3 / 0 / 0 |
| over 50% | 333 | 140 | 32 | 269 / 34 / 0 |

- All four reversed peaks of z >= 9 are in the first two rows. None of the 336 forward peaks with a known object is below 20%.
- So 13 of the 48 unmatched forward peaks of z >= 9 are in the class under 10%, where every peak that could be judged so far is a reversed one, that is, false.
- With over half of the usual weight there is no reversed peak of z >= 9.

**Why it passes (likely, not proven).** The test "at least 4 segments hold over 3% of the weight each" is relative to the track's own total. A track that runs almost wholly over pixels with next to no weight (saturated stars, CCD edge, dropped blocks) can meet it. S/N is then made from a few remaining, badly behaved pixels.

**One case explained by another worker.** Four of the listed peaks (S32 1-3, weights 1.6 to 3.7) lie along the path of the asteroid (201) Penelope, V 12.1. Worker E had already dropped them for that reason (`STATUS-E.md`), before and without this count.

**Limits.** The classes were chosen after looking at the peaks, so this is a description and not a tested cut. The edges 5, 10, 20 and 50% are round numbers. The same object seen in two sectors counts twice. A real object that is on the CCD for a short time also has low weight; no such object is among the known ones found so far.

**Suggestion.** Before follow-up time is spent on a peak, look at its share. Leave out peaks under 10% in both directions when the pooled forward and reversed counts are compared, and say so. The list below is made again with `python -I tools/h/lowweight.py`.

```
mine s0002_1_2 rev z 13.3 x 1989 y 1979 weight 2.3 of usual 567 []
mine s0002_1_2 rev z 7.8 x 1953 y 1988 weight 12.0 of usual 567 []
mine s0010_1_3 fwd z 7.4 x 643 y 36 weight 70.0 of usual 482 []
mine s0010_1_3_slow fwd z 7.2 x 599 y 29 weight 20.9 of usual 132 []
mine s0019_1_4 fwd z 8.3 x 1214 y 945 weight 80.2 of usual 485 []
lead s0005_1_4_slow rev z 7.9 x 1076 y 529 weight 16.9 of usual 168 []
lead s0061_1_4 fwd z 9.1 x 2043 y 1133 weight 69.1 of usual 482 []
lead s0009_1_3 fwd z 7.9 x 714 y 1812 weight 15.1 of usual 445 []
lead s0009_1_3 fwd z 7.6 x 1678 y 844 weight 85.5 of usual 445 []
lead s0009_1_3 rev z 7.6 x 1205 y 319 weight 20.6 of usual 445 []
survey-b s0002_1_3 rev z 8.1 x 914 y 1690 weight 47.1 of usual 555 []
survey-b s0002_1_3_slow rev z 8.8 x 508 y 1752 weight 1.5 of usual 181 []
survey-b s0003_1_4 rev z 8.0 x 204 y 7 weight 39.3 of usual 465 []
survey-b s0008_1_4 rev z 9.6 x 418 y 183 weight 6.4 of usual 392 []
survey-b s0017_1_4 fwd z 7.6 x 566 y 387 weight 76.8 of usual 426 []
NORMAL WEIGHT survey-b s0027_1_2 rev z 10.0 x 152 y 1119 weight 527 of usual 546
NORMAL WEIGHT survey-b s0027_1_2 rev z 9.9 x 143 y 1161 weight 536 of usual 546
survey-b s0028_1_3_slow fwd z 10.9 x 1894 y 170 weight 1.9 of usual 144 []
survey-b s0031_1_4 fwd z 7.4 x 57 y 89 weight 65.9 of usual 487 []
survey-b s0036_1_3 fwd z 12.9 x 767 y 1159 weight 31.4 of usual 478 []
survey-c s0003_1_1 fwd z 7.8 x 1085 y 811 weight 71.7 of usual 462 []
survey-c s0009_1_4 fwd z 9.9 x 700 y 810 weight 11.7 of usual 486 []
survey-c s0009_1_4 rev z 8.6 x 674 y 811 weight 5.2 of usual 486 []
survey-c s0021_1_3 fwd z 7.6 x 1512 y 596 weight 61.6 of usual 465 []
survey-c s0021_1_3_slow fwd z 11.2 x 868 y 426 weight 5.3 of usual 164 []
survey-c s0028_1_4_slow fwd z 7.5 x 239 y 1929 weight 27.9 of usual 141 []
survey-c s0029_1_4 rev z 7.7 x 1418 y 413 weight 61.2 of usual 479 []
survey-c s0034_1_3 fwd z 9.1 x 1075 y 9 weight 27.2 of usual 511 []
survey-c s0034_1_3 fwd z 7.3 x 1133 y 466 weight 78.3 of usual 511 []
survey-c s0034_1_3 fwd z 7.0 x 804 y 409 weight 83.6 of usual 511 []
survey-c s0034_1_3 fwd z 7.4 x 77 y 1448 weight 93.9 of usual 511 []
survey-c s0034_1_4 fwd z 7.3 x 1556 y 1236 weight 84.2 of usual 504 []
survey-c s0036_1_4 fwd z 11.6 x 1708 y 2035 weight 41.9 of usual 480 []
survey-c s0036_1_4 rev z 9.3 x 1710 y 2036 weight 45.7 of usual 480 []
survey-c s0037_1_4 fwd z 8.1 x 464 y 645 weight 49.9 of usual 504 []
survey-c s0037_1_4_slow fwd z 8.4 x 1519 y 1331 weight 20.0 of usual 162 []
survey-c s0037_1_4_slow rev z 8.6 x 386 y 1937 weight 2.3 of usual 162 []
survey-c s0048_1_2 fwd z 10.2 x 1977 y 1036 weight 41.0 of usual 481 []
survey-d s0001_1_4_slow fwd z 7.5 x 301 y 399 weight 7.9 of usual 158 []
survey-d s0018_1_4 fwd z 7.5 x 48 y 373 weight 59.2 of usual 440 []
survey-d s0020_1_3 fwd z 7.8 x 940 y 2008 weight 70.3 of usual 479 []
survey-d s0020_1_3 fwd z 7.4 x 454 y 1870 weight 86.9 of usual 479 []
survey-d s0033_1_3 fwd z 7.4 x 1206 y 1810 weight 19.5 of usual 506 []
survey-d s0033_1_4 fwd z 9.5 x 1253 y 335 weight 48.0 of usual 506 []
survey-d s0033_1_4 rev z 9.7 x 2013 y 578 weight 1.8 of usual 506 []
survey-d s0033_1_4 rev z 8.1 x 705 y 364 weight 49.5 of usual 506 []
survey-d s0038_1_1_slow fwd z 7.7 x 2033 y 1450 weight 31.4 of usual 166 []
survey-d s0038_1_3 fwd z 7.5 x 1036 y 1296 weight 30.0 of usual 525 []
survey-d s0038_1_3_slow rev z 8.9 x 1067 y 1825 weight 1.3 of usual 166 []
survey-e s0006_1_1 fwd z 7.3 x 138 y 885 weight 37.5 of usual 443 []
survey-e s0006_1_2 fwd z 7.3 x 691 y 128 weight 18.2 of usual 427 []
survey-e s0007_1_4_slow rev z 8.0 x 58 y 371 weight 13.8 of usual 154 []
survey-e s0011_1_3 rev z 7.8 x 1982 y 484 weight 36.6 of usual 438 []
survey-e s0020_1_4 fwd z 12.6 x 2038 y 731 weight 1.2 of usual 450 []
survey-e s0020_1_4 fwd z 9.5 x 1547 y 200 weight 50.2 of usual 450 []
survey-e s0032_1_3 fwd z 9.5 x 1044 y 563 weight 3.7 of usual 525 []
survey-e s0032_1_3 fwd z 10.3 x 836 y 557 weight 3.7 of usual 525 []
survey-e s0032_1_3 fwd z 12.1 x 1499 y 546 weight 2.5 of usual 525 []
survey-e s0032_1_3 fwd z 7.2 x 395 y 204 weight 53.5 of usual 525 []
survey-e s0032_1_3_slow fwd z 13.6 x 731 y 552 weight 1.6 of usual 164 []
survey-e s0032_1_4 rev z 8.0 x 2045 y 1882 weight 69.5 of usual 533 []
survey-e s0037_1_3 fwd z 8.2 x 1570 y 1010 weight 89.8 of usual 495 []
survey-e s0037_1_3 fwd z 7.3 x 1985 y 626 weight 71.8 of usual 495 []
survey-e s0037_1_3_slow fwd z 8.9 x 1444 y 1011 weight 5.7 of usual 152 []
survey-j s0019_1_3 fwd z 8.9 x 435 y 645 weight 75.4 of usual 513 []
survey-j s0027_1_3 fwd z 9.1 x 2035 y 756 weight 5.5 of usual 521 []
survey-j s0031_1_3 fwd z 8.1 x 198 y 1107 weight 74.7 of usual 517 []
survey-m s0027_1_4 fwd z 8.3 x 262 y 327 weight 24.9 of usual 495 []
survey-m s0028_1_1 fwd z 8.2 x 1127 y 1789 weight 28.1 of usual 463 []
survey-m s0028_1_1 fwd z 7.8 x 692 y 1151 weight 38.2 of usual 463 []
survey-n s0009_1_1 fwd z 7.7 x 596 y 1830 weight 76.5 of usual 486 []
268 results; peaks at z >= 7: {'fwd': 1657, 'rev': 538}
0 to 5% {'fwd unmatched': 11, 'rev': 9} of these z >= 9: {'fwd unmatched': 9, 'rev': 3}
5 to 10% {'fwd unmatched': 9, 'rev': 6} of these z >= 9: {'fwd unmatched': 5, 'rev': 1}
10 to 20% {'fwd unmatched': 15, 'rev': 3} of these z >= 9: {'fwd unmatched': 2, 'rev': 0}
20 to 50% {'fwd known': 3, 'fwd unmatched': 33, 'rev': 9} of these z >= 9: {'fwd known': 3, 'fwd unmatched': 1, 'rev': 0}
over 50% {'fwd known': 433, 'fwd unmatched': 265, 'rev': 67} of these z >= 9: {'fwd known': 355, 'fwd unmatched': 57, 'rev': 2}
```
