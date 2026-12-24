# Review of the orbit comparison

24 December 2026, 22:22 to 22:34 UTC. By an AI session that did not build the comparison. No astronomer has checked it. Nothing was sent.
Read: the code and data in `/opt/b/orb`, and the find_orb source (`dc55f7c`). My small tests are in `/opt/b/review`.
At the time of writing the builders' own table for part (c) did not exist. My numbers for (c) come from their saved fits and their own evaluation code. For layup they cover only the 110 of 138 arcs that it solved without a start.

## Findings, most serious first

**1. The error size of find_orb is a deliberate rescaling. "Not honest" would be the wrong word for it. Changes the verdict on errors.**
- `orb_func.cpp`, `full_improvement()`, multiplies the covariance by S = (chi2 + N) / (2N - 6), where N is the number of positions. The line is always active; I found no setting in `environ.def` that turns it off. `covar.txt` prints S as `sigma_squared`, so a user can divide it out.
- S is above 1 on average even when the stated errors are exactly right: about 1 + N/(2N - 6). That makes the errors about 1.5 times too large for 5 positions and 1.3 times for 10. With exact errors one expects 86% and 99% inside the "68%" and "95%" limits.
- Test: with the over-observing filter also off (`FILTERING=2.000 0.000000 0 1`, a documented setting) and S divided out, the predicted error ellipses of find_orb and O1 agree to 0.001 in both axes. This was so in all 4 arcs where find_orb used every position. In 2 more it had dropped positions, so they do not test this.
- Share of left-out places inside the limits. All nights counted, arcs that O1, LA and FO all solved:

| part | arcs | O1 | find_orb as shipped | find_orb with S divided out |
|---|---|---|---|---|
| (b) | 67 | 65%, 94% | 90%, 97% | 65%, 93% |
| (c) | 109 | 65%, 95% | 86%, 99% | 63%, 95% |

- The same holds for arcs L, M and S separately.
- The other suspects do little. The over-observing filter changes the errors by a few percent, at most about 9% in the 67 arcs of (b). The stated 0.1 arcsec reaches find_orb unchanged. Debiasing is off by default and its data file is absent.
- Fair wording: "find_orb reports wider errors on purpose; with its printed factor removed it gives the same errors as ours." Show both rows. This is no ground for calling ours better at fitting.

**2. Both find_orb "failures" in (b) come from our input. Changes the failure count from 2 to 0.**
- In `508338_S0` and `508338_S1` the arc holds one exposure twice: an old measurement and its later remeasurement, 0.5 s and 1.7 s apart. find_orb marks such pairs as duplicates and leaves both out. It then counts as failed because it did not use every position.
- With one of the pair removed, find_orb solves both arcs with no start, 7 of 7 positions, 0.001 and 0.011 arcsec from O1 (median).
- `505412_L0` also holds a doubled exposure (0.95 s apart). In (c) all 3 find_orb failures (`508338_S0_n0`, `505412_L0_n0`, `505412_L0_n1`) are in arcs with such a pair, and each lacks exactly two positions: `prep.py` draws from records that still hold both.
- Ours and layup count the exposure twice without a warning. find_orb is the more careful one here.
- Mend: keep one position per exposure, then run (b) and (c) again for these arcs.

**3. find_orb did not need our starting orbit. Changes the count of "needed a start" from 12 to 0.**
- All 12 first-pass misses in (b) had an orbit. It was refused because find_orb had left out positions: by its 3-sigma outlier rule in 10 arcs, as duplicates in 2.
- With the documented setting `OUTLIER_REJECTION_LIMIT=9999999` and no start, it solves all 10 with every position. (Its author does not recommend that setting in general.) The two duplicates are finding 2.
- `runbc.py` tries that setting only together with a start taken from our own orbit.
- The first pass is also not repeatable: `2015DA249_L0` used 4 of 11 positions in one run and 9 of 11 in another, with the same input.
- layup did need a start: 13 of 69 (LA) and 15 of 69 (LK). It ran with its default first-orbit method, which includes its fallback. `ana.py` prints neither number. They belong in the table.

**4. The unpaired medians compare different arcs. Changes a printed number.**
- `ana_b.txt` gives a median miss of 0.414 arcsec for O1 (69 arcs) and 0.490 for find_orb (67 arcs). On the 67 common arcs both are 0.490. The paired ratio, 1.0006 (0.89 to 1.03), is the right number.
- O2 ran on 23 arcs only, so its 0.344 cannot be set beside the others either.

**5. The "one night per arc" draw is luck, and differs between programs. Can change a verdict.**
- `ana.py` draws a new random night for each program. O1 and LA have the same orbits, yet show 66.7% and 63.8%. For O1 in (b) the 68% share runs from 58% to 73% depending on the draw.
- In (c) it can decide pass or fail for ours. For 2027, O1 averages 61.1% over draws (138 arcs); the lowest passing value is 60.1%, and draws range from 60.1% to 62.3%. For places with a predicted error of 2 to 20 arcsec only 48% of 124 lie inside the 68% limit, and 90% inside 95%. These dates are correlated, so this may be chance. It should be stated, not smoothed over.
- Use the same night for all programs, and give the mean over many draws.

**6. JPL is not independent truth in (b), above all for arc L. Changes no number, limits the claim.**
- JPL fitted the same positions. In arc L JPL's own 1-sigma error is typically 1.6 times the error predicted by the fit; in M it is 0.3 times, in S 0.03 times. So arc L in (b) says little about honest errors. M and S are sound.
- It treats all programs alike. Rest the verdict on errors on (c).

**7. Smaller points**
- The arcs are not independent: 69 arcs from 14 objects, two draws each, with shared nights. The binomial range is therefore too narrow. A bootstrap by object on all nights gives 57% to 74% for O1 in (b).
- Three of the 14 objects were put at the head of the list by hand in `pick.py`; the rest were shuffled with a fixed seed. I see no sign that results steered this, but the README should say it.
- Only 10 to 12 arcs in (b) reach 2027 with a good JPL place. Too few for a verdict.
- In (d), object A14, O2 ended on a wrong orbit (chi2 about 600,000). find_orb and layup, with a start, found the right one. This is a failure of ours and must be reported.

## What holds up
- **Same input.** Positions, stated errors, station and time scale reach find_orb correctly. Residuals of all programs agree: chi2 differs by at most about 0.2 in (b).
- **State and covariance belong together.** The state from `elements.txt`, carried to the epoch of `covar.json`, and the ecliptic-to-equatorial turn are right. The agreement to 0.001 in finding 1 would fail otherwise.
- **All planets are in the fit.** Some started runs print "unperturbed orbit" in `elements.txt`, but their chi2, computed with all planets, equals that of O1.
- **The statistics limits** 2.279 and 5.991 are right for two dimensions. The bootstrap by object is right.
- **The common integrator** agrees with JPL to 0.00001 arcsec for all 14 objects.
- **Arcs** are drawn with a fixed seed before the fits. In M and S more than 80% of the left-out nights lie outside the arc, so they test prediction.
- **Main result.** On the same arcs O1, layup and find_orb give the same orbits and the same misses: (c) 0.326 arcsec for all three. "No difference shown" is the fair verdict on accuracy.

## Not checked
layup's source and its other settings; the builders' final table for (c); the second layup engine in (c); O2 beyond its counts.
