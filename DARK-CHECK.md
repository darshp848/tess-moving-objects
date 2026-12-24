# Blended-star test on six Gaia "dark companion" entries

24 December 2026. A side job, separate from the moving-object search. **No astronomer has checked this work.** Nothing was sent to anyone.

## In short
- All six stars **pass** the test that eleven other entries had already passed. An independent rerun gives the same numbers.
- **The pass mark alone is weak.** With our limit of 10, about 14 percent of simulated star pairs that looked interesting and were fitted well also pass. By our own rule (at most 5 percent) the test does not work well enough at that mark.
- The six stars score far above the mark (93 to 7,365). Of 900 simulated pairs per star, none reached the star's own score with a good fit for five stars; 2 did for 1627721240008525184, the weakest case.
- **A pass does not prove a dark companion. A fail would not have proved a pair.** The test says nothing about mass, or whether the companion is dark.

## The question
Gaia measures where a star is, along the direction in which it scans. Two stars so close that Gaia only partly separates them shift that position by an amount that depends on the **scan angle**. Because the angle changes from visit to visit, this can look like a wobble caused by an unseen companion. Eleven of 17 entries on the open list SkyDex report a test against this; six do not. We ran it on those six.

## The test
It asks whether an orbit explains the data better than two models without an orbit: a **single star**, and a star on a bent path (**jerk**: acceleration that itself changes). Each gets six extra **scan terms**, waves in 3, 5 and 7 times the scan angle. **chi2** is the total misfit; near the number of visits (**transits**) minus 12 is good. The **BIC difference** is the orbit's gain in misfit after a charge for extra free numbers; positive means the orbit is better.
The entries state no numeric limit. We chose 10 before opening the data ([rules](dark-check/RULES.md), pushed first). The verdict uses the program unchanged (period up to 15 years). "Wide" allows 300 years and an eccentricity (how stretched the orbit is) of 0.99, or 0.998 for 3613605854438077568. Fail would mean the orbit loses even with wide limits.

| Gaia DR4 star | transits | orbit chi2 program / wide | BIC vs single + scan, program / wide | BIC vs jerk + scan, program / wide | verdict |
|---|---|---|---|---|---|
| 1627721240008525184 | 65 | 63.4 / 62.7 | 327.5 / 332.0 | 92.7 / 94.3 | pass |
| 2063403654534294784 | 84 | 107.6 / 103.6 | 3313.0 / 3444.4 | 232.6 / 243.9 | pass |
| 2769988000201399168 | 54 | 48.1 / 43.7 | 3078.7 / 3394.6 | 371.6 / 412.2 | pass |
| 3613605854438077568 | 57 | 70.4 / 55.0 | 5099.1 / 6547.0 | 377.7 / 493.2 | pass |
| 4557113343632888704 | 143 | 133.5 / 128.8 | 6108.3 / 6231.3 | 592.5 / 608.4 | pass |
| 6101159755902291968 | 69 | 59.0 / 59.0 | 107921.7 / 107921.7 | 7365.3 / 7365.3 | pass |

Five of the six program orbits stop at the 15-year cap: their periods are not measured. Only 6101159755902291968 has one (6.8 years).

**Known answers.** The unchanged program gave back every published number for three tested stars: 5098635773927579904 (72 transits, 87.7, 7714.9, 712.5), 4762746409139644800 (73, 55.6, 140.1, 48.2) and 3650696298653138432 (51, 51.4, 3219.3, 359.5).

**Independent rerun.** A separate subagent, not told our results, reran the program and wrote its own search for the wide orbit. No number differs beyond rounding. It reused the program's step that filters the raw data, so that step was not checked separately.

## Does the test work? Fake data
7,200 fakes with the real times, angles and errors of the six stars. Pair model: each star image is a bell curve of width 45 mas (thousandths of an arcsecond) along the scan, and Gaia takes the best-matching position. Separations 20 to 600 mas, brightness ratios 0.02 to 1. "Interesting" means the orbit beats plain jerk by 10. "Good fit" means chi2 per free number below 1.5. Ranges are 95 percent.

| Fake | all that pass | interesting, good fit: pass |
|---|---|---|
| single star | 26.7% (24.2-29.2) of 1,200 | 37 of 43; that is 3.1% (2.3-4.2) of all |
| pair, no motion | 10.2% (8.9-11.7) of 1,800 | 8.4% (6.2-11.4) of 440 |
| pair, slow motion (bound) | 10.7% (9.3-12.2) of 1,800 | 8.2% (5.9-11.2) of 416 |
| pair, 5 to 30 mas a year (unrelated stars) | 25.2% (23.2-27.2) of 1,800 | 34.3% (28.6-40.6) of 236 |
| all pairs | 15.3% (14.4-16.3) of 5,400 | **13.9% (12.0-16.1) of 1,092** |
| dark companion like the one claimed | 100% (99.4-100) of 600 | 100% (99.4-100) of 584 |

- Why so many single stars pass: the jerk model with scan terms has more free numbers than the orbit, so the orbit gets a bonus of about 12 to 15 points for nothing. Noise does the rest. The highest single-star score was 32.
- **High scores are rare for pairs.** Only 4 of 5,400 (0.07%, range 0.03-0.19) reached 90 with a good fit. All four were fast-moving pairs.
- With a 60 mas image (840 pairs, four stars) the 13.9% becomes 5.7% (3.2-10.0): the rate depends on the assumed image.
- The 3, 5, 7 terms describe this pair model well up to about 200 mas. Above that, about 19 percent of the shift is typically left over.

**Second test, no verdict.** With terms 2 to 7, the lowest BIC difference per star is 112 to 2,706. With 3, 5, 7 terms that also change with time, it is 58 to 3,020. The bonus is even larger here (every single-star fake passes at 10), so this shows only that the orbit still leads.

**Extra check, added after the verdicts.** We fitted the pair model itself, with steady relative motion, to the real data. It fits all six badly (chi2 per free number 3.9 to 155) and loses to the orbit by 117 to 8,800 BIC points.

## Second hint: the shape of the star images
Gaia lists how much the image fit varies with scan angle (`ipd_gof_harmonic_amplitude`) and how often it saw two peaks (`ipd_frac_multi_peak`, percent). Each star was compared with stars of similar brightness, colour and parallax from 120 random sky patches.
- The first look holds. The 16 stars with a value lie at 0.015 to 0.242. Similar disturbed stars (RUWE 2 to 6; RUWE says how badly a single star fits) have medians of 1.6 to 2.3. At most 3 percent of them lie as low as our star.
- Calm stars (RUWE below 1.2) have medians near 0.06 for most of the 16. Our stars sit within the calm range, though 12 of the 16 are above the calm median.
- Double peaks: 0 percent for 16 stars, 1 percent for one.
- Limits: 833357383526148864, 6849842748239227008 and 2769988000201399168 have only 3, 8 and 15 calm comparison stars. 6101159755902291968 has no value. The entries do not say they selected on these columns; if they did, this hint is worth less.

This speaks against partly resolved pairs. It does not exclude pairs closer than Gaia can notice.

## What stays open
- The pair model is simple. It leaves out the real image shape, the across-scan direction, the cut-out window, colour and a pair's curved motion.
- Fakes were tested with the program's 15-year limit only, not the wide limits.
- An ordinary pair orbiting each other, both stars giving light, is a real orbit and would pass. The entries treat that by a mass argument, which we did not check.
- Pairs were drawn evenly over the stated ranges, not as they occur in nature. The rates are not the chance that an entry is wrong.
- Repeated spectra or Gaia's next release could test the orbits.

## Files and credit
[Numbers](dark-check/results.json), [code](dark-check/code/), [fake results](dark-check/fakes.jsonl.gz). `orbit.py` (identical in all 17 entries) and `scan_test.py` (identical in the eleven) are reused unchanged under the MIT licence from github.com/macrogrants/skydex, `findings/code/gaia-dr4-5098635773927579904-dark-companion/`. Data: ESA Gaia archive, DR4.
