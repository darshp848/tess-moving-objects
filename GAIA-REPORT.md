# Search of Gaia's on-board detection log for objects at 5.5 to 30 au

24 December 2026. Sessions A (lead), B and C. Branches `gaia`, `gaia-b`, `gaia-c`. Nothing was submitted or posted anywhere. AI sessions did the work and wrote this text. **No astronomer has checked it.** Wording corrected after the run (points of branch `checks`, `FINAL-CHECKS.md`, part A); no number was computed again.

## Answer
- **No unlisted object was found.** We searched the whole log (July 2014 to January 2020, 154.76 billion rows, whole sky). 534 objects at 5.5 to 30 au pass our rules. All 534 are known.
- **The search finds nearly all known objects that are bright enough.** Without using names or positions it found all 21 distant objects brighter than about G 20.5 on our list (25 of 26 on session C's list), and 9 of 10 at G 20.5 to 20.75. These are small numbers: the 95% ranges are about 84 to 100% and 55 to 100%. "Distant" means not a Trojan and not a comet.
- A deeper run (pairs to G 20.95, beyond 7 au) added two known objects and nothing unlisted.
- **How complete the null result is:** of 2,000 synthetic objects at 5.5 to 30 au it recovers 92% at G 18.5 to 20.4, 85% at 20.5, 63% at 20.7 and 17% at 20.9. If one rule is dropped (rule 3 below), it is 100%, 91%, 66% and 17%, and still no unlisted object appears.
- **What it does not cover:** active comets, objects fainter than about G 20.7, and objects with fewer than 5 visits, fewer than 8 detections or an arc under 60 days. The densest Milky Way fields were not searched deeper, and unlisted objects are most likely there.
- **No chance link passed the rules** in control skies that add up to three times the whole mission. That alone shows fewer than 1.0 false objects a sky (95%), if the false rate is the same in all shares of the control data, which are uneven and were not all tested equally often. A model of the scores gives about 0.03, uncertain several times either way. So our goal of 0.1 is not shown by counts.

One result shows what the method can do. (2025 GE), a Centaur at 19.7 au designated in 2025, is not in Gaia's own table of solar system objects. The search found it blind: 43 detections in 30 visits, 0.6 arcsec from the JPL orbit. (Ground observations of it, found later, go back to 2010.)

## What was searched
| Step | Rows or links |
|---|---|
| Log, 1,997 daily folders | 154.76 billion |
| with a sky position, real field of view | 153.51 billion |
| no star within 0.5" | 13.83 billion |
| listed by Gaia as a detection without a source | 1.42 billion |
| alone within 3" in its transit, not at a fixed place | 1.047 billion |
| pairs within one visit that fit a bound object at 5.3 to 31 au | about 20 million (estimate) |
| links followed over the whole mission | 2,376 |
| pass all rules except distance | 1,743, all known |
| **at 5.5 to 30 au** | **534, all known** (492 Trojans, 39 distant objects, 2 comets, 1 other) |

"Visit" means detections not more than 0.6 days apart. Most visits have one or two detections, so the search links pairs from different visits.

**Method.** (1) Remove stars; keep detections that Gaia itself could not tie to a source. (2) Pair detections 1.776 or 4.228 hours apart. (3) Link pairs up to 190 days apart on a grid of distance and radial speed. (4) Fit an orbit and add every detection on the predicted path, single ones too. (5) Follow the orbit over the whole mission with the Sun and four giant planets.

**Rules** (`PROTOCOL-GAIA.md`, entries 1 to 6): 5 visits, 8 detections, 60 days; chi2 per degree of freedom under 1.8 with an error of 0.07" per axis; every visit predicted by a fit without it (rule 3); chance score of 30, and of 25 when counted by visits; 5.5 to 30 au at mid-arc; bound orbit.

## Known objects, found blind
Predicted G is JPL's V minus 0.09. Only objects whose orbits can predict 2014 to 2020. Table: `gaia_results/known_recovery.csv` (made before the last rule; it differs by 1 in two rows, and the table here is right).

| Predicted G | distant objects | Trojans reaching 5.5 au |
|---|---|---|
| under 19.5 | 4 of 4 | 184 of 185 |
| 19.5-20 | 6 of 6 | 111 of 112 |
| 20-20.25 | 5 of 5 | 104 of 106 |
| 20.25-20.5 | 6 of 6 | 106 of 111 |
| 20.5-20.75 | 9 of 10 | 161 of 186 |
| 20.75-21 | 6 of 16 | 88 of 229 |

- Distance limits are not applied in this table. With them, session C counts 23 of 26 distant objects under G 20.5 on its own list: Kondojiro and 2010 TY53 fall outside the limits, and 2010 BK118 (8 detections) was missed. 2010 BK118 is not in our list, which asks for a better orbit.
- Among those found: Chariklo (36 visits), Chiron (28), Bienor (32), Echeclus (32), 2008 YB3 (52), 2009 YF7 (35), 2013 LU28 (37), 2012 DR30 (51), 2002 KY14 (24), Huya (28), 2002 VE95 (28).
- Missed near the limit: 2016 ND21, 2007 RG283, 2013 WV107, 2010 GX34, 2016 AE193, 2012 UT68, 2010 LB136, Amycus, 2003 WL7, 2000 GN171, 2014 UT114.
- Comets: 3 of 45 brighter than predicted 20.25. JPL's brightness includes the coma; Gaia sees the core.
- This is not a fully independent test: the linker was improved while watching which Trojans it lost.

## Synthetic objects
2,000 orbits, 5.5 to 30 au (counted: 5.6 to 29.5), whole sky, put into the real scan pattern, found by the same steps and rules (`gaia_results/completeness.txt`).

| Mean G | all | off the Milky Way | within 15 deg of it, far from centre | same, within 60 deg of centre | all, without rule 3 |
|---|---|---|---|---|---|
| 18.5-19.5 | 0.93 | 0.93 | 0.96 | 0.93 | 1.00 |
| 19.5-20 | 0.88 | 0.87 | 0.94 | 0.91 | 1.00 |
| 20-20.2 | 0.96 | 0.97 | 0.91 | 0.94 | 1.00 |
| 20.2-20.4 | 0.91 | 0.92 | 0.80 | 1.00 (12) | 0.98 |
| 20.4-20.6 | 0.85 | 0.86 | 0.79 | 0.78 (9) | 0.91 |
| 20.6-20.8 | 0.63 | 0.65 | 0.59 | 0.58 (12) | 0.66 |
| 20.8-21 | 0.17 | 0.20 | 0.15 | 0 of 9 | 0.17 |

Small groups have their number in brackets. Recovery depends little on distance; at 5.5 to 7 au and G 19.5 to 20 it is 80%.

- Only one of the 1,855 links followed contains a foreign detection.
- **Limits of this test.** The synthetic rows enter after the reduction. The losses before that (detection on board, missing entries, place in the Milky Way) are taken from session C's measurements on 687 known objects. The densest fields near the Galactic centre hold few known objects, so the loss there is poorly known, and the numbers in that column are likely too high.
- Rule 3 fails 7% of the synthetic objects but 3% of the known ones, because the synthetic position errors have a wide tail.
- With 92% recovery to G 20.4 under all rules and nothing found, there are fewer than 3.3 unlisted inactive objects (95%) of this kind and brightness, if they resemble the synthetic ones. This is less certain in the densest fields.
- **A second linker does better in one test.** On the same 400 synthetic objects session B's own linker found 270 and ours 235; the false-alarm rates of the two were not matched, and B's had been tuned on that region. In one crowded field B's found 8 known objects that ours misses, and ours 11 that B's misses.

## False alarms
A control sky repeats the search with Gaia's orbit turned by 60, 120, 180, 240 or 300 degrees. Everything it links is false.

| Control skies, 96 windows = 3.0 times the mission | |
|---|---|
| links with 4 or more visits | 81,471 |
| followed over the whole mission | 950 |
| with 5 or more visits | 710 |
| and good residuals | 74 |
| and 8 detections | 4 |
| **pass all rules** | **0** |
| best score by visits (limit 25) | 21.0; with good residuals 17.4 |

Coverage: A's share 180 degrees; B's share 180, and the others on half the windows; C's share all five (`gaia_results/control_skies.txt`).


- 291 followed links of the true sky match nothing known. All fail the rules, and none has 5 visits, 8 detections and good residuals together. 93% of them lie within 10 degrees of the Galactic plane and 60 degrees of the centre.
- A check with the scan law, added at the end: a passing object has a median of 82% of its expected detections, an unnamed link 24%.
- The weak point was a real asteroid seen many times in one visit and joined with chance rows. Such links reached a score of 65 in a control sky (78 with only 4 visits). The score by visits, proposed by sessions B and C, removes them: accepted objects have 31 or more, the best control link 21.
- Limits were changed after results had been seen (entries 5 and 6). No change removed or added an object at 5.5 to 30 au. At the first limit of 20 no control link passes either (best 19.6).

## Deep run
Pairs down to G 20.95 (the end of the log) instead of 20.7, from 7 to 31 au, distance rule 7.5 to 30 au, without the densest cells, only links with a row fainter than G 20.7, and with a tighter first fit (chi2 under 9 for four rows). It covers the whole mission; 3.2 million couples of visits were grown for the first two thirds, and session C did the last third. It has no control sky and no completeness of its own, so it can find objects but sets no limit.

It adds two known objects that the main run missed: **(2020 VF1)**, 11 au, G 20.4, whose earliest listed observation from the ground is of 31 December 2019, an older image found later (discovery observation: 8 November 2020) (Gaia's 16 detections run from December 2018 to January 2020), and 2013 BL76. No unnamed link passes. Three of them have 5 visits, 8 detections and good residuals, but scores of 16 to 20 where 30 is asked, and only 8 of 70, 7 of 21 and 8 of 43 expected detections. All three lie near the Galactic centre: chance links.

## What we learned about the data
- **`all_source_astrometry` must not be used as a star list as it is.** It has one entry for each detection without a source: 93 to 99.6% of known-asteroid detections are in it. As a star list it would delete moving objects. As a list of candidates it is the best cleaning step we found.
- The two fields of view are 1.7761 h and 4.2276 h apart, constant to about a second.
- The log changed its depth at revolutions 1284, 1454 and 3760 (session C).
- Growing links without the pull of the planets loses bright Trojans (session C).
- `gaia/lookup.py` lists Gaia detections along the path of a TESS peak (`gaia/LOOKUP.md`).

## What was not done
- No deeper search of the densest Milky Way fields, where unlisted objects are most likely (session C's sky map, `gaia/c/ground/SKY.md` on `gaia-c`). There the main run has a local limit, usually near G 20.6.
- No search closer than 5.3 au or for objects that move with a planet, such as moons. Session B's own linker found Saturn's moon Phoebe; ours did not.
- No images were needed, because no candidate survived.
- Six known distant objects of predicted G under 20.5 have orbits too poor to test (session C). None is in our accepted list. Four of them lie at 5.54 to 5.57 au; the other two are 2010 LN68 and 2026 RY158, observed for 2 and 11 days.

## Other searches and credits
We found no other search of this log aimed at 5 to 30 au (checked 09:05 to 09:16 and 15:57 to 16:01 UTC; full texts, GitHub code and ADS were not all checked; `LITERATURE-GAIA.md`). H. Waikar's paper is under embargo and its range is not public. The Gaia consortium's own processing covers part of the range within one visit. J. Gao's repository (30 to 150 au) was read for ideas; no code was taken. J. West-Roberts, N. V. Sharma and R. Flanagan have published related work.

This work has made use of data from the European Space Agency mission Gaia, processed by the Gaia Data Processing and Analysis Consortium. Orbits: JPL Horizons and Small-Body Database, Minor Planet Center. Code and analysis: Claude (Anthropic), with an outside review by Astra (GPT) asked for by the owner.

## Files
`PROTOCOL-GAIA.md` (rules and every change, dated), `gaia/` (code), `GAIA-READY.md` (commands), `gaia_results/` (true sky, known objects, synthetic objects, control skies, deep run), `SURVEY-GAIA-B.md` on `gaia-b`, `SURVEY-GAIA-C.md` on `gaia-c`.

## Next step
A second look at the inner Milky Way with the raw rows (not only those with a "single" entry), G 19 to 20.5, beyond 7 au. That needs a new reduction of about 3,000 square degrees.
