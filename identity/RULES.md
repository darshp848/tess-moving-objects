# Rules of session identity-3: are our objects already known?

Written 25 December 2026, 00:14 UTC by the machine's clock, before any list was compared with any orbit. Seen so far: names, sizes and dates of the list files, `IDENTITY-2.md`, and the known-object parts of earlier notes. Made by AI programs; no astronomer has checked it. Based on `identity2/RULES-Q.md` (branch `identity-2`); changes are named. **Nothing is sent to anyone.**

## Our objects
A19, A24, A27, A32; then A14; then A2, A5, A13, A11, A1. Data: the positions in `assistant/report/mpc-final/*.psv` and `assistant/report/signal3_positions.psv` on `main`. One orbit each is fitted again to these positions alone (Sun with inner planets, four giant planets; no TESS places, no sums), with its covariance. Change from RULES-Q: it had TESS clouds for many objects; here each object has a ground orbit, so the error region comes from the covariance.
**Error region** at a date: the 1-sigma long axis of the predicted place, times 3 to allow for shared errors of one night (the review on `mpc-final` found that factor for A14). Called S below.
Before use: the fits must agree with `mpc-final/orbits.json` in a and q within 3 of its sigmas and in the place of 1 February 2027 within 3 sigma.

## Their lists
1. **Orbits:** every object of the Minor Planet Center's orbit file with a over 5.5 au or q over 4.5 au or e of 1 or more, any arc; every other object there with an arc in days or uncertainty 6 to 9; every comet in its comet files; the same classes from JPL's database (it has first and last observing dates).
2. **Positions of designated objects:** all observations of unnumbered objects and of comets that the Center offers as files, and for survivors of list 1 the observations of today from its service.
3. **Isolated tracklets** of all years. Lines sent in by us (TMOA..) are set aside.
4. **OrbitSift v6**, all positions in `anc/`. 5. **Giorgi** (Zenodo 25157200), tables S4, S5, and the orbits of S1. 6. **SkyDex**, public lists of distant objects. 7. Newest circulars and confirmation pages that open without an account.

## Screen
- **By positions (lists 2 to 6).** Every published position after 1950 is compared with our place at its own time. Observations of one name, station and night form a tracklet. Kept: separation at most 30 arcsec + 5 S, and for tracklets spanning over 0.02 day a motion within 20 percent or 3 arcsec an hour of ours. No published orbit is used, so a bad orbit cannot hide a match.
- **By orbits (list 1, S1, JPL).** Our place at the first, middle and last observing date of the object (at the last date only, where the list gives no first date) against the place from its orbit. Kept: at each of these dates within 0.2 deg + 5 S (as in RULES-Q); comets, whose observing dates may be missing from the file, are compared through their positions as well, and by orbit at perihelion time.
- If S at a date is over 1 deg, our place says nothing there: the pair is listed as "not testable at that date" and only the other dates count.
- Everything outside the screen is DIFFERENT for this check. The nearest object of each list is reported all the same.

## Decision for a kept pair
Joint fit of one orbit to our positions (their own errors) and all published positions of the object (0.5 arcsec each; 2 arcsec before 1995). Published positions off by over 0.5 arcsec and 3 times the rms in the fit to them alone are left out of both fits and counted. Starts: our orbit, their orbit if there is one, and a set of distances.
- **SAME** needs all of: (1) the fit converged; (2) rms of the published positions at most 0.15 arcsec above the fit to them alone (single night: above a straight line through it); (3) no position of ours off by more than 3.5 sigma, and chi-square chance of ours at least 0.001; (4) none of 1,000 shifted copies (our positions moved together by one random vector, 63 arcsec to 0.5 deg) passes (2) and (3) with a chi-square as low.
- **NOT DECIDED:** (2) and (3) hold but (4) fails; or no convergence; or fewer than 3 published positions; or a single-night tracklet for which the shifted paths below give 0.01 or more equal tracklets.
- **DIFFERENT:** converged, and (2) or (3) fails.
A single-night tracklet counts as SAME only if the joint fit passes (2) and (3) and shifted paths give fewer than 0.01 passing tracklets each. A fit that does not converge is never "no match".

## Chance
The position screen is run again with 200 copies of each of our paths, moved by 0.2 to 3 deg (random size and direction on the sky, the same through all dates). The orbit screen is run with 200 copies as well. Reported: kept per copy, beside the real count.

## Known answers first
1. The matches of `IDENTITY-2.md`: A6 = C1M76NP, A7 = C1M26YP and LA10352 must be found among the isolated tracklets from the ground orbits, and A12 = P10IKok; L10 = 2026 GV20 and L21 = 2026 DB72 must again pass the screen and come out SAME; 2026 ES136 and 2026 EH139 SAME, 2025 NA550 and 2026 ER137 NOT DECIDED with the programs of `identity-2`.
2. New: at least five known distant objects are treated like ours. A few of their observations (one or two years, 6 to 15 positions) are taken as "ours", an orbit is fitted, and the position screen must find the same designation again at other dates, and one comet among them on a long or backward orbit.
If a known answer is missed, the cause is found and written down before any "no match" is stated. Thresholds are not changed; a change would be a dated entry here.

## Second look
Another session repeats every SAME and every NOT DECIDED with its own program, and tests the nearest misses. A Fable session reads rules, code and numbers.

## Words
"Not in the lists named" means only: not found in these files, as they stood on this date. If a reported object is a known one, `ALERT.md` is pushed at once.

## Entry of 25 December 2026, 00:29 UTC (after the first screens and fits, before this clause was applied)
Seen so far: the position screen of the isolated tracklets, comets, unnumbered objects, OrbitSift and Giorgi, and the first joint fits. A19, A24, A27, A32, A2, A5, A13 and A1 had no kept pair. A11 kept 12 pairs whose fit did not converge. All are designated asteroids or comets of the inner solar system with years of positions, which our fitting program is not made for.
- **Clause added:** a designated object that has other nights (two or more positions, S under 1 deg) farther than 10 times (30 arcsec + 5 S) from our place is DIFFERENT "by its own other positions", also if the fit does not converge. The screen already asks for agreement at every testable date; the position screen had looked at each night alone. No limit is changed. The first verdicts are kept in the result file beside the new ones.
- **Comets with a perihelion date outside 1950 to 2027** are compared on 1 January 2020. Found with the known answer C/2014 UN271 (perihelion 2031), which the orbit screen had left out.
- **Known limits, limits not changed:** 2005 BW49 lost 4 of 7 tracklets because S was over 1 deg there (its trial orbit came from one year). C/2014 UN271 lost some tracklets from coarse survey images spanning half an hour, just over the motion limit of 3 arcsec an hour. Pairs inside the distance limit that fail only the motion limit are therefore listed too.

## Entry of 25 December 2026, 00:49 UTC (after the review and the second program)
No limit was changed. Added because of the review (`REVIEW.md`): each night of ours left out in turn; for A19 the whole position screen and the joint fits again without its first and without its last night; for every pair of A14 and A11 the kept night alone, as if it were an isolated tracklet. Repaired: positions given in decimal minutes were misread (old, coarse lines); all three large lists were read and screened again. Correction: the file of unnumbered objects ends with observations of April 2026, not June; the positions of distant objects seen later were fetched where their own orbit comes within 10 deg of ours.
The second program found that the factor 3 in S is too small for A14 (5 to 8 with 0.1 arcsec shared by a night). It therefore ran a wider screen of its own; see `second/SECOND.md`.
