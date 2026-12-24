# Rules for the blended-star test on six entries

Written 24 December 2026, before any epoch data (the single position measurements) of the six stars were downloaded or opened. Later changes are added at the end with time and reason.
What was known when writing: the text and results files of the entries, the published `scan_test.json` of the eleven tested stars, and a first look at `ipd_gof_harmonic_amplitude` by the lead session.

## Question
Gaia measures a star along its scan direction (angle psi). Two stars that Gaia only partly separates can give a position error that depends on psi. Since psi changes with time, this can look like a wobble. Does an orbit explain the data better than models that allow such psi-dependent errors?

## Stars
1627721240008525184, 2063403654534294784, 2769988000201399168, 3613605854438077568, 4557113343632888704, 6101159755902291968.

## The test (unchanged program)
`scan_test.py` and `orbit.py` from github.com/macrogrants/skydex, folder `findings/code/gaia-dr4-5098635773927579904-dark-companion/` (code MIT licence). `orbit.py` is byte-identical in all 17 entries, `scan_test.py` in the eleven that have it.
It compares the best orbit (12 free numbers) with
- S: single star + 6 scan-angle terms, sin and cos of 3, 5, 7 psi (11 free numbers);
- J: acceleration + change of acceleration + the same 6 terms (15 free numbers).

The score is a BIC difference: gain in chi2 (misfit), divided by the orbit's own chi2 per degree of freedom if that is above 1, minus a charge for extra free numbers. Positive: the orbit is better.

**Limit used by the entries:** they say the orbit "must beat" these models but we found no number in the text or code. The lowest published value among the eleven is 48.2. We choose 10, a common mark for strong preference. The choice is ours.

## Two versions of the orbit
- **P (program):** unchanged. Period up to 15 years, eccentricity up to 0.985.
- **W (wide):** period up to 300 years, eccentricity up to 0.99 (0.998 for 3613605854438077568, as in its entry). The P solution is one of the starting points, so W can never fit worse.

## Pass rule
Let P_min and W_min be the smaller of the two BIC differences (against S and J).
- **Pass:** P_min >= 10. This is the version the eleven had to pass, and it is the stricter one.
- **Fail:** W_min <= 0. Even with the wide limits the orbit does not beat a scan-angle model.
- **Undecided:** everything else, also if the W orbit has chi2 per degree of freedom above 2 (then no model describes the data), or fewer than 30 transits remain.

Both versions are always reported. A pass does not prove a dark companion. A fail does not prove a pair.

## Known answers (must come first)
Run the unchanged program on 5098635773927579904 and on two more tested stars, 4762746409139644800 (weakest published pass) and 3650696298653138432. Each published number must come back within 0.2 (chi2) and 0.5 (BIC). Otherwise stop and find out why.

## Fake data
For each of the six stars, with its real times, scan angles, parallax factors and errors (random Gaussian noise, errors enlarged by the square root of the orbit's chi2 per degree of freedom if above 1):
- (a) single star;
- (b) partly resolved pair. Plain model: the along-scan image of a star is a Gaussian with sigma 45 mas (about Gaia's along-scan image width); Gaia's position is the highest point of the match between the image of both stars and one star's shape. This gives the light centre for small separations along the scan and almost no shift for large ones. Separation 20 to 600 mas (even in log), brightness ratio 0.02 to 1 (even in log), direction random. Three kinds: no motion; slow motion as in a bound pair; fast relative motion of 5 to 30 mas/yr as for unrelated stars;
- (c) dark companion: the best W orbit of that star.

Reported: share passing P_min >= 10 with a 95 percent (Wilson) range; for (b) also the share among fakes that look interesting at all, meaning the orbit beats acceleration + jerk *without* scan terms by >= 10, and among those with orbit chi2 per degree of freedom below 1.5 (a "good fit").
The test **works against this pair model** if at most 5 percent of the interesting, well-fitted pairs pass, and it **keeps real cases** if at least 90 percent of (c) pass. This does not change the verdicts for the six stars; if the test does not work, a pass is worth little and the report says so first.

## Second test, reported separately, no verdict
- E: terms of 2, 3, 4, 5, 6, 7 psi (12 extra numbers). One psi is left out because it is the same as a shift of the star's position.
- T: terms of 3, 5, 7 psi, each also multiplied by time (12 extra numbers), for a pair that moves.

## Second hint from the catalogue, no verdict
`ipd_gof_harmonic_amplitude` and `ipd_frac_multi_peak` in gaiadr4.gaia_source for all 17 stars, each against its own control stars: G within 0.25 mag, BP-RP within 0.15 mag, parallax within 25 percent; calm (RUWE below 1.2) and disturbed (RUWE 2 to 6). RUWE says how badly a single-star model fits; 1 is good. We report where each star falls among its own controls.

## Independent rerun
One separate subagent gets the downloaded data and these rules, not our results, and recomputes the six rows.

## Added later (24 December 2026, 21:49 UTC, after the verdicts for the six stars were known; the pass rule is unchanged)
- **The limit of 10 is weaker than it looks.** The first fakes showed that ordinary single stars often score above 10. Reason: the jerk model with scan terms has 15 free numbers against 12 for the orbit, so the orbit gets a bonus of 3 ln N without fitting better; in the tests E and T the bonus is far larger. We therefore also report, for each star, how many of its own fakes reach the star's own score with a good fit. This does not change any verdict.
- **Extra check:** `pairfit.py` fits the plain pair model of the fakes itself (with straight relative motion) to the real data and compares it with the orbit.
- **Catalogue controls:** queries by magnitude over the whole sky timed out at the archive. Controls now come from 120 random patches of sky of 3.4 square degrees; the matching limits are as written above, calm stars are thinned to 1 in 20.
