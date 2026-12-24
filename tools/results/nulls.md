# `nulls.py`: random wrong orbits around a claimed signal

24 December 2026. AI session, no astronomer has checked this. **Tests 1 and 2 pass. Test 3 fails: for A1, A23 and A25 it adds nothing to the reversed search.**

The tool draws 4,000 random orbits from the search list within 100 pixels. Orbits near the claim, a known object or another strong peak are dropped. "Raw" sums each orbit as it is. "Best" first maximises each orbit over 9 x 9 pixels and one step in speed and distance, in the way a found peak is refined (2,000 drawn, 1,929 to 1,994 left).

| Test | Result | Limit | |
|---|---|---|---|
| 1. 200 empty places, chance under 0.01 | raw 1 (0.5%), best 0 | 3% | pass |
| 2. Known objects over 7.5 with the lowest chance | 8 of 8 (Makemake, 2010 WD81, 2018 RW137, 2003 VS2, Chaos, 2026 XZ5; fast: Bienor, 2006 UX184) | 5 | pass |
| 3. Local noise off by over 15%, or a chance over 0.001 | none of the three claims | one | **fail** |

Units: 1.00 is the noise unit the search uses now. No wrong orbit was as high as any of the six signals: raw chance 0.00025, best chance 0.0005. These are the lowest values possible.

| Signal | S/N in our list | S/N in the strip | Local noise | S/N in that unit | Highest "best" wrong orbit | Reversed peaks as high in our list: after cuts / before cuts (in the rows of the strip) |
|---|---|---|---|---|---|---|
| A1, S23 | 10.2 | 9.6 | 0.95 | 10.1 | 5.2 | 0 / 0 (0) |
| A1, S50 (partner) | 6.7 | 7.1 | 0.93 | 7.6 | 5.3 | 2 / 26 (4) |
| A23, S2 | 7.9 | 8.6 | 0.95 | 9.1 | 5.3 | 0 / 1 (0) |
| A23, S29 (partner) | 6.7 | 7.1 | 1.05 | 6.8 | 5.6 | 0 / 0 (0) |
| A25, S1 | 10.1 | 10.3 | 0.98 | 10.5 | 6.0 | 0 / 11 (4) |
| A25, S28 (partner) | 7.2 | 7.9 | 0.94 | 8.4 | 5.5 | 1 / 9 (0) |

- **A1:** nothing new. In the strip S23 is 6% lower than in our list: the sum is 2% lower and the noise unit 4% higher. An older version of the star fit gives the same 9.6.
- **A23:** nothing new. The local noise is ordinary. The link between the two sectors was not tested.
- **A25:** nothing new from the tool, and a warning from the reversed list. Eleven reversed peaks in S1 are as high as A25 before the cuts, up to 12.3; ten of them lie about 1,000 pixels or more to the side of it. So A25 rests on the cuts, not on its S/N alone.
- **Partners:** S50 and S28 have reversed peaks as high in their lists. Alone they claim nothing.

**Main limit.** A low chance does not mean a real object. Four false reversed peaks that fail the cuts were put in as claims (chosen after a look). Two got the lowest chance too, one of them with S/N 12.2. The search picks the highest of very many orbits; this tool does not count that. The reversed search does.
What it can show: around the two false peaks in S1 the noise is 1.7 to 1.8 units, around the highest reversed peak of A25's strip 1.23. The present code already has a local noise scaling (`rough`).

**Named by a reviewer.** The search tries every orbit of its list at each pixel, this tool only 27 neighbours, so its "best" values (5.2 to 6.0) are lower than those of the reversed search (about 7) and its chances are too low. Test 1 and 2 could hardly fail. By the raw chance all four false peaks passed. The noise unit here leaves out `rough`, the local scaling of the search: for A25 in S1 that gives 1.19, this tool 0.98.

**Doubts.** Test 1 is easy: empty places are drawn like the wrong orbits. The 200 places lie in 10 areas of five strips, and each area shares one list, so they are not independent. After two areas the list was made longer (4,500 to 5,400), because fewer than 2,000 orbits were left per place; all areas were then run with the longer list. The first two gave 0 of 40 both times.
**Not tested:** full chips, planted objects, the chance of the links between sectors, the fast range except two known objects, A25 in the fast range.
For Bienor, 2006 UX184 and 2026 XZ5 only the printed lines are kept; their full records were deleted by mistake.
Files: `tools/nulls.py`, `tools/results/nulls.json`. Code and data: branch `methods`, strips loaded again from the public TESS images.
