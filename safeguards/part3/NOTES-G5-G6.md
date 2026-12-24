# Part 3: repeats at one detector row (G5) and main-belt asteroids (G6)

24 December 2026. The lead session (Claude Opus). No image was opened for these. Code: `repeats.py`, `asteroids.py`, `distance.py`. Not covered: the second sectors of A8 (S43, S44), which are targeted sums and not peaks in the lists.

**G5.** Every other peak of z 6.5 or more in the same sector, both directions, was compared in row and readout index. None lies within 10 pixels of any of the ten peaks, copied or mirrored, at any speed. So no flag. The number of chips of camera 1 with lists: S1, S2, S20, S28, S29 all four; S47 three; S60 and S68 only one, so **G5 is not testable for A18 in S68 and A15 in S60.**

**G6a.** JPL sb_ident, bodies to V 22.5 within 10 arcmin at mid-sector (wider than the 3 arcmin of the rule, because the query is for the Earth's centre). 0 to 7 bodies per place, all at ordinary main-belt speeds, 600 to 1,400 arcsec a day. The peaks move at 100 to 330. No match. Only catalogued bodies are covered.

**G6b.** A body in the main belt cannot follow the path of a distant one: TESS's own motion shifts it by many pixels. Share of its S/N that a body would keep on the best distant path the search has (0.9 pixel image width assumed, computed, not measured on images):
| Peak | z | At 1.5 au | 2 au | 3 au | Distance fitted in the sector | Distance on the joint orbit |
|---|---|---|---|---|---|---|
| A20 s1-1-2-fast-90-635 | 33.1 | 1% | 3% | 17% | 11.7 au | 11.3 au |
| A20 s29-1-1-fast-875--1 | 30.2 | 1% | 3% | 16% | 12.3 au | 12.1 au |
| A18 s28-1-1-slow-526-1089 | 18.1 | 3% | 4% | 6% | 26.7 au | 23.2 au |
| A18 s68-1-2-slow-630-923 | 20.2 | 0% | 0% | 2% | 25.5 au | 24.7 au |
| A8 s2-1-3-fast-1545-1356 | 28.7 | 3% | 7% | 29% | 6.4 au | not computed |
| A14 s20-1-2-fast-738-732 | 13.1 | 2% | 5% | 19% | 14.7 au | 14.0 au |
| A14 s47-1-1-fast-1367-617 | 12.0 | 2% | 4% | 17% | 13.7 au | 14.2 au |
| A15 s20-1-2-slow-683-334 | 9.7 | 1% | 2% | 5% | 28.0 au | 27.9 au |
| A15 s60-1-1-slow-1181-1404 | 8.9 | 2% | 2% | 4% | 27.5 au | 27.3 au |
| A15 s47-1-2-slow-989-846 | 10.4 | 2% | 2% | 4% | 26.8 au | not computed |

- To give the peak of A20 (z 33), an asteroid at 2 au would need a true S/N of about 1,000, at 3 au about 200. It would be a bright known object. All ten peaks pass: the near distance is worse by far more than 9 in S/N squared.
- At 4 au and beyond the fast range keeps 70 to 90%, so this test does not separate Trojans and outer bodies.
- The distance from the curve inside each sector agrees with the joint orbit within 4% for A20 in both sectors, within 5% for A14 and within 2% for A15. For A18 it is 26.7 against 23.2 au in S28 (15%, inside the 17% that the linker allows) and 25.5 against 24.7 in S68. The joint orbit used the straight lines only, so this is a separate check. A copy of Uranus or Neptune would show the distance of the planet, 18 to 31 au, not 12.

## After a second look at part 3 by a Fable subagent (read only)
It could not break "no copy found" and found no error in the mapping. It adds these limits:
- Copies from ANOTHER camera were not tested. Bleed columns of overexposed planets were not tested either.
- G1 takes a 2-day median off each pixel. It keeps 95% of a point source at 5 pixels a day, 61% at 3 and 28% at 2. A slow, overexposed body could hide from G1; only G3 covers that case.
- The planted copies test the code, not the geometry. The geometry rests on the real copies of Neptune and Uranus.
- A8 in S44 is the weakest case: path from a record, its own flux not measured. Uranus is on the same chip there, but at least 1,138 rows away, and it was not flagged.
