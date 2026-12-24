# TOOLS: what we borrowed from SkyDex, and what it was worth

Session `tools-1`, 24 December 2026. All work and all text by AI sessions. **No astronomer has checked it.** Nothing was sent to anyone. Rules, written before the tests, with every later change: `TOOLS-RULES.md`. Sources and the MIT notice: `tools/THIRD-PARTY.md`.

## First: what weakens our own statements
1. **A14: the 21 ground positions tie 2009 to 2018 only through the motion, not through the place.** They lie in two groups, two nights in 2009 and three in 2018. Move the whole 2009 group by 30 arcsec, and one orbit still fits (misfit 18 to 28 instead of 20.5, for 36 free numbers). So "one orbit fits over nine years" and "each night left out is met within 0.14 arcsec" say little about the link: the other nights of the same group do the work. The speed on the sky inside the groups does test it. A change of 0.005 arcsec an hour north to south already spoils the fit; east to west 0.02 to 0.05 is needed. So a chance match with another body is unlikely, but the draft report should say on top that the places of the two groups do not test each other. TESS and the sums of images link them too, and are not in the draft. A position from another year would settle it.
2. **A11: the position of 2014 is not tested by the other ground positions** (session `mpc-2` had found this too). They predict it only to about half a degree. The night of 2 October 2018 is not tested either.
3. **A32, A19 and A13 hang on few nights.** Without the two nights of March 2021 A32 has only 2019. For A19 the first and the last night could each be 20 to 30 arcsec off before the night test would notice. For A13 the single-image positions span two years, and without 2017 the orbit is loose (error of the prediction 67 arcsec).
4. **A25: its S/N of 10.1 is not enough by itself.** In the same field the search run on reversed motion, where no real object is expected, gives 11 peaks as high, up to 12.3. All 11 were removed by the later cuts, which A25 passed. So A25 rests on the cuts. It was already listed as "too weak to judge".
5. **Our new night test failed its own limit** and is no better at finding a wrong night than plain chi-square. See the table.

None of this says that an object is false. No position was found to be wrong.

## The tools
S/N is signal over noise. "Reversed search": the same search with the direction of motion turned round; what it finds is false.

| Tool | Idea from (SkyDex path in `THIRD-PARTY.md`) | Test | Before | After | Kept? |
|---|---|---|---|---|---|
| `splits.py`: flag for a wrong night | dark-companion entry: refit without parts; errors raised to the scatter | 520 sparse arcs of 13 known objects (Minor Planet Center data), true and with one wrong night | chi-square alone: 27% of true arcs flagged; all 290 wrong nights 3 arcsec or more off caught. With its limit moved to the same number of false flags: 289 of 290 | new night test: 9% flagged (limit was 5%); 288 of 290 caught; under 3 arcsec it catches fewer than chi-square | **Failed as a better flag.** Kept beside chi-square, because it names the right night (287 of 288) |
| same, two wrong nights | our reviewer | 180 arcs of 4 to 6 nights | chi-square: 177 | night test: 99 | chi-square stays the main flag |
| `splits.py`: range over all orbits; how large a miss would be noticed; hidden shift of a group | same entry (range); the other two are ours | JPL's values inside the range? | only best orbit and formal error | distance, size, eccentricity: 97% or more; tilt only 88 to 94%; all four 88% (limit 95%) | **Kept as a description**; the tilt range is too narrow |
| `scene.py`: Gaia star model, pointing terms, scattered-light rule | duotransit entry, `tesspix.py` | S/N of planted and known objects in 2 fields | present cleaning = 100% | crowded field: at best 103% (limit 105%). Ordinary field: 103 to 108% for the variants that keep all 32 learned patterns (only a flat background term: 95 to 98%) | **Dropped by the rule**, no full search was made |
| `nulls.py`: thousands of random wrong orbits | TIC 375035131 entry, `controls.py` | 200 empty places; 8 known objects; A1, A23, A25 | reversed search | honest at empty places (1 of 200 under 1%), 8 of 8 known objects pass; but no new information on the three | **Dropped as evidence.** Four false peaks, put in as a trial, passed its simple form too, two also its stricter form |
| `CHECKLIST.md` | habits of the three entries | not a test | | | kept |

True arcs are flagged so often because real positions of one telescope share offsets of 0.05 to 0.2 arcsec that our assumed errors left out. With artificial noise of the assumed size no true arc was flagged (0 of 520). The scatter was measured on the objects that were then tested, which flatters the result. The first version failed worse (29%); the rule was changed twice, see `TOOLS-RULES.md`.

**A lead, not a result.** In the ordinary field (Sector 23), star templates made from our own median image, without Gaia, plus dropping the 3% brightest-background hours, raise S/N by 8% on two sets of rows and on known asteroids. That combination was put together after a look. In the crowded field it gives 1%. The three distant objects in Sector 23 do not share the gain: all three get weaker (12.7 to 11.2, 8.7 to 8.2, 21.8 to 21.4). It needs a new test with its own rule: a full search, forward and reversed.

**`nulls.py` on our signals:** none of 4,000 wrong orbits is as high as A1, A23 or A25. That does not make them real: the search picks the highest of far more orbits. The second sectors of A1 and A25 have reversed peaks as high as the signal, so alone they show nothing.

## What `splits.py` says about A1 and the nine objects
It fits one orbit (Sun and planets) to the ground positions and leaves out odd and even positions, each night, year, telescope, and the positions with the strongest pull. **None of the ten is flagged.** Our orbit sizes agree with those of the `mpc` sessions within 0.002 au; a reviewer's own program gives the same for A11, A19 and A32. "Range" is the smallest and largest orbit size over all orbits that fit within 3 sigma. "Hidden shift" is how far the least well tied group of nights could lie elsewhere, in the worst direction, with one orbit still fitting.

| Object | positions, nights | orbit size, au: best (range) | chance of the misfit | worst night | hidden shift, arcsec |
|---|---|---|---|---|---|
| A1 | 11, 8 | 45.69 (45.68 to 45.69) | 0.68 | 1.4 sigma, 2017-03-29 | 0.6 (2024-04) |
| A2 | 21, 14 | 33.30 (33.30 to 33.30) | 0.83 | 2.2 sigma, 2010-08-16 | 0.3 (2024-11) |
| A5 | 14, 8 | 47.61 (47.61 to 47.62) | 0.79 | 1.3 sigma, 2020-01-31 | 0.8 (2023-01) |
| A11 | 7, 4 | 54.07 (53.02 to 55.43) | 0.12 | 2.1 sigma, 2014-08-13 | over 100 (2014-08) |
| A13 | 10, 7 | 68.76 (68.66 to 68.86) | 0.68 | 1.0 sigma, 2017-11-23 | 9.5 (2017-11) |
| A14 | 21, 5 | 26.82 (26.76 to 26.88) | 0.98 | 1.3 sigma, 2018-12-12 | over 100 (2009-12) |
| A19 | 8, 6 | 265.07 (264.08 to 266.07) | 0.37 | 1.6 sigma, 2019-01-28 | 18.0 (2019-01) |
| A24 | 29, 17 | 22.21 (22.21 to 22.21) | 0.85 | 1.6 sigma, 2023-07-31 | 0.9 (2023-07) |
| A27 | 18, 10 | 66.21 (66.19 to 66.23) | 0.96 | 1.0 sigma, 2018-09-03 | 0.4 (2015-12) |
| A32 | 6, 5 | 53.70 (53.62 to 53.78) | 0.59 | 1.0 sigma, 2021-03-01 | 20.0 (2021-03) |

Details: `tools/results/<object>.md`. No rival explanation (another source on one night, an offset of one telescope, a wrong clock) is preferred by the BIC score, which charges for every extra free number (the limit for a doubt was 10). The closest is a tie of +0.6: a clock error of four days for A11 in 2014, which is absurd, but again shows that this position is untested. The positions had been chosen by earlier sessions, some with the help of an orbit; this test cannot see what was left out.

## Not done, and doubts
- Only ground positions were tested. TESS, ZTF and Mt Lemmon sums were left out.
- Positions, times and errors were taken as given.
- `splits.py` once gave a false alarm on A14 (its start failed on nights nine years apart). Comparing with session `mpc-1` showed it; it was corrected and tested on 93 such arcs.
- `scene.py` was not tried in the slow range, `nulls.py` hardly in the fast one.
- Two AI reviewers saw code and results. What they found is corrected or named here. Open: one variant pair of `scene.py` gives identical numbers in Sector 19, not explained; its errors leave out the scatter from row to row.

**Next steps:** a position of A14 from a year between 2009 and 2018, or after 2018; the later camera images of A32 (2021 to 2025) measured by the same rules; the lead of Sector 23 as a test of its own.
