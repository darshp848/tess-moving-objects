# Three sectors added together (session T, 24 December 2026)

Written 18:05 UTC. Pilot: S19 camera 1 chip 4 with S59 1-4 and S73 1-3, slow range, 1 to 6 px/day. Rules: `THREE-SECTOR-RULES.md`. Code: `three/`. Nothing was sent to anyone.

## Answer
**It works, but it gains little: 0.06 +- 0.03 mag at 50% found, against the present rule. That is under the 0.15 mag set beforehand, so the pilot stops here.** The real peaks were not opened, apart from the two known answers. The second set of fields was not run.

- Both known answers come back at the right places.
- The limit is not the sum of the three sectors. It is the need for a peak of 6.0 in one fixed sector, S19.
- Starting from any of the three sectors gains more, about 0.13 mag, but it also raises the pass line. It did not reach 0.15 either.

## What was done
1. First-sector peaks with z >= 6.0 after the standard cuts: 34.
2. For each peak, all bound forward orbits that fit it were carried to both later sectors. A later sector needs no peak of its own: every track with S/N 2.8 or more is tried (3.4 or more in at least one of the two). The best 30 orbits per peak are refined with direct sums in all three sectors.
3. Joint S/N = sum of the three, weighted by the depth of each sector. S19 counts with at most 7, so that a strong S19 peak cannot pass on noise.
4. 800 objects were planted before star cleaning, on random bound orbits that are on all three chips: 400 at V 21.5 to 23.0 as planned, and 400 at V 20.25 to 21.5. The second group was added because the 50% points turned out to lie near V 21.3.

## Pass line and false alarms
**Joint S/N 9.8 or more, each later sector 3.0 or more.** Pushed alone at 17:37 UTC, before the known answers were opened.

| Line | False passes in 500 shifted sets | Per pilot | Upper 95% limit |
|---|---|---|---|
| 9.5 | 61 | 0.122 | 0.151 |
| 9.7 | 40 | 0.080 | 0.104 |
| **9.8** | **31** | **0.062** | **0.084** |
| 10.0 | 21 | 0.042 | 0.061 |

Each set repeats the whole search for all 34 peaks at shifted places, so the many paths tried are counted. The chip is not equally noisy: weighted to the rows of S73 where the real strips lie, the figure at 9.8 is 0.074.

## Gain
| Rule | Found of 800 | V at 50% | Three together, compared with it |
|---|---|---|---|
| Three sectors together, line 9.8 | 313 | 21.34 +- 0.04 | |
| **Present rule: S19 6.5, then S59 or S73 6.5** | 298 | 21.28 +- 0.04 | **+0.06 +- 0.03** (95%: 0.01 to 0.11) |
| Follow-up rule: S19 7.5, then 6.5 | 279 | 21.24 +- 0.04 | +0.10 +- 0.03 |
| Any two of the three at 6.5 | 314 | 21.32 +- 0.04 | +0.03 +- 0.03 |
| Present rule or three together | 332 | 21.37 +- 0.04 | |

- The suggested line (plain joint S/N 10, without the cap) gives nearly the same: 311 found, V 21.34.
- The two rules find partly different objects: 279 both, 34 only the joint search, 19 only the present rule.
- Fainter than V 21.5, the joint search finds 32 of 400 and the present rule 23.
- The gain is similar for slow objects (below 2.7 px/day: V 21.12 against 21.04) and faster ones (21.67 against 21.61).

## Why the gain is small
- S19 alone at 6.0 has its 50% point at V 21.42. Even a perfect later search could gain only 0.14 mag.
- On their true paths, 370 planted objects have the needed S/N in all three sectors. The search found 311 of them. Of the 59 lost, 38 had no S19 peak of 6.0 after the cuts and 21 were lost in the joint search.
- Lowering the S19 line to 5.0 adds only about 0.03 mag (planted objects only; its larger number of false peaks was not tested).
- With no fixed first sector (best of the three at 6.0), the true paths would allow about 0.23 mag at the same line. No search reached that.

## Variant: start from any sector (rules entry 3, a check after the pilot)
- Line: S19 and S59 as starts together already need 10.1 (250 shifted sets for S59; 0.066 false per pilot, upper limit 0.098). The S73 start can only raise it.
- Gain at 10.1 with all three starts: **+0.13 +- 0.03 mag** against the present rule, +0.09 +- 0.03 against any two of three. This is the most it can be, and the condition was 0.15. The variant stops too, and no real peak was opened for it.
- The idea was chosen after seeing planted objects, so its gain is probably a little too high.
- The shifted sets of the S73 start were stopped at 10 of 180 jobs. They needed about 3 more hours and could not change the decision.

## Known answers at the frozen line
| Object | S19 place | S/N in S19, S59, S73 | Joint | Best orbit | Check |
|---|---|---|---|---|---|
| Peak 4 | (71.9, 1900.3) | 9.7, 5.1, 7.9 | 11.5, passes | a 39.4, e 0.12, i 16.8, r 35.3 au | ZTF orbit: a 39.2, e 0.10, i 16.8, r 35.3 |
| 2010 WD81 | (385.9, 1734.0) | 17.1, 14.0, 11.3 | 18.0, passes | r 57.8 au | JPL: r 57.8; places in S59 and S73 agree within 0.5 px |

Peak 4 has no blind peak in S59 at the threshold of 6.5. The joint search finds it there at 5.1 without help.
No other known distant object brighter than V 22.5 is on all three chips.

## Limits
- The magnitudes hold only for objects on all three chips at mid-sector: 31% of the random orbits that S19 can see. Another 46% are on only one of the later chips. The present rule can find those and the joint search cannot.
- One set of fields, one star-cleaning method, V - T = 0.65.
- The segment test and the room in the orbit limits were chosen on shifted sets and planted objects. That favours the joint search slightly.
- A shift of 128 px or more does not test a star residue that sits at the same place on the sky in all sectors. A real pass near such a place would need its own check.
- An outside review (Fable) found that planted objects were allowed 120 refined orbits and shifted sets only 30. All now use 30, and the planted objects were run again. The review also asked for the count by rows given above.
- The first planted run also wrote down joint results of real S19 peaks. They were left out of every table and not looked at, except that 2010 WD81 was printed once before the line was pushed. That file is in the history of this branch (`results/three/plant.json`, commit 6fa790a; removed in 2c2c44c). Do not use it as a search.

## What to do next
1. Do not run this pilot's search on other fields. Where three sectors exist, linking **any two** at 6.5 already gives half of the gain (+0.035 +- 0.016) at no new cost. Its own rate of chance links was not measured here.
2. The joint sum is useful as a **test**: given a peak that already stands out, it says whether a third sector agrees, as for peak 4.
3. A larger gain would need a start that is not tied to one sector's peaks, or better depth for objects below 2.7 px/day, where star cleaning removes part of the light.

Files: `results/three/gain.json`, `nullcount_s19.txt`, `nullcount_s19_s59.txt`, `anystart.txt`, `ceiling.txt`, `losses.txt`, `known.json`, `planted.json`.
