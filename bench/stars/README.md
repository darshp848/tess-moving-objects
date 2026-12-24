# Part 4: star removal

Written 24 December 2026 by an AI session; no astronomer has checked it. Rules: `BENCH-RULES.md`, section 4. All numbers, object by object: `results.json`.

## What was compared
Every method got the same images, with and without the same planted fakes, and gave back images without stars. One piece of code (`common.py`, `evaluate.py`) then did the rest for all: weights, filter, S/N.

| Name | What it is |
|---|---|
| ours | `search/clean.py` of branch `speed` (commit `6223d608`), slow mode, unchanged: median, 9 day splines and 16 principal components per 128 px block |
| tessreduce | TESSreduce 2.0.0 (R. Ridden-Harper and others, MIT): background, alignment, subtraction of a reference image, background again |
| tessreduce_orbitref | the same with its option `orbit_ref`: the median image of each orbit is taken off at the end |
| tglc | TGLC 0.8.1 (Te Han and others, MIT): all Gaia DR3 stars with one effective star shape per 150 px tile, fitted to every image |
| tglc_detrend | the same, then the trend removal that TGLC uses for its calibrated light curves (biweight, 1 day) |
| scene | `tools/scene.py` of branch `tools-1`: Gaia stars with the TESS star shape, fit `g2`. Written in this project, **not an outside program** |

**Extra tests, not part of the comparison set in the rules:** `tglc+ours`, `tessreduce+ours`, `scene+ours`: the first program, then our cleaning on its output.

Fields: Sector 10 camera 1 chip 4 (`s0010_1_4`, ordinary) and Sector 13 camera 1 chip 3 (`s0013_1_3`, crowded).

## Result

**s0010_1_4**, x 256 to 768, y 1024 to 1536, 59 fakes

| Method | Noise, e/s | Light left | Median S/N | V 20 | 21 | 22 | 22.5 | Median S/N over ours (95%) | Median of single ratios (95%, n) | Known objects, S/N |
|---|---|---|---|---|---|---|---|---|---|---|
| ours | 0.49 | 0.44 | 17.8 | 36.8 | 18.0 | 6.4 | 3.9 | 1 | 1 | 7.6, -1.0, 1.3 |
| tessreduce | 0.97 | 0.88 | 6.0 | 16.0 | 7.2 | 2.6 | 1.0 | 0.34 (0.29 to 0.47) | 0.42 (0.39 to 0.44, 54) | 2.4, -1.7, 1.3 |
| tglc | 0.74 | 0.94 | 6.7 | 16.9 | 7.4 | 2.6 | 1.3 | 0.38 (0.33 to 0.51) | 0.42 (0.39 to 0.45, 54) | 3.0, -0.5, 0.3 |
| tessreduce_orbitref | 0.75 | 0.85 | 8.7 | 21.9 | 9.4 | 3.6 | 2.0 | 0.49 (0.42 to 0.67) | 0.53 (0.46 to 0.58, 54) | 3.7, -0.9, 1.6 |
| tglc_detrend | 0.48 | 0.17 | 5.8 | 11.5 | 7.0 | 2.4 | 2.1 | 0.33 (0.26 to 0.52) | 0.38 (0.34 to 0.52, 54) | 4.0, -0.8, 0.1 |
| scene | 0.87 | 0.95 | 6.2 | 14.5 | 6.8 | 3.2 | 2.0 | 0.35 (0.31 to 0.51) | 0.44 (0.38 to 0.47, 54) | 2.3, -1.1, 2.1 |
| scene+ours | 0.49 | 0.47 | 18.9 | 38.1 | 19.5 | 6.6 | 4.1 | 1.06 (0.91 to 1.14) | 1.04 (1.01 to 1.07, 54) | 8.1, -1.6, 1.3 |
| tglc+ours | 0.47 | 0.46 | 18.9 | 38.4 | 19.3 | 7.4 | 4.8 | 1.07 (1.03 to 1.27) | 1.10 (1.06 to 1.14, 54) | 8.0, -0.2, 0.7 |
| tessreduce+ours | 0.47 | 0.41 | 16.6 | 36.3 | 19.6 | 6.3 | 3.9 | 0.93 (0.82 to 1.22) | 1.02 (0.97 to 1.05, 54) | 7.1, -1.2, 0.9 |

Known objects, in this order: 2015 BL518 (V 22.2), 2026 FL37 (V 22.45), 2026 DO69 (V 22.47).

**s0013_1_3**, x 1408 to 1920, y 256 to 768, 51 fakes

| Method | Noise, e/s | Light left | Median S/N | V 20 | 21 | 22 | 22.5 | Median S/N over ours (95%) | Median of single ratios (95%, n) | Known objects, S/N |
|---|---|---|---|---|---|---|---|---|---|---|
| ours | 0.96 | 0.44 | 5.6 | 20.4 | 7.7 | 3.6 | 2.0 | 1 | 1 | -1.8, -0.8, -0.1, 1.5 |
| tglc | 2.79 | 0.93 | 2.2 | 6.5 | 2.2 | 1.0 | 0.7 | 0.39 (0.22 to 0.57) | 0.28 (0.20 to 0.32, 29) | -0.2, -1.0, 0.2, -1.6 |
| tglc+ours | 0.90 | 0.42 | 5.2 | 21.8 | 8.4 | 3.4 | 2.3 | 0.93 (0.80 to 1.29) | 1.07 (1.00 to 1.11, 29) | -1.8, -0.3, 1.0, 1.4 |

Known objects, in this order: 2025 NU191 (V 21.77), 2025 MY348 (V 22.06), 2025 MT394 (V 22.17), 2025 NX189 (V 22.4).

Noise: scatter over time of a typical pixel after the star-shaped filter, in e/s. Light left: cleaned with fakes minus cleaned without, projected on the true place and shape, over what was put in. S/N: along the true track, divided by the scatter of 400 random moves of the same track. A ratio above 1 means better than ours. The two ratios treat the same objects in two ways: ratio of the medians (the one in our rules), and median of each object's own ratio (objects that ours sees at S/N 4 or more).

## How to read it
- TESSreduce and TGLC keep far more of the light of a slow object than we do (about 0.9 against 0.44). But they leave slow changes of the star images in the pixels: over days these add up along a track. So the S/N along the track is lower.
- Neither program was made for this. TESSreduce is for sudden events, TGLC for light curves of stars.
- Our cleaning loses about half of the light of a slow object; at 1 to 2.5 px a day about two thirds (ordinary field).

## Extra test: TGLC first, then our cleaning
**This was not in the rules.** It was picked out of three combinations after their numbers in the ordinary field were seen.
- Ordinary field: median S/N 7% higher (3 to 27%). Crowded field: 7% lower, with a wide range (20% lower to 29% higher). The rule asks for not more than 5% lower there, so **the rule is not met on these fakes**. The other view, the median of single ratios, gives 10% (6 to 14) and 7% (0 to 11) higher.
- New fakes: see "Fresh fakes" below.
- `star_model.py` holds it in a form that the search can call: `remove_stars(X, x, y, tmag, strap)` takes the 3 h means of one block with 11 px of margin and the star places, and gives the block back without stars. It needs only numpy and scipy. TGLC's MIT notice is in the file. `test_star_model.py` takes under a minute; on a real block the result equals the package's to 0.0005 e/s (99.9% of the pixels tested).
- Processor time, measured on a busy machine, one core: 42 s per block (5,700 stars) and 57 s (139,000 stars). For a whole chip of 256 blocks this is about 3 and 4 core hours. No idle core was available. Our cleaning takes under 1 s per block.
Fresh fakes: running, not finished.

## Settings
**All:** 3 h bins, the same bins as our slow search; blocks of 128 px; region fixed before results from a timing test and by the number of known objects and fakes in it (known objects first).

**TGLC** (`run_tglc.py`): defaults of its full-image path: tile 150 px, star shape 11 px, oversampling 2, `power` 1.4, `edge_compression` 1e-4, saturation limit 80,000 e/s with 1 px around it, its strap map, all Gaia DR3 stars of the TAP service, moved to the date with its own function.
- Tiles are centred on our blocks. The package steps by 146 px.
- The TIC list is not loaded; it only gives names.
- The equations are the package's. We solve them in a faster way; the model images differ from its own solver by at most 1e-4 e/s in the four fits compared.
- `tglc_detrend`: the package divides by the star's flux first. A pixel without a star has none, so the trend is subtracted only.

**TESSreduce** (`run_tessreduce.py`): its class with a cube given directly, then `reduce()` with defaults: `align`, `diff`, `sourcehunt` on, `sep_core` alignment, reference = stack of the images within 2 days of the reference image.
- Switched off: light curve, flux calibration, plots, and `center_mask` (we have no target in the middle).
- Reference image: the direct input wants an index. We apply its own rule (among the 5% of lowest sky) to the sky level that was taken off before.
- Star list for masks: Gaia DR3 from a file in its offline form. Strap columns and star shape are given the true chip place.
- Ordinary field: tiles of 288 px. Crowded field: tiles of 160 px, because of memory (3.4 GB at 288 px). The package's default is 90.
- Four slow inner steps were replaced by faster ones with the same result to rounding (`fast_inpaint.py`: triangulation, inpainting, nanmedian, alignment sum).
- Its options `kernel_match` and `corr_correction` and the other two alignment methods were **not tried**.

**scene:** functions unchanged. The shift of the star list was found from the blocks of the region, not from the whole strip.

## Changes to the input
- Both outside programs expect raw images every 30 minutes. They got 3 h means, with the smooth sky (32 px cells) already taken off, plus the one reference frame added back. Not tested: raw cadence.
- The planted fakes were made with the same star shape model that our filter uses. This is the same for all methods.

## The weights
`common.py` derives weights from each method's residual alone, with the steps and constants of our own search code. As a check: our search's own weights give nearly the same median S/N for our cleaning (`ours_native_weights` in `results.json`). These steps were written for our residuals. This may favour ours; it was not tested with another weighting.

## Self-subtraction
TESSreduce's reference is a stack of about 4 days, so a slow object is partly in it. This is inside "light left" and S/N. Its `orbit_ref` option takes more of the light but removes more star residue.
TESSreduce masks moving sources with `moving_mask` if one gives the tracks. A blind search has none, so it was not used.
