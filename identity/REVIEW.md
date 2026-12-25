# Review of session identity-3 (rules, programs, numbers)

Written 25 December 2026, about 00:42 UTC, by an AI reviewer (Claude, Fable model). No astronomer has checked this review. Nothing was sent to anyone. I read `RULES.md` and the programs in `identity/code` as of commits 36cf77a1 and 9d441ee3, and the intermediate files of the session. I did not see a final `RESULT.md`.

## Verdict: holds with limits

"Nothing kept for A19, A24, A27, A32" is supported by the programs and survived every test I made. It is a statement about the lists named, with the limits of findings 1 to 3. I found no error that could hide a true match for these four. For A11 and A14 the result is weaker (finding 3).

## What I tested

- **Planted positions (passes).** I wrote my own ephemeris: Sun and eight planets as separate masses, another integrator, my own light time, station and time-scale code. Start values: the published elements of `mpc-final/orbits.json`, and separately the states of `ours.json`. I made 80-column lines for A19, A24, A27, A32 at 10 dates from 1955 to 16 December 2026, 1 to 4 positions each, errors 0.1 to 1 arcsec, eight ground stations, one two-line satellite record in km and one in au at 350,000 km from the Earth. I put them in the middle of 60,000 real comet lines and ran `obs80.py` (with and without sorting) and `screen_pos.py`. **80 of 80 planted tracklets were kept**, in both runs. Largest distance 1.6 arcsec (1955, 1 arcsec noise); limits were 30 to 246 arcsec. The two start values differ by under 0.1 arcsec after 65 years. So parsing, dates, light time, satellite records, the 2-day pre-filter and the orbit propagation work for these objects.
- **Each night left out in turn**, orbit fitted again (finding 1).
- Counts of line types and of formats the parser misreads (findings 5, 6).
- Known-answer numbers, run again; orbit screen of the known answers run again after the change of 00:29.

## Findings

**1. A19 rests on its first and last night. Medium. Statement should say so.**
A19 has 8 positions on 6 nights in 1.9 years. Without the night of 12 March 2018 the predicted place moves by 329 / 222 / 109 / 89 arcsec (1968 / 1990 / 2005 / end of 2026); without 1 February 2020 by 373 / 241 / 108 / 119 arcsec. The screen limit there is 187 / 132 / 78 / 73 arcsec. So if one of these two nights is not the object, a true match outside 2012 to 2022 would lie 1.2 to 2.0 times outside the limit and would have been missed. The earlier orbit note already calls both nights weakly tested. For A24, A27, A32 the largest such move is 0.05 of the limit.
I ran the check for A19 again with each end night left out (own covariance, S about 150 to 1,300 arcsec before 2010): position lists kept 20 and 14 pairs (chance, 20 copies: about 19 and 17); orbit screens of the two orbit files kept 0. All 29 distinct pairs came out DIFFERENT in the joint fit with the same night left out (smallest largest-residual of ours: 36 sigma). **Result: A19 stays without a match under this doubt as well.** Change: add this second run to the result, or state the dependence.

**2. Coverage is narrower than "every published position". Medium. Wording.**
- The position file of unnumbered objects ends on 14 April 2026, the comet file on 8 April 2026 (last observation dates in the files; not June and September). The isolated tracklets run to 24 December 2026.
- 1,725 distant objects of the orbit file have an arc in days and a last observation after 14 April 2026. Their positions were not compared, only their orbits (plus what the circulars read contain).
- Positions of numbered objects were never read. 19,502 distant multi-opposition objects are compared by orbit at their last date only. This is sound for orbits that fit their own data, but it is an orbit test, not a position test.
- Objects with a under 5.5 au, q under 4.5 au, several oppositions and U 0 to 5 are in no orbit screen; numbered ones of this kind are in no list at all. Our four have q of 15 to 35 au with small errors, so this cannot matter for them; say it anyway.
- A designated object with observations after April 2026 and no orbit in either orbit file is not covered.
- Not testable in the orbit screen: 294 objects (292 comets with epochs before 1949, 1995 YY3, 1942 RH).

**3. The clause of 00:29. Honest, but a rule made after seeing the outcome. Medium for A11 and A14, none for the four.**
The entry says it was written after the first fits, gives the reason, and keeps the first verdicts. That is as the rules ask. The reason is real: the fit program fails on inner objects. In `pairs.json` the fit to their positions alone has an rms of 8,000 to 240,000 arcsec for such objects, so test (2) means nothing there and "no convergence" was the honest first verdict. Two weak points:
- The clause throws away the whole name. If a list has a wrongly linked night under some name, that night could be ours while the other nights are far away. Change: for each pair removed by the clause, test the kept night alone, as an isolated tracklet.
- It uses our orbit as the judge. For A11, S is over 1 deg for 31 of 77 years, and the kept counts equal chance (unnumbered 58 against 50.3 per copy; comets 117 against 111; isolated 7 against 8.5). The right words for A11 and A14 are "nothing above chance", not "not known".

**4. Motion limit. Low.**
The limit (3 arcsec an hour) is as large as the motion of our objects (1 to 6), so it only removes main-belt objects, and it can lose short noisy tracklets (C/2014 UN271: 175 of 181 found). I checked the stored lists: for A19, A24, A27, A32 no tracklet inside the distance limit was removed by the motion test (nearest not kept: 121 arcsec for A24 at a limit of 31; 148 for A27; none listed for A19 and A32). No match was lost this way.

**5. Positions given in decimal minutes are misread. Low. Code.**
`obs80.py` reads "HH MM.m" and "DD MM.m" wrongly (the decimals become seconds; error up to about 5 arcmin). 438 lines in the comet file (280 since 1950), at most 2,498 in the unnumbered file (of 26 million). These are old, coarse positions of bright objects, not objects at 20 au. Change: parse them, or count them as not read.

**6. Lines not used. Low. Statement.**
Types X/x, V/v, R/r are dropped: 5,446 "x" lines in the unnumbered file (replaced measurements), 882 roving-observer lines in the comet file. State the counts.

**7. Time before 1972. Negligible.** The leap-second table is applied wrongly before 1972 (error under 40 s, under 0.1 arcsec for these motions).

**8. Known-answer test. Fair for the chain, not for our own errors.**
Run again: 2010 WM75 19 of 19, 2013 VQ25 14/14, 1999 RG215 12/12, 2007 JF45 29/29, 2023 RN167 1/1, 2017 UX51 23/23, C/2014 UN271 175/181, 2005 BW49 3/7 (S over 1 deg, as the rules say). Largest distance was 0.25 S, so 5 S is generous for real data. After the change of 00:29 the orbit screen finds C/2014 UN271 (0.002 deg). Limits: the test uses published positions with 0.3 arcsec errors; ours claim 0.03 to 0.12 arcsec and are our own measurements, and a wrong night (finding 1) is not tested by it. One loose end: the JPL screen of the trial orbit of C/2014 UN271 also kept 2026 RY158 (arc 11 days, same plane, 0.004 deg at three dates). The result should say what that is; it does show that the orbit screen finds short-arc objects.

**9. Chance counts. Fine.** For the four, the copies give 0 to 0.035 pairs per list, so "0 kept" is what chance predicts too. Copies moved by 0.2 to 3 deg overlap the true region where S is large (A11); that makes the test cautious, not lax.

## Not checked
The downloads themselves and how fresh or complete the lists are; the parsers of SkyDex, circulars and confirmation pages; Giorgi table S1; the known answers of `IDENTITY-2.md`; the second-look session; the leave-one-night-out test for A14, A2, A5, A13, A11, A1; the 1,000 shifted copies of rule (4) (no pair reached it); a comparison with JPL Horizons (no network used). My planted positions follow our own orbits; they test the programs, not whether our orbits are right.
