**My recommendation is to keep the TESS search engine, fix the statistical and follow-up problems below before launch, and make measured completeness the primary result.** The Sector 19 peak deserves dedicated follow-up. Gaia deserves a pilot before committing to the full log.

I reviewed the snapshots read-only. The gate logs were present under `survey-d/results/gates/`, absent from `lead/`. I ran no searches or simulations.

## 1. What is wrong or weak in TESS?

In decreasing order of urgency. Paths below are relative to `lead/search/`.

- **Broken orbit refinement — verified by inspection.** `stack.py:121` now saves `sd` as five speed-dependent values. `orbit.py:109–112,106,135` still divides a vector of orbit scores by that list. Normally this will raise a broadcasting error. Run `test_orbit.py` against freshly generated peaks, without old cached results. Interpolate the noise scale at each trial's speed. Establish which implementation produced the reported S19 orbit.

- **Completeness is overstated — verified.** `evaluate.py:7–11` excludes injections with less than 70% coverage and counts matches before deduplication. `report.py:18–33` deduplicates *before* cuts, so a stronger rejected artefact can erase a weaker valid detection. Compare injection recovery through the actual final catalog against the current evaluation, including edge losses. Also, the reported 50% is 15/30 in **21.75–22.00**, not a measurement at exactly 21.75.

- **The frozen protocol describes a different experiment — verified.** `clean.py:14` uses two-day splines. `stack.py:104–111,136` uses a grid floor of 6 and cap of 250. `geom.py:9` pads both distance and speed, and `stack.py:91–101` permits refinement outside physical bounds without rechecking them. Count final detections outside the advertised range. Freeze the actual configuration and repeat gates with it.

- **The false-alarm control may be biased — inference.** `field.py:35` excludes fields because their reversed count is high. Conditioning on unusually few reverse detections can make retained fields appear to have a forward excess. Moreover, reversed paths do not reproduce ordinary prograde asteroid contamination. Use one independent control to select fields and another to estimate contamination. Compare counts by speed, detector position and crowding.

- **Linking reconstructs a different trajectory — verified.** `survey-c/tools/c/from_peak.py:26–27` evaluates the orbit at the hit's coordinates, whereas `stack.py:25,115` uses the tile centre. Compare reconstructed endpoints with saved `ends` and remove any discrepancy before trusting the assumed six-arcsecond errors.

## 2. Could another technique do better?

**Keep the coherent matched filter.** It already implements the central idea behind [KBMOD](https://escience.washington.edu/incubator-14-kernel/) and radar track-before-detect. A flexible Viterbi search would admit vastly more noise paths. `METHODS.md` recovered 150/153 injections above threshold on their true tracks. That leaves little room for another trajectory engine on that test.

**My best additional experiment is speed-dependent subtraction.** `METHODS.md` measures S/N 8.7 versus 13.6 for slow versus fast injections at identical brightness. That is a calculated 0.49-mag gap. I suspect self-subtraction accounts for part of it.

Test four- and six-day splines against the current two-day model, keeping PCA fixed. Use identical injected strips, then blind-search representative tiles in both directions. Compare recovery at matched reversed counts, separately for 6–9 and 12–18 px/day. **Guess:** 0.1–0.25 mag improvement at the slow end. Allow 45 minutes.

For overlapping observations, jointly score a common orbit using both datasets, including individually subthreshold tracks. Two equal-depth independent observations offer an ideal **0.38 mag** gain before additional trials. Calibrate the entire linking procedure using displaced orbit predictions. I would prioritize this over implementing a new subtraction pipeline from scratch.

## 3. Settling Sector 19

**First, search deep contemporaneous ground exposures** from HSC, CFHT, DECam and Pan-STARRS using the full six-parameter orbital posterior. Prefer two nights with predicted positions inside the images. Coverage remains unverified.

The existing ZTF test has avoidable limitations. `survey-b/tools/b/peak_check.py:15–27` assumes zero radial velocity, and `archives.py:94–100` predicts geocentric positions. At six au, observatory parallax reaches **1.46 arcseconds**, significant for ZTF. Repeat with topocentric predictions, exact timestamps, fractional-pixel shifts and posterior-weighted tracks. Inject comparable sources into the actual ground images to establish exclusion power.

**Verified warning:** E measures 8.21 globally but only 5.54 locally, with a nonflat background. Both pipelines share the photons.

Check particularly for amplifier crosstalk from bright moving objects, mirrored trajectories on other readout channels, variable-star residuals, asteroid crossings and an inadequately modeled nearer orbit. Fit the distinctive TESS spacecraft parallax independently of smooth angular acceleration. Failure to recover its predicted phase would seriously weaken the astronomical interpretation.

## 4. Gaia

**Workable, conditionally.** Pair generation is easy. Contamination is the problem.

Calculated random pairs per square degree per overlapping scan pair, assuming uniform independent residual detections and a 5–27 arcsec/hour annulus:

| Residual density per deg² | 1.775 h | 4.225 h |
|---:|---:|---:|
| 100 | 5.4 | 30 |
| 1,000 | 538 | 3,046 |

These densities are illustrative. Measure them after filtering. Crowded-field correlations can make matters worse.

Change `gaia/tasks/gaia.md` before scaling:

- Decode `G = 21 − g_mag/64` and calibrate spacecraft time correctly. [ESA documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_auxiliary/ssec_dm_onboard_detection_af_xp.html).
- Gate on projected reflex **vectors** plus physically allowed orbital velocities. The quoted scalar speed interval misses quadrature geometries.
- Preserve visits across daily file boundaries. Require a consistent orbit across at least three separated visits, with one predicted independently.
- Five empty control skies give a 95% Poisson upper limit of **0.60 false objects per sky**. Thirty independent empty equivalents are needed for 0.10.
- Use Gaia-B's indexed regional extraction for sparse and crowded pilots first.

## 5. Remaining hours

**Calculated:** At 12–14 minutes per field, balanced distribution takes 3.2–3.7 hours. Part A alone currently has 25 fields. Redistribute it.

Spend the saved time on representative full-pipeline injections, S19 ground follow-up, and independent confirmation. Keep Gaia bounded until its pilot passes.

For a null result, publish effective area by magnitude and speed, recovery uncertainties, and contamination. Zero confirmed objects constrains population density only after measuring confirmation efficiency. Otherwise, report the detection completeness and unresolved peaks honestly. That is already valuable research.