# Where the uncertainty goes, step by step (24 December 2026)

Written by an AI session (Sonnet). No astronomer has checked it. Code was read, not rerun. "Inferred" means my reasoning, not a measurement. Branch heads read: `lead` 198f292 / 5f55a9e, `main` d6ef623.

Words used: **error bar / sigma** = how far a number could reasonably be off. **S/N** = signal divided by noise. **chi-square per degree of freedom** = how big the leftover misfit is compared with the error bars (about 1 is right; far below 1 means the bars are too big or the points are not independent; above 1 means too small). **Heliocentric / barycentric** = measured around the Sun's centre / around the balance point of the whole solar system. **a, e, q** = orbit size, orbit stretch, closest approach to the Sun.

## Table

| Step | Carried? | Evidence | Touches | How large |
|---|---|---|---|---|
| 1. Noise after star removal and smoothing | yes for S/N | lead:search/stack.py:77-91 (S/N unit measured from random tracks); clean.py:47-49 (leverage), 75-79 (bad-pixel down-weighting) | all TESS S/N | |
| 1. Signal removed by the cleaner | partly | stars are subtracted with splines and principal components (clean.py:31-43). S/N is measured after it, so S/N is not inflated; **brightness (flux) is** low. Fable's cleaner returns 0.84-0.85 of a planted source (fable-s11:REVIEW-S11-FABLE.md step 4). The lead's depth uses planted sources (depth.py:11-31) | TESS brightness, A9 fading, A3 | lead's own cleaner loss: not found quoted |
| 2. Shift rounding, pixel response | yes (S/N re-measured with interpolation) | stack.py:72-74, 94-115 | | small (inferred) |
| 2. Best of many trials biased high | partly: the pass line is high and reversed/shifted searches are used; the quoted S/N and flux are not corrected | stack.py:118-136; lead:results/followup/peak4.md:31; fable-s11... review's A3 note peak4_review.md:53 | A3 third sector; all "expected S/N" | inferred: z 9.8 best of a 5-number search is about 9.5; more near the limit |
| 3. Time | yes | load.py:60 (mid frame), orbit.py:66 and linker tools/p/lite.py:80 (back to spacecraft time), peak3_final.md "Times", identity2/code/core.py:20 (TDB), light time core.py:61-70 | all | nothing found |
| 4. TESS pixel to sky | **partly** | see Break 1 | links, N1-N4, A4, A5, A9 | up to about 13 arcsec at one place vs 3-5 arcsec assumed |
| 5. Ground star tie, A1 | yes | code/peak3_final/measA.py, measB.py, injphot.py, final.py:7 | A1 | same-night tie errors treated as independent, but tie (0.011-0.02") is below centroid error: negligible |
| 5. Ground star tie, A13 | partly | Break 3 | A13 | |
| 5. Ground positions, A11 DECam | **no** | Break 2 | A11 | |
| 6. Fit weights, A1 | yes | final.py:13: chi2 12.8 for 16 free = 0.8 | A1 | good |
| 6. Fit weights, A13 | partly | Break 3: (6.41+3.3)/24 = 0.40 | A13 | |
| 6. Points sampled from one fitted TESS line | partly | linker tools/c/link.py:147-153 does it right (4 numbers per line). identity2/code/joint.py:23 uses 9 places at 6" each as independent; survey-e:ztf_e7/e7.py:32 sums 9 places but tunes the size on purpose | identity tests (thresholds, little effect) | small (inferred) |
| 6. A11 ZTF stages reuse data | partly | ztf_e7/years.py `sample`: prior is the last stage's spread, widened about 3.3 times (`- .045 * (X**2).sum(1)`), then the same images are fitted again | A11 formal errors | about 5-10% too small (inferred); forward tests unaffected |
| 7. Orbit to place | yes, full covariance, but of errors known to be too small | peak3_final/orbit.py fit/elerr; followup.py `Cloud` (samples the chain) | A1, A3, A9, A11 | Astra: 1.2x (A3), 1.4x (A11). For passes, a narrow region is not a problem; for misses it is |
| 7. A9 miss in S100/S101 | yes: the review's box (99% +-22 px) is close to Astra's independent width (99% 570" = 27 px) | review-s11/RULES.md:60-64; main:assistant/reviews-by-gpt/cloud-orbit-errors.md | A9 | **out of date:** lead:results/followup/s11_third_sector.md (16:45 UTC) now reports a joint S100+S101 pass at S/N 5.1, about 1 mag fainter than expected. FINDINGS (16:37) still says the deciding test failed. "V about 23.1" has no error bar and is the best of 6,000 orbits |
| 8. Brightness | **no** in several places | Break 5; FINDINGS weak point 4 admits no common scale | A1, A3, A13 | |
| 9. Chance numbers | partly | Break 6 | A13, A11 | verdicts unchanged |
| 10. Orbit frame and date | **no** on the page and in notes | own section below | A1, A7, A11, A13, N4 | up to 0.64 au against quoted 0.005 |

## Breaks, worst first

### 1. TESS position errors come from planted sources, which cannot see the sky-map error
- Line: lead:tools/c/from_peak.py:5-6, "Errors ... 3 and 0.3 above, from 387 recovered injections in S19 1-2"; same numbers in linker tools/p/lite.py:80.
- Planted sources are added into the pixels using the same pixel-to-sky map that later reads them out, so any error of that map cancels (inferred from inject.py:14-33).
- lead:tools/c/FINDING-WCS.md: with the column bug fixed, stars at one place still miss by 0.42, -0.44 px (13 arcsec): "That was not checked."
- Stars also move tenths of a pixel within a sector (orbit.py:42-45, "differential velocity aberration... load.py does not register the frames"). Follow-up corrects this (orbit.py:68); the linker's track (lite.py:77-84) does not.
- Effect: a true pair can be rejected, predicted boxes can be too tight, link probabilities are not real probabilities. The small chi-squares of accepted links show it is not this bad at those places.
- **Test:** for about 30 field-sectors, centroid bright Gaia stars in binned images at start, middle, end, on a grid of places; report measured minus map, in arcsec, per place and time. Then rerun the linker with that floor. If the floor is over 3-5", re-screen rejected pairs; if under 1", close this.

### 2. A11's three DECam nights have no error bar at all
- lead:search/followup.py `dig`: `hits = [dict(ra=float(R[a, b]), dec=float(D[a, b]), E=round(float(X[a, b]), 2) ...` where a, b is the brightest **pixel** (0.262" grid). No centroid, no star tie of our own, no sigma. survey-e:results/followup/s0018_867_1974.md: all four 2018 places sit 0.2-0.4" west; "formal errors are therefore too small".
- Public sentence: "three DECam nights of 2018 ... show a source within 0.5 arcsec" (offsets listed are 0.27-0.47").
- **Test:** run the A1 code (measA/measB/injphot) on the four 2018 exposures and the 2014 one; then one joint fit of ZTF and DECam. If chi2 is about 1 and offsets fall inside errors, A11's position claim is solid; if the west offset stays at several sigma, say the orbit is not good to that level. It also decides the 2014 source (4" off).

### 3. A13 single-night errors are assigned, not measured
- identity-2:identity2/code/groundfit.py:5: `max(max(.05, 3 * max(tie_cubic error)) if 'cfht' ... else .1, seeing / sn / 1.5)`. A floor of 0.1", a tripling factor, no star-tie term for non-CFHT frames, no planted-source scatter. chi2 6.41 for the 12 places plus 3.3 prior: 0.40 per degree of freedom.
- The element errors in results/A13_orbit_final.json (a 68.790 +- 0.0046) come from these. identity2/results/A13_places_2027.md says they are "probably too small by a factor of two or more", which the low chi2 does not show; neither is measured.
- The 12 detections and the 0.11" largest miss are not affected.
- **Test:** same planted-copy centroid test as A1 on the 12 frames, plus star scatter divided by root N; refit; quote the new errors and chi2. Changes error bars and 2027 region, not the existence claim (inferred).

### 4. "Expected" S/N in another sector has no error bar, and starts from a picked maximum
- main:FINDINGS.md A3: "Missed in a third TESS sector where it should have shown."
- lead:results/followup/peak4.md:27: flux 0.337 +- 0.031 e/s in S19, 0.234 +- 0.044 in S59: a difference of 0.103 +- 0.054, **1.9 sigma**. Forced sum there gave S/N 5.3-5.7, none of 1,000 shifted copies as high. The blind limit was 6.5.
- So "missed the blind limit, and about 2 sigma fainter than expected" is what the data say.
- **Test:** plant sources of S19 flux along the S59 orbit (200 copies); report the share found above 6.5 and the spread of recovered flux. If more than a few percent miss, or land near 0.23, the sentence against A3 should be softened.

### 5. Brightness changes are not corrected for distance and viewing angle
- FINDINGS A1: "About 0.3 mag brighter in 2024 than in 2021, not explained". The raw magnitudes are compared (peak3_final.md quality table).
- My arithmetic (a1_mag.py): correcting for distance from Sun and Earth leaves 0.25 mag; also for viewing angle (0.04 to 0.15 mag per degree) leaves 0.18-0.23, with errors of about 0.07 per image: 2 to 3.5 sigma. Part of the "unexplained" change is geometry; the rest is the size an ordinary rotating body can show (inferred).
- Also: ZTF stack brightness is read at the place of highest S/N and is likely biased bright (peak4_review.md:53, ratio 0.82; cause not resolved).
- **Test:** reduce all magnitudes to 1 au and zero angle with one stated slope, add a zero-point error per telescope, refit constant brightness. Say "not explained" only if it still fails.

### 6. "0 of 2000" shifted places are not 2000 separate tries
- identity-2:identity2/RULES-A13.md: 2,000 shifts inside 25-170 arcsec (about 89,000 square arcsec), each search about 32 x 6: at most about 460 non-overlapping. So the floor is about 1 in 460, not 1 in 2,000. S/N 10-18 against shifted maxima of 5-6 is not in doubt. Same kind of overlap in A11 (200 places) and A9 (400).
- **Test:** repeat one window with non-overlapping places on several CCD areas; quote the count actually independent.

### 7. Orbit size and stretch are quoted without saying around what, or when
See next section. It is a real break for the page (A7) and for the error bars.

## Frame and date (row 10)

Computed from saved state vectors (helio.py, helio2.py; Sun from JPL DE440s), same date for both frames:

| Object | a around Sun | a around barycentre | difference | quoted error | e difference | q difference |
|---|---|---|---|---|---|---|
| A13 | 68.790 | 69.433 | **+0.64 au** | 0.0046 (140x) | +0.0033 | +0.072 (60x) |
| N4 | 62.16 | 62.72 | +0.55 | 57 to 73 (inside) | +0.0036 | +0.017 |
| A11 | 54.321 | 54.538 | +0.22 | 0.002 (100x) | +0.0028 | -0.012 |
| A1 (peak3_final.md) | 45.687 | 45.648 | -0.039 | 0.0011 (35x) | -0.0027 | +0.091 |
| A8 | 8.796 | 8.780 | -0.016 | 0.0018 (9x) | -0.0012 | -0.002 |
| A9 (q only; a has no meaning for a near-parabola) | q 16.739 | q 16.728 | | 0.008 (1.4x) | +0.0008 | -0.011 |

**Date.** A13 around the Sun, same orbit: a = 70.18 (2016), 69.48 (2018), 68.79 (2020), 68.74 (2022), 69.52 (2024), 70.31 (2026). So "68.8 au" needs a date; 69.4 (barycentric) does not move like this.

**Mixing on the page and notes.**
- FINDINGS A7 "orbit 27.7 au": OBJECTS.md:182 gives 27.563 around the Sun, which rounds to **27.6**. 27.7 is the barycentric value (coordinator's report of 27.68; I did not find that line) or the rough TESS-only orbit (lead:results/part-epoch2/README.md:18, "a 27.7"). Either way it is not the same kind of number as the rest.
- The other page values I compared with OBJECTS.md (A1-A6, A8, A10-A13) are the Sun-centred ones. A1 would read 45.6, not 45.7, around the barycentre.
- LINKS/linker elements are Sun-centred (link.py:185-188). OBJECTS.md says "heliocentric" for each orbit it dates. identity2 notes label A13 "heliocentric". identity2/LITERATURE.md:210 carries one "(bary)" value, labelled.
- N4 "28.8 au", N1-N3 on the page are present distances, not orbit sizes.

**"No match" comparisons.**
| Comparison | Their frame/date | Ours | Kind | Could a true match be missed? |
|---|---|---|---|---|
| identity2 screen/joint (OrbitSift, Giorgi, MPC short arcs) | measured places; MPC elements properly converted (lists.py) | barycentric state | sky place | no. Safe |
| known-desk tools/k/reverse.py vs Han et al. | barycentric, JD 2460000.5 | converted to theirs, for A1-A4, A6-A10 | elements, done right | no. Window di<0.3, a 5%, q 1 au |
| review_s7_s6 (A4, A5, A6 etc.) vs MPC, Han | a 8%, e 0.08, i 1, node 8; Han frame given | both | elements | no: window is far wider than the frame gap |
| peak3_review (A1), peak4_review (A3) | a windows of 4.5 and 2.5 au | Sun | elements | no |
| survey-e (A11) | nearest by a, e, i, node; exclusions on node/perihelion of 9-140 deg | Sun | tilt/node | no |
| prior_search/check_near.py (all 13 vs Giorgi) | barycentric, per-row epoch ([README](https://zenodo.org/api/records/25157200/files/README_tables.txt/content)) | Sun | filtered on tilt and node only; a, e printed for a person to judge | no for the filter; a reader could wrongly reject on a 1% difference |
| linker new pairs vs 3,117 reports; A13 vs Han | | | tilt/node, distance, CCD | safe |
| **known-desk/tool D forward check of supp.json** | **Giorgi elements are barycentric; supplement.py loads a, e, i, node, peri with no conversion and survey-d:tools/d/known.py:153 turns them into Sun-centred states with the Sun's mass** | | sky place from wrongly framed elements | **yes, partly**: inferred error at 35 au about 35-55" (2 px) at the epoch plus 15-20"/yr (about 0.8 px/yr). MATCH needs 3 px, so a true Giorgi match can drop to NEAR; past about 15 px (roughly 15 years) it is missed. Which frame SkyDex/GCT use: not checked. None of the 13 rests on this alone (check_near covers them by plane). Peaks labelled "none" or "weak" near a Giorgi orbit could be affected |

One earlier miss of exactly this kind is on record: known-desk:NOTE-FOR-K.md, "That hid a match" (TESS TNO-9; 0.4 au in a).

**Test:** in supplement.py convert Giorgi rows from barycentric at their row epoch (or use their RA/Dec columns), rebuild, rerun KNOWN.csv, list every changed verdict.

**What the page should use:** barycentric a, e, q for all objects, with the date stated once; keep "distance from the Sun" as it is. Sentence for a layman: *"Orbit sizes are measured around the balance point of the whole solar system, not the centre of the Sun, because for bodies this far out the Sun itself wobbles enough to shift the number by up to about 1 au from year to year."* (Values not computed here: A2, A3, A10, A12; take them from each state vector. Han-frame values already printed: A4 41.75, A5 47.75, A6 20.38.)

## Done right (seen in code)
- TESS S/N scale measured from the data itself, by speed (stack.py:77-91), with reversed and shifted searches as controls.
- Times: spacecraft time restored from barycentre-corrected TESS times; TDB and light time in the fits.
- A1: centroid errors from 240 planted copies; two separate codes; star motion and colour shift by the air in the fit; plate-model doubt added; chi2/dof 0.8; full covariance to predictions.
- linker link.py: a TESS line counts as 4 numbers, not as many points.
- A13 ZTF: windows predicted from earlier windows, with shifted bundles run the same way.
- known-desk converts to Han's frame and date before comparing.

## Not read or not checked
Astra's zip and code; A2, A4-A8, A10, A12 follow-up code; Pan-STARRS and CFHT old-night positions of A1 (the "six older nights agree" claim); ZTF matched-filter code (tools/b/ztf_stack.py); PRF code (prf.py); no images opened; no web check of how surveys weight several frames per night. N4's frame value uses a low-precision observer place (reproduces the linker's a 62.16).
