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
