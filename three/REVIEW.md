# Review of session three-1 (A33, A34, A35)

Written 25 December 2026, about 04:00 UTC, by the reviewer. State reviewed: branch `three-1` up to commit f7a5b53b (03:54 UTC). The reviewer is an AI program of the same family as the session. **No astronomer has checked this. Nothing was sent to anyone.** The reviewer first measured 37 images without knowing any result (`second/SECOND.md`, pushed 03:44 UTC), then read everything.

## Verdict in one line each
- **A35: holds.** Linked candidate over 2013 to 2024. Every new night is predicted by the other nights to 0.13 arcsec or better and found there. One entered position (8 August 2014) is badly chosen. 19 September 2013 is weak but not needed.
- **A34: the September 2018 group is real as a moving source of three nights; that it is A34 is likely but not shown by the session's own rule.** The written test failed (16 of 120). The test that replaced it was written after that failure and rests on S/N 3; my own count does not reach its limit. The orbit fit cannot test the link. "Meets the counting rules" in `RESULT.md` does not hold. Status: linked candidate, arc of 2.4 years not established.
- **A33: February 2017 is one peak on the track, not an established night.** Its test failed (4.5 percent), the fit is under the session's own limit (chance 0.007, limit 0.01), and the new count announced at 03:54 was defined after the failure. The arc that stands is October 2018 to March 2019.
- No object here is "new" in any sense: the check against known objects is the session's and was not reviewed here.

## 1. Do the positions agree?
Limit: 0.15 arcsec per axis and 3 combined errors. 19 positions of `positions.json` were measured by the reviewer's own program (`second/measure2.py`). **All 19 agree.** The largest difference is 0.139 arcsec (A33, 26 January 2019 03:56, a weak wide source, see 4c). Middle times agree to 0.01 s, but both programs take them from the same header, so this is no test of the clock.

| Object | Image (first program) | Middle, UTC | Second minus first, E, N (") | Combined error E, N (") | S/N first, second | Agree |
|---|---|---|---|---|---|---|
| A33 | c4d_170220_025053 | 2017-02-20T02:48:47 | -0.032, +0.011 | 0.102, 0.112 | 10.3, 7.6 | yes |
| A33 | c4d_190126_034734 | 2019-01-26T03:48:14 | +0.043, +0.054 | 0.123, 0.116 | 8.8, 9.2 | yes |
| A33 | c4d_190126_035548 | 2019-01-26T03:56:28 | -0.139, +0.079 | 0.222, 0.193 | 5.5, 5.5 | yes |
| A34 | c4d_180905_050342 | 2018-09-05T05:04:10 | +0.005, -0.007 | 0.163, 0.169 | 6.7, 5.7 | yes |
| A34 | c4d_180907_032501 | 2018-09-07T03:25:21 | +0.001, -0.008 | 0.122, 0.142 | 7.4, 7.1 | yes |
| A34 | c4d_180911_025147 | 2018-09-11T02:52:13 | -0.001, +0.004 | 0.086, 0.096 | 7.5, 7.3 | yes |
| A34 | c4d_180911_025443 | 2018-09-11T02:55:43 | +0.012, +0.006 | 0.116, 0.106 | 8.0, 8.0 | yes |
| A34 | c4d_210207_021930 | 2021-02-07T02:19:45 | -0.030, +0.014 | 0.153, 0.153 | 6.4, 6.3 | yes |
| A35 | dec107296 | 2013-09-19T02:23:35 | +0.012, -0.013 | 0.122, 0.110 | 5.4, 6.7 | yes |
| A35 | c4d_140808_053146 | 2014-08-08T05:30:43 | -0.004, +0.019 | 0.131, 0.161 | 5.2, 5.2 | yes |
| A35 | c4d_160901_020914 | 2016-09-01T02:05:05 | +0.003, +0.003 | 0.026, 0.023 | 46.8, 43.6 | yes |
| A35 | OMEGA.2018-11-20T01:54:31.243 | 2018-11-20T01:56:31 | +0.020, -0.044 | 0.104, 0.095 | 5.7, 6.4 | yes |
| A35 | OMEGA.2018-11-20T01:59:15.684 | 2018-11-20T02:01:15 | -0.012, +0.092 | 0.102, 0.102 | 5.7, 5.9 | yes |
| A35 | OMEGA.2018-11-20T02:03:59.945 | 2018-11-20T02:05:59 | -0.016, +0.008 | 0.105, 0.117 | 5.1, 4.9 | yes |
| A35 | c4d_190603_100206 | 2019-06-03T10:02:51 | -0.020, -0.023 | 0.126, 0.120 | 8.5, 8.7 | yes |
| A35 | c4d_191001_021333 | 2019-10-01T02:14:18 | +0.014, -0.045 | 0.115, 0.105 | 9.6, 9.8 | yes |

Images not in `positions.json`, second measurement only (offsets from the reviewer's orbit, E and N, arcsec):
- A35, 2 September 2016: joint fit with the fixed neighbour, S/N 23, at +0.11, +0.03. 5 September 2016: after taking out the fixed source under it, S/N 43, at +0.03, -0.01 (single fit: +0.14, +0.01). Both were rightly not counted, and both lie on the orbit.
- A35, 8 August 2014: 8 of 11 short frames have a peak (S/N 4.2 to 5.8). Mean offset of the 8: +0.01, +0.00, scatter 0.15 per frame. First four frames against last four: the source moved as predicted to 0.02 +- 0.08 arcsec. Three frames show nothing over 3.5.
- A34, 7 September 2018 g: S/N 6.7 at +0.27, +0.09 but 0.43 of the star width; 9 September r: S/N 5.7 at -0.14, -0.20, but something is there on two other nights (S/N 5.2 and 3.6); 11 September g: S/N 5.8 at +0.09, +0.03, sharp (0.64). 16 February 2021: S/N 5.9 at +0.13, +0.36, twice the star width. 24 February 2021: nothing over 3.5 in the first image; a blob of S/N 4.7 and 4.5 star widths in the second. I do not count any of these.
- A33, 1 August 2014: single frames S/N 5.1 at -0.68, +0.10 and S/N 3.9 at -0.70, +0.60 (1 sigma of the place 0.9 along); nothing over 3.4 in the third.

## 2. Orbits, fitted again
Own program `second/orbit2.py`: Sun and eight planets from DE440, own integration (DOP853), relativity term of the Sun, light time, observer on the ground. It uses nothing from `three/code`. Start values were taken from `orbits.json`, so a second, far-away solution would not have been found by me.

| | A33 | A34 | A35 |
|---|---|---|---|
| Positions | 12 | 10 | 17 (the session used 16) |
| a (au): mine / session | 15.25522 / 15.25522 | 15.68851 / 15.68851 | 43.98752 / 43.98694 |
| e: mine / session | 0.58287 / 0.58287 | 0.67596 / 0.67596 | 0.37296 / 0.37295 |
| i (deg): mine / session | 20.27383 / 20.27383 | 18.95801 / 18.95801 | 19.41652 / 19.41652 |
| q (au): mine / session | 6.36340 / 6.36340 | 5.08374 / 5.08374 | 27.58199 / 27.58194 |
| node, perihelion direction (deg), mine | 229.75512, 234.25480 | 143.31774, 269.96487 | 91.46860, 248.94257 |
| chi-square, dof, chance: mine | 36.12, 18, 0.0068 | 22.91, 14, 0.062 | 33.20, 28, 0.23 |
| chi-square, dof, chance: session | 36.12, 18, 0.0068 | 22.91, 14, 0.062 | 29.47, 26, 0.29 |
| largest residual (sigma), mine | 3.17 | 1.97 | 2.76 |

**The orbits agree.** For A33 and A34 to every digit given; for A35 the small difference comes from the one position more.

## 3. Would the chain stand if one night is wrong?
Each new night left out in turn, the others fitted, the place of the left-out night predicted with its error (`second/review_orbits.json`). "3-sigma area" includes the measuring error. For scale: these chips hold 0.002 to 0.006 peaks of S/N 5 or more per square arcsec, fixed sources and cosmic rays included (`second/density.json`), so an area of 0.4 arcsec2 holds a chance peak in about 0.1 to 0.3 percent of cases.

| Object | Night left out | Image | Fit without it: chi-square, dof, chance | Predicted 1 sigma, long x short (") | Miss E, N (") | Chi-square of the miss (2 numbers) | 3-sigma area (arcsec2) |
|---|---|---|---|---|---|---|---|
| A33 | 2017-02-20 | c4d_170220_025053 | 32.1, 16, 0.010 | 10.22 x 0.43 | +7.67, -0.73 | 4.0 | 126.24 |
| A34 | 2018-09-05 | c4d_180905_050342 | 12.1, 12, 0.437 | 0.07 x 0.04 | +0.35, +0.27 | 12.1 | 0.41 |
| A34 | 2018-09-07 | c4d_180907_032501 | 21.0, 12, 0.051 | 0.06 x 0.04 | -0.14, -0.02 | 1.9 | 0.28 |
| A34 | 2018-09-11 | c4d_180911_025147 | 14.7, 10, 0.143 | 0.11 x 0.07 | -0.06, -0.05 | 0.4 | 0.35 |
| A34 | 2018-09-11 | c4d_180911_025443 | 14.7, 10, 0.143 | 0.11 x 0.07 | -0.17, -0.25 | 6.2 | 0.35 |
| A35 | 2013-09-19 | dec107296 | 26.6, 26, 0.428 | 0.13 x 0.03 | +0.35, -0.01 | 4.8 | 0.43 |
| A35 | 2014-08-08 | c4d_140808_053146 | 23.7, 26, 0.594 | 0.04 x 0.03 | -0.31, +0.04 | 9.5 | 0.28 |
| A35 | 2016-09-01 | c4d_160901_020914 | 31.5, 26, 0.210 | 0.04 x 0.03 | +0.05, -0.03 | 1.7 | 0.05 |
| A35 | 2018-11-20 | OMEGA.2018-11-20T01:54:31.243 | 27.6, 22, 0.189 | 0.04 x 0.01 | -0.09, +0.01 | 1.2 | 0.16 |
| A35 | 2018-11-20 | OMEGA.2018-11-20T01:59:15.684 | 27.6, 22, 0.189 | 0.04 x 0.01 | -0.04, -0.09 | 1.9 | 0.14 |
| A35 | 2018-11-20 | OMEGA.2018-11-20T02:03:59.945 | 27.6, 22, 0.189 | 0.04 x 0.01 | -0.09, +0.10 | 3.0 | 0.18 |

- **A35: yes.** Any one night can go. 2016 is hit to 0.06 arcsec at S/N 44 to 47. The VST night is hit to 0.09 to 0.13 arcsec in three images.
- **A34: one night, yes; the group, no.** Inside September 2018 each night is predicted by the other two to 0.06 to 0.11 arcsec and a source is there. But the fit does not change when all September 2018 times are moved by -60 to +60 s (chi-square 22.90 to 22.93, `second/review_extra.json`). Two short groups of nights leave the orbit free to take up such shifts; the session's `splits.py` says the same with 15 arcsec. So "one orbit fits both groups" is a weak statement, and there is no third epoch with a clear detection.
- **A33: no.** 2017 is one image. Predicted without it: 10.2 x 0.43 arcsec; the source lies 7.7 arcsec along and 0.73 across (chi-square 4.0 for 2 numbers, fine). But the 3-sigma area is 126 arcsec2, where about 0.5 peaks of S/N 5 or more are expected before fixed sources are removed.

## 4. What does not hold

**a. A34, the rule was replaced after it failed.** Test 2 (written 02:56, changed 03:10) asked for exactly one chain on three nights and at most 1 of 100 moved regions with a chain. Result: 16 of 120. The session says so plainly. Then:
- the third night of the chain (9 September) was taken out because of a fixed source (I confirm the fixed source: S/N 5.2 and 3.6 on two other nights). The chain that was tested is then a chain of two nights, which the rule says is "reported, not counted";
- 11 September was added after the orbit was drawn over images the program had already read ("no prediction", in the session's words);
- prediction 3 with a new pass rule ("if 3a or 3b passes, the September positions count") was pushed at 03:34:17, and its result written at 03:36:07.
Test 3a passed on S/N 3.1 within 0.5 arcsec (0.25 percent of 2,000 places as high). **My own measurement at the same place: S/N 2.9 within 0.5 arcsec, and 2.3 percent of the other places in a 53 arcsec box are as high** (fixed sources not removed, about 3,200 independent places; `second/test3a.json`). Within 1.2 arcsec there is S/N 4.2, and two older nights give 2.3 to 2.8 there. With fixed sources left in, my count does not meet "1 in 100". A test at S/N 3 should not carry an arc of 2.4 years. Test 3b failed (S/N 4.45, limit 5).

**b. A34, everything outside the two groups is weak.** 24 February 2021: expected S/N 6 to 7, not seen (I agree: nothing over 3.5 and a wide blob). 16 February 2021: fails shape in both programs. 22 August 2017: failed. 31 August 2018: S/N 3. 16 September 2018: S/N 2.6 where 3.5 to 4 was expected. 23 October 2020 (expected S/N 19): with the new orbit the place falls in the gap between chips S29 and S30, 5.4 arcsec from the edge of S30 (1 sigma 1.2 arcsec; `second/test_oct2020.json`), so that image cannot decide. None of this speaks against the link. None of it confirms it. The TESS track of 2020 is not independent (it shaped the search region), as the session says.

**c. A34, 5 September 2018: error too small.** Left out, it is predicted to 0.07 arcsec and lies 0.35 east, 0.27 north of that: chi-square 12.1 for 2 numbers (chance 0.002) with the stated 0.10 arcsec. It is a g image at S/N 5.7 to 6.7 and 0.77 of the star width. The source is surely the same one (a chance peak within 0.45 arcsec is about a 0.1 percent case), but the error should be near 0.2 arcsec.

**d. A33, the fit rule.** `RULES.md` asks for "one orbit fits all (chance at least 0.01)". With 2017 the chance is 0.0068; without it 0.0097. So the rule was not met even before 2017 was added. The cause is one old image, 26 January 2019 03:56 (3.2 sigma). In my measurement that source is 2.1 times the star width and lies 0.139 arcsec from the first program's place, the largest difference of all 19. Without it: chi-square 21.6 for 16, chance 0.16, with 2017 in; 18.1 for 14, chance 0.20, without 2017. `RESULT.md` answers "yes" using the other limit (0.001, from `tasks/mpc-final.md`). Both limits are written rules; the result should name both. I would give that image a larger error or leave it out, and say so as a dated change.

**e. A33, February 2017.** Failed its test (136 of 3,000 moved regions, limit 1 percent). The rescue is a sum of three images of 1 August 2014 (S/N 6.6, 1 of 300 as high, limit 1 of 300: at the limit; and `open-1` had opened these images before). The rule speaks of "two images on different nights"; a sum that "gives no position" is used in place of an image. My single-frame values (5.1, 3.9, under 3.4) fit their sum but add nothing independent. The second exposure of 2017 has the place in a chip gap, so there is no motion check: one image cannot tell a slow mover from a faint galaxy or a noise peak.
The **addition of 03:54** repeats the failed count with a new test for fixed sources. It is dated and says why, which the rules allow. But it was defined after the first count was known, and it leaves out the image of 20 December 2017, which shows S/N 3.9 at the place (over the 3.5 line), while using the two images that show nothing. Whatever it gives, it is not a blind test, and the first count is the one that was written before.

**f. A35, 8 August 2014: the position that was entered.** Twelve frames, one "passes all rules" (053146) and was entered. In both programs it lies 0.26 arcsec west of the orbit; left out, it misses by 0.31 arcsec with chi-square 9.5 (chance 0.009). It is the largest outlier of my eight frames; their mean is on the orbit (+0.01, +0.00, error about 0.05). The night is good; the single entered place is the worst choice from it. Use all frames with a peak, or their mean, and say that this is not what `positions.json` holds now.

**g. A35, 19 September 2013.** One 30 s raw frame, no cosmic-ray cleaning, S/N 5.4 (6.7 in my program), 0.35 arcsec from the left-out prediction (1 sigma 0.13; chi-square 4.8). It is 0.4 to 0.6 mag brighter than expected, and the session's own planted copies of the expected brightness are found in 1 percent of cases. A chance peak in the 3-sigma area is a case of about 0.3 percent or less. So the weight of this night is small: a true object would rarely show, a false peak rarely too. "Passed" is right by the written rule; "the arc starts in 2013" leans on it alone. Without it the arc starts 8 August 2014.

**h. Blends, artefacts.** 5 September 2016 (A35) sits on a fixed source 0.52 arcsec east (S/N 15.6 on 1 September); 2 September 2016 has a fixed neighbour 2.5 arcsec east and seeing of 1.8 arcsec. The session left both out, rightly. In the 2014 raw frames several peaks are sharper than stars (0.33 to 0.51 of the star width); single frames there must not be used alone. The VST frames were corrected with the median of four other frames only.

**i. Clocks.** Both programs use header start plus half the exposure. For A35 (3.7 arcsec an hour) a minute is 0.06 arcsec and does not matter. For A34 the fit is blind to +-60 s (see 3). For A33, moving the 2017 time by +-75 s changes chi-square by 0.5. So no time error can be found from these fits, and none can be excluded. Pan-STARRS times (TAI) are not used anywhere. The session checked known asteroids for 2013, 2014, 2016 (to 10 s) and not for the VST and February 2017; I did not repeat that.

**j. Same motion by another object.** A34 moved 1.11 arcsec in 210 s on 11 September 2018 (mine: -0.84, -0.73; predicted -0.75, -0.53), 19 against 16 arcsec an hour, within the errors. At opposition this rate means a distance near 6 au, far slower than main-belt asteroids, so a chance main-belt chain is unlikely. An unrelated distant object in the 3.9 degree band is not excluded by the fit, because of 3. I made no count for it.

## 5. Were predictions pushed before images were opened?
Push times from the reflog of `origin/three-1` in this checkout, against the time the image files were written on the machine. A program could have read pixels without saving them; file times cannot show that.

| Prediction | Pushed (UTC) | First file of these images written | Margin |
|---|---|---|---|
| A35, VST 2018 | 02:45:44 | 02:46:19 | 35 s |
| A34, table 1 (February 2021) | 02:56:29 | 02:56:38 | 9 s |
| A35, VR September 2016 | 03:00:32 | 03:04:33 | 4 min |
| A33, VR February 2017 | 03:00:32 | 03:15:03 | 14 min |
| A35, 2013 to 2015 | 03:09:05 | 03:09:38 | 33 s |
| A34, change to test 2 (written 03:10:22) | 03:11:09 | 03:10:40 (one chip of exposure 771013) | **-29 s** |
| A33, 1 August 2014 | 03:22:34 | 03:22:41 | 7 s |
| A34, prediction 3 | 03:34:17 | 03:34:46 | 29 s |

All predictions were pushed before the files were written, with one exception of 29 seconds for the changed rule of test 2 (the table of test 2 itself was pushed at 02:56). Another chip (N26) of the exposure of test 3a was on disk at 03:29, used as an other-night image; the predicted place is on chip N17, written 03:34:46.

## 6. What I did not check
The known-object check (job 1). The moved-region counts of the session (I only made density estimates and one count for 3a). The coma numbers. The 11 old positions of A33, 6 of A34 and 9 of A35 that were not in my list (except five). Whether a different orbit family fits A34. Clock errors of the cameras.

## 7. What would settle it
- A34: one clear detection (S/N 7 or more) at a third epoch, predicted first. With the present orbit the places of 2019 and 2020 are known to about an arcsecond.
- A33: a second image on another night before October 2018 (the Subaru images of July 2015 that need an account, or other deep frames), with the motion seen.
- A35: nothing needed for the chain; replace the 2014 position.

Files of this review: `second/orbit2.py`, `second/review_orbits.py` and `.json`, `second/review_extra.py` and `.json`, `second/test3a.py` and `.json`, `second/test_oct2020.py` and `.json`, `second/density.py` and `.json`.
