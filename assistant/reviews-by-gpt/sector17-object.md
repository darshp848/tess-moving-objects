**Verdict: I could not break the identification.** The orbit survives an independent calculation. I did find problems with the claimed measurement precision, brightness agreement and false-match accounting. I would report S17 **after Signal 3**.

I inspected the local branches and commit history and independently integrated and fitted the orbit using the repository's DE440s planetary data. I did not remeasure the original images or query outside catalogues.

## 1. Recount — holds

The original evidence contains **19 distinct ground positions on 13 nights**. All 19 were sought using predictions that excluded the corresponding observations. The strongest independent test is the 12 Pan-STARRS positions predicted from DECam and SDSS alone.

Each entry below is **S/N / angular offset in arcseconds**, using the recorded search predictions. DECam uses the final measured S/N. SDSS uses r-band S/N.

| UTC date | Telescope | Individual sightings |
|---|---|---|
| 2009-10-18 | SDSS | 16.4 / 0.33 |
| 2009-11-10 | SDSS | 12.9 / 0.36 |
| 2010-08-16 | PS1 | 7.2 / 0.33, 6.0 / 0.25 |
| 2010-08-21 | PS1 | 5.4 / 0.53, 6.0 / 0.21, 7.2 / 0.28 |
| 2010-09-16 | PS1 | 6.9 / 0.17, 7.4 / 0.22 |
| 2011-09-18 | PS1 | 8.1 / 0.15, 8.4 / 0.11 |
| 2013-09-23 | PS1 | 8.2 / 0.16, 6.7 / 0.13 |
| 2013-10-24 | PS1 | 5.4 / 0.28 |
| 2018-09-02 | DECam | 16.6 / 40.0 |
| 2018-10-13 | DECam | 20.5 / 41.5 |
| 2018-10-15 | DECam | 10.1 / 41.5 |
| 2023-10-25 | DECam | 12.9 / 3.86 |
| 2024-11-09 | DECam | 17.4 / 0.73 |

Evidence: `archive-hunt`, `results/archive/RULES.txt:22–36,93–108,131–154`, `s17_positions.json`, `s17_ps1.json`.

**New evidence during review:** commit `ddf53bd` adds five PS1 dates through nightly stacks. The 18-night fit replaces the six existing PS1 nights with stacks, avoiding double counting.

| Additional date | PS1 S/N / offset |
|---|---|
| 2010-06-29 | 6.03 / 0.09 |
| 2011-07-22 | 5.02 / 0.54 |
| 2011-10-05 | 5.37 / 0.22 |
| 2013-06-25 | 6.11 / 0.11 |
| 2013-10-06 | 6.60 / 0.22 |

June 2013 actually uses one image. `s17_ps1_nights.json:518–545`.

## 2. Advance rules — worth fixing

Commit order supports advance registration. UTC rule → result times were:

- ZTF 12:04:38 → 12:09:03.
- DECam 12:49:03 → 12:57:11.
- Later DECam 13:16:33 → 13:18:23.
- SDSS 13:21:52 → 13:26:28.
- PS1 13:26:53 → 13:27:20.

Git cannot establish when somebody first inspected data. PS1 counts were already known, and its original rule changed (`RULES.txt:63–69,146–151`).

More importantly, `hunt.py:70–76` calculates widths and depths without enforcing both written cuts. `sdsstest.py:8–13` omits the morphology cut from controls.

**Test:** rerun the saved detections and controls through identical written cuts.

## 3. Chance matches — worth fixing

PS1 has 87 search rows, 84 distinct timestamps, 69 populated rows and **66 distinct populated timestamps**. Three rows repeat. `ps1test.py:7–15` skips empty rows, hence 20,700 actual shifted tests across 300 trials.

The reported 0.01 is a plausible **mean false count per search**, implying approximately 1% probability of at least one false match under a Poisson assumption. I cannot reproduce the exact value because the individual control results are absent.

DECam's original three searches yielded 27/50, 8/50 and 40/50 shifted matches. Unrelated peaks are common. Their agreement on one orbit carries the evidence. SDSS reports zero in 600 controls. The new stacks contain one passing control among 1,000.

**Test:** repeat the entire selection and orbit-fitting sequence on shifted tracks, retaining every outcome. No defensible experiment-wide false-match probability exists yet.

## 4. Brightness — worth fixing

I corrected for Sun-object and observer-object distances and tested constant brightness separately by band.

| Band | χ² / degrees of freedom |
|---|---:|
| g | 0.10 / 1 |
| r | 23.56 / 8 |
| i | 25.76 / 9 |
| z | 2.45 / 3 |

The r and i probabilities are approximately 0.003 and 0.002. The nightly stacks retain this tension. A perfectly constant source with the quoted errors is a poor fit. Calibration differences, phase angle, threshold selection or rotation could explain it.

**Test:** common-system forced photometry including nondetections and phase corrections.

## 5. Orbit — holds, with one serious qualification

My independent seven-position fit gives heliocentric **a = 33.281525 au, e = 0.3642393, i = 38.720078°**, χ² 4.275 versus 4.280 recorded. Semimajor-axis difference from the saved no-ZTF state is 0.000003 au.

DECam alone predicts both SDSS positions within 0.86″. Maximum DECam leave-one-out error is 1.36″. The new 18-night fit gives χ² 26.92 for 30 degrees of freedom.

**Would change a conclusion:** the original 19-position catalogue fit fails its own statistical standard. I obtain χ² 86.79/32, agreeing with `s17_orbit6.json:62–64`. Correcting the reported PS1 timing discrepancy still gives approximately 83/32.

**Test:** independently remeasure the PS1 centroids and uncertainties before submitting those positions.

## 6. Overstatement — minor

`NOTE-FOR-A.md:27` says no expected exposure fails. That exceeds the evidence. Two later stacks expected at 5.92 and 5.46 reach only 4.28 and 4.12 (`s17_ps1_nights.json:475–517,594–635`). Neither is alarming.

## 7. Reporting order

**Signal 3 first.** Its eleven positions already have independent pixel measurements agreeing within 0.03″ (`lead`, `peak3_final.md:5`). S17 lacks equivalent independent measurement validation. Its existence looks convincing. Its submission-quality astrometry needs that check.