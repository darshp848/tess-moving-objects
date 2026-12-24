# PROTOCOL-GAIA

## Entry 1, 24 December 2026, 10:22 UTC (before any track without a known name was looked at)
Seen so far: one 90-day pilot window (centre day -940). 35 tracks were followed; for the 34 that carry the tag of a known object the orbit was read. One track has no tag; nothing about it was printed or read except that it exists.

**Search settings (fixed):** `reduce.py`: single entry within 0.4", no star within 0.5", alone within 3" in its transit. `pairs.py`: spacing 1.776 or 4.228 h, both rows on-board G < 20.7, G difference < 0.6, at least one distance from 5.3 to 31 au (barycentric) at which the motion is bound, at most 150 pairs per 0.84 sq deg cell and day (brightest first). `link.py`: windows of 90 days every 30 days, two pairs 0.5 to 60 days apart, 981 combinations of distance and radial speed. `growlinks.py`: position error 0.07" per axis, growth to 160 days on each side, error ellipse up to 1,500", at most 0.4 chance rows expected in the ellipse, 4 or more visits, chi2 per degree of freedom < 3.5. `extend.py`: orbit with the Sun and giant planets, whole mission.

**An object is accepted when, after `extend.py`:**
1. at least V visits (detections more than 0.6 days apart), at least 8 detections, arc of at least 60 days;
2. chi2 per degree of freedom < 1.8 with 0.07" per axis;
3. each visit is predicted by the fit without it, to within 4 of its own combined standard errors;
4. barycentric distance between 5.5 and 30 au at the middle of its arc, orbit bound.

**V is not fixed yet.** It will be the smallest number, not below 5, for which the control skies give at most 0.1 expected false objects on the whole sky.

**Control skies:** Gaia's orbit turned about the ecliptic pole by 60, 120, 180, 240 and 300 degrees (180 is the reversed parallax), through all steps from `pairs.py` on, with the same detections, dates and clustering. Five empty skies alone show only fewer than 0.6 false objects per sky at 95%. So the counts at 3, 4, 5 ... visits are also used: the fall from one step to the next gives the expected number at V, and the looser steps, where the counts are not zero, test that model. Known objects that appear in a control sky are real motion under a wrong parallax: they are counted, and also listed apart.

**Known-object check** comes only after acceptance: tags by transit id, session B's JPL list, MPC lists.

**Recovery** is measured with synthetic objects put in as single detections in the real scan pattern (`inject.py`, session C's detection curve times the losses of `reduce.py`), with the local magnitude limits of the real pairs, and found by the same steps.

## Entry 2, 24 December 2026, 11:03 UTC (still before any untagged track was looked at)
Why: a Fable review found that synthetic rows were judged against too low a background, that rule 3 tested only one row of a visit, and that nothing used the chance score. Tests on synthetic objects then showed that longer error ellipses recover more objects without impure tracks.

- **Growth:** background counted over real and synthetic rows together; up to 5 chance rows may be expected in the error ellipse (was 0.4), the best row is taken; growth to 400 days on each side with gaps up to 260 days (was 160 and 130). Radial speeds up to 0.95 of escape speed (was 0.8). Synthetic test, 4 windows: 535 of 3,000 objects with the old numbers, 783 with the new, 1 impure track.
- **Score:** for each added row, ln(1/expected chance rows in its ellipse), zero when more than one is expected. The score of an object is the sum. By construction chance links should fall about as exp(-score).
- **Rule 1 is now:** V = 5 visits, at least 8 detections, arc of at least 60 days, **score of at least 20**.
- **Rule 3 is now:** every row of a left-out visit lies within 4.5 standard errors (two-dimensional, 0.07" added) of the prediction from the other visits.
- Rules 2 and 4 are unchanged.
- Basis: control sky 180 degrees, 7 windows (days -1045 to -775), 16,642 couples of pairs: 132 grown links with 4 visits, best score 6.1; none with 5 visits. All five control skies over the whole mission will test this. If any control object passes, or if the tail of the scores predicts more than 0.1 at the limit, the limit goes up and everything is judged again.
- **Real seeds with chance rows** (not covered by the turned skies): measured on the true sky with the tagged objects. Every accepted object that has tagged rows must have rows of one known object only, and its orbit must agree with that object. The share that fails is reported.
- Injections now go through `extend.py` and the same rules. The losses of `reduce.py` in dense fields are in the synthetic objects only as an average over the sky: completeness in the Milky Way will be too high by an amount session C is asked to measure.

## Entry 3, 24 December 2026, 12:16 UTC (before the final runs; no untagged track was looked at since entry 2 except the one named (2013 AZ60) in `STATUS-GAIA.md`)
- **Link windows:** 200 days, every 60 days, pairs of visits 0.5 to 190 days apart (was 90, 30 and 60 days). Why: on the first third of the mission this finds 1,893 of 3,000 synthetic objects (5 visits or more) against 1,427, and all that the short windows find. Session B had proposed it. Radial speed searched up to 0.7 of escape speed, to save time.
- **Growth with the giant planets** (session C's patch): the two-body path lost bright Trojans. C's test on 687 known objects in 22 windows: 181 clean tracks against 161, no foreign row.
- Control sky 180 degrees, one 200-day window (centre day -900), before C's patch: 100,656 couples of pairs, 896 links with 4 visits, 6 with 5 visits, best score 12.8.
- The rules for acceptance stay as in entry 2 (5 visits, 8 detections, 60 days, chi2 < 1.8, score 20, left-out visits within 4.5 standard errors, 5.5 to 30 au, bound). The five control skies decide whether the score limit must go up.

**Note to entry 3, 13:10 UTC:** for lack of time the control skies 60, 120, 240 and 300 run on every second window in the shares of A and B, and on all windows in C's share. Counts are scaled by the number of windows. Control sky 180 runs on all windows. C's first full control sky (10 windows): 1,958 links, 16 with 5 visits, best score of those 13.7, none passes.

**Note to entry 3, 14:20 UTC, before any track of the final run was looked at:** `extend.py` takes only links with 5 or more visits in their window, or with 4 visits and a score of at least 10. Links with 4 visits and less are nearly all chance (thousands on each sky) and would take hours to follow. The same cut holds for the control skies and the synthetic objects, so its cost is in the completeness.

## Entry 4, 24 December 2026, 14:56 UTC (after the first full result; before the deep run)
**Correction to the first full result (`STATUS-GAIA.md`, 14:45).** "Best score of an unnamed link 13.4" holds only for links with chi2 < 1.8. Among all 291 unnamed links the best score is 25.3 (4 visits, chi2 2.9). What separates is the combination: no unnamed link has 5 visits, 8 detections and chi2 < 1.8 together, at any score. Links of a real asteroid visit with chance rows exist (Big-Ben/69263: 4 of 9 rows tagged, chi2 1.84 where 1.8 is the limit, score 23.6). They were kept out by chi2 by a small margin. Session C found the reason: the score counts each row, so one visit with many real rows scores high by itself. The rules are not changed now, because the results have been seen. Any accepted link without a name will have to pass one more test: a score of 20 when only the first row of each added visit counts.

**Deep run.** Same steps and rules, whole mission, true sky and control sky 180 degrees, with:
- pairs down to on-board G 20.95 (was 20.7), which is the end of the log; up to 300 pairs per cell and day (was 150);
- distances from 7 to 31 au only (was 5.3 to 31): this cuts the cost about eightfold and leaves out the Trojans;
- the same cuts, windows, growth, extension and acceptance rules, with the distance rule at 7.5 to 30 au.
Reason: a Fable review estimates that known distant objects at G 20.4 to 20.9 would rise from 16 to 22 of 104 with this limit. Recovery will be measured with the same 2,000 synthetic objects.
Stop at 17:45 UTC whatever the state.

**Control skies of the main run:** phases 60 and 300 on A's share are dropped to make room. A's share has 180 (all windows) and 120 and 240 (every second window, run by C); C's share has all five; B's share has 180 and what is done by 17:00.

## Entry 5, 24 December 2026, 15:17 UTC: score limit raised from 20 to 30
Control skies followed over the whole mission so far: C's share with phases 60, 120, 180, 240, 300 (10 windows each), B's share with 180 (12 windows) and 60 (6 windows). That is 68 windows, about 2.1 times the whole mission. 438 links were followed. **None passes the rules.** But three have 5 visits, 8 detections and chi2 < 1.8, and one of these has a score of 19.6, just under the limit. Entry 2 says that the limit goes up in such a case.
Estimate: 3 such links in 2.1 skies, scores up to 19.6, mean excess about 4 (few numbers, so this is rough). At a limit of 30 this gives about 0.04 false objects for each whole sky; at 20 it would be about 0.5. The new limit is 30 for the main run, the deep run and the synthetic objects. The weakest accepted object of the main run has 59.6, so its result does not change.

## Entry 6, 24 December 2026, 15:50 UTC: score by visits becomes a rule for every object
Proposed by sessions B and C. A control sky in B's share (phase 300) has a link with 5 visits and a score of 60.8: 11 of its 14 rows are one asteroid (2003 FX110) seen within 2.5 days, the other 3 are chance. Only chi2 kept it out, so the limit of 30 of entry 5 does not protect against such links.
- **New rule 5: score by visits of at least 25** (`gaia/visitscore.py`: only the first row of each added visit counts). It holds for the main run, the deep run and the synthetic objects, on top of all other rules.
- Basis: 438 followed control links in 68 windows (2.1 whole skies): best 21.0; best with chi2 in order 16.4. Above 10 the numbers of links with chi2 in order fall by a factor e in about 2.5 units; at 25 this gives about 0.02 false objects for a whole sky. That is a model from few links. The direct statement stays: none in 2.1 skies, so fewer than 1.4 a sky (95%).
- Effect on the main run: the 534 accepted objects have 31 or more, so all stay. Of the 1,752 objects without the distance rule 11 fall below 30. Most of them are links of a real main-belt or Trojan visit with chance rows on other dates (5 to 15).

## Note to entry 4, 24 December 2026, 16:33 UTC: the deep run is cut to fit the time
It yields 300,000 to 460,000 couples of pairs in each window, too many to follow. Only windows -940 to -400 (the deepest part of the log) run here, and C's share there. A couple goes on only if its four rows fit one orbit with chi2 < 9 (main run: 25). True couples lose about 1% by this, chance couples about two thirds. There is no time for a control sky or for synthetic objects with these settings. So the deep run can only find something, not set a limit: an unnamed object from it would need all rules, and also most of its expected crossings (`gaia/expected.py`).

**Addition, 16:35 UTC:** even so there were 1 to 2 million couples in a window. Couples with a pair in a dense cell (where the limit of pairs was reached), and couples without any row fainter than G 20.7, are dropped before the growth (`gaia/thin.py`): 124,000 to 415,000 remain. So the deep run says nothing about the densest fields.

**Addition, 17:06 UTC:** the runs went faster than expected after stray processes were stopped, so the deep run also covers the middle of the mission (windows -340 to 320, B's share) with the same thinning. New stop time 18:15 UTC. The deep run on the other two thirds was judged at 17:03 UTC: no unnamed object passes; two more known objects do (2020 VF1, 2013 BL76); one mixed link (2010 RA31 with chance rows, score 45.6) passes entry 5 and fails the score by visits of entry 6.

**Result of the deep run, 17:36 UTC:** whole mission judged. Two known objects pass (2020 VF1, 2013 BL76), no unnamed one. Three unnamed links have 5 visits, 8 detections and chi2 < 1.8; they fail the score (15.7, 16.2, 20.4) and have 8 of 70, 7 of 21 and 8 of 43 expected detections.
