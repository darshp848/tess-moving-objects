# Part 4: star removal

Written 24 and 25 December 2026 by an AI session; no astronomer has checked it. Rules: `BENCH-RULES.md`, section 4. All numbers, object by object: `results.json`.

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
| tessreduce | 3.59 | 0.86 | 1.7 | 5.3 | 1.5 | 0.9 | 0.9 | 0.30 (0.19 to 0.47) | 0.26 (0.16 to 0.30, 29) | 0.0, 1.1, -0.6, 0.6 |
| tglc | 2.79 | 0.93 | 2.2 | 6.5 | 2.2 | 1.0 | 0.7 | 0.39 (0.22 to 0.57) | 0.28 (0.20 to 0.32, 29) | -0.2, -1.0, 0.2, -1.6 |
| tessreduce_orbitref | 2.08 | 0.83 | 2.4 | 9.3 | 2.5 | 1.2 | 0.9 | 0.42 (0.29 to 0.60) | 0.42 (0.36 to 0.47, 29) | -2.1, 0.2, -0.8, 0.2 |
| tglc_detrend | 0.91 | 0.13 | 2.5 | 6.5 | 3.5 | 1.9 | 1.1 | 0.44 (0.33 to 0.71) | 0.38 (0.32 to 0.64, 29) | -0.6, 1.8, 0.4, -0.2 |
| tglc+ours | 0.90 | 0.42 | 5.2 | 21.8 | 8.4 | 3.4 | 2.3 | 0.93 (0.80 to 1.29) | 1.07 (1.00 to 1.11, 29) | -1.8, -0.3, 1.0, 1.4 |
| tessreduce+ours | 0.87 | 0.38 | 5.2 | 20.6 | 8.2 | 4.4 | 2.4 | 0.92 (0.81 to 1.28) | 1.03 (0.99 to 1.14, 29) | -1.7, -0.8, 0.7, 0.5 |

Known objects, in this order: 2025 NU191 (V 21.77), 2025 MY348 (V 22.06), 2025 MT394 (V 22.17), 2025 NX189 (V 22.4).

Noise: scatter over time of a typical pixel after the star-shaped filter, in e/s. Light left: cleaned with fakes minus cleaned without, projected on the true place and shape, over what was put in. S/N: along the true track, divided by the scatter of 400 random moves of the same track. A ratio above 1 means better than ours. The two ratios treat the same objects in two ways: ratio of the medians (the one in our rules), and median of each object's own ratio (objects that ours sees at S/N 4 or more).

## How to read it
- **By the rule, no outside program on its own is better than ours.** On our binned input TESSreduce and TGLC give less than half of our S/N for slow objects in both fields. That means "not suited alone for this use", not "worse at star removal": TESSreduce is for sudden events, TGLC for light curves of stars.
- Both keep far more of the light of a slow object (about 0.9 against 0.44). But noise that many pixels share stays in, and it adds up along a track. Taking slow trends off each pixel does not mend that (tested in the review, `bench/review/stars.md`).
- Our loss of light depends on speed. Light left in the ordinary field: 0.35 at 1 to 2.5 px a day, 0.56 at 2.5 to 4, 0.65 at 4 to 6. A brightness taken from our cleaned images needs this correction.
- `tglc_detrend` uses a 1 day window made for star light curves. A slow object stays about a day on a pixel, so the filter removes it. The line shows a use the program was not made for.

## Extra test: TGLC first, then our cleaning
**This was not in the rules.** It was picked out of three combinations after their numbers in the ordinary field were seen.
- To test the pick, a second set of fakes was made (same rule, seeds 201 ordinary and 202 crowded) and only these two methods were run on it (`new_fakes.py`, `pooled.py`, numbers under `extra_fresh_fakes` in `results.json`). Values above 1 (or above 0 for the difference) are in favour of TGLC first. In brackets: 95% range.

| Field | Fakes | n | ratio of medians | median single ratio (ours 4 or more) | median single difference | sum over sum |
|---|---|---|---|---|---|---|
| ordinary | first | 59 | 1.07 (1.03 to 1.27) | 1.10 (1.06 to 1.14) | 1.40 (0.96 to 1.85) | 1.09 (1.05 to 1.12) |
| ordinary | fresh | 64 | 1.08 (0.98 to 1.26) | 1.10 (1.05 to 1.13) | 1.11 (0.62 to 1.75) | 1.11 (1.08 to 1.14) |
| ordinary | both | 123 | 1.14 (0.98 to 1.27) | 1.10 (1.06 to 1.12) | 1.18 (0.97 to 1.59) | 1.10 (1.07 to 1.12) |
| crowded | first | 51 | 0.93 (0.80 to 1.29) | 1.07 (1.00 to 1.11) | 0.40 (-0.02 to 0.84) | 1.07 (1.03 to 1.11) |
| crowded | fresh | 50 | 1.00 (0.88 to 1.24) | 1.05 (0.93 to 1.13) | 0.22 (-0.23 to 0.69) | 1.05 (1.00 to 1.11) |
| crowded | both | 101 | 1.08 (0.85 to 1.24) | 1.06 (1.00 to 1.10) | 0.30 (-0.02 to 0.62) | 1.06 (1.03 to 1.10) |

- **By the measure in our rules (ratio of the medians, first column) the gain is not shown.** On the first fakes it passes in the ordinary field but is 7% lower in the crowded one, where the rule allows 5%. On the fresh fakes the range includes 1 in both fields.
- The other columns compare object by object and are less noisy. They point to a gain of about 10% in the ordinary field and about 6% in the crowded one. We did not choose them beforehand, so they are a hint, not a pass. The next section is a new test with that measure written down first.
- `star_model.py` holds it in a form that the search can call: `remove_stars(X, x, y, tmag, strap)` takes the 3 h means of one block with 11 px of margin and the star places, and gives the block back without stars. It needs only numpy and scipy. TGLC's MIT notice is in the file. `test_star_model.py` takes under a minute; on a real block the result equals the package's to 0.0005 e/s (99.9% of the pixels tested).
- Processor time, measured on a busy machine, one core: 42 s per block (5,700 stars) and 57 s (139,000 stars). For a whole chip of 256 blocks this is about 3 and 4 core hours. No idle core was available. Our cleaning takes under 1 s per block.

## New field, rule written first
The rule was committed before the field was loaded (last entry of `BENCH-RULES.md`): Sector 9 camera 1 chip 4, 512 x 512 px (x 1024 to 1536, y 1408 to 1920, chosen by the catalog only), 64 new fakes, seed 301, ours and tglc+ours only.

| Number | Result |
|---|---|
| **Median of single ratios, the deciding number** | **1.084 (95% range 1.049 to 1.120), 55 objects, 41 of them better** |
| Ratio of the medians | 1.11 (0.95 to 1.21), 64 objects |
| Median S/N at V 20, 21, 22, 22.5, ours | 43.6, 15.5, 5.6, 4.4 |
| The same, TGLC first | 46.2, 17.0, 6.3, 4.3 |
| Light left, ours and TGLC first | 0.46 and 0.45 |
| Known objects, ours, then TGLC first | (535992) 2015 BF519 (V 22.15) 10.4, 11.8; 2014 XW40 (V 22.19) 10.3, 12.1; 2015 BQ518 (V 22.21) 9.6, 11.9 |

**Passed:** the limit was 1.05 with the range above 1. By the rule this allows use in second looks at single objects. Use in the whole search needs a full run, forward and reversed. It is one ordinary field, and the gain is small. The ratio of the medians alone would not show it. The crowded field above stays open. False signals were not tested.
(`new_field.py` picks the window, `new_fakes.py` plants the fakes.)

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
- Its options `kernel_match` and `corr_correction` and the other two alignment methods were **not run**. `corr_correction` aims at noise that pixels share, so it is the option most worth a run.

**scene:** functions unchanged. The shift of the star list was found from the blocks of the region, not from the whole strip.

## Changes to the input
- Both outside programs expect raw images every 30 minutes. They got 3 h means, with the smooth sky (32 px cells) already taken off, plus the one reference frame added back. Not tested: raw cadence. TESSreduce counts some of its time windows in images, so this may matter; we cannot say which way.
- The planted fakes were made with the same star shape model that our filter uses. This is the same for all methods.

## The weights
`common.py` derives weights from each method's residual alone, with the steps and constants of our own search code. Our search's own weights give nearly the same median S/N for our cleaning (`ours_native_weights` in `results.json`). As a check, both fields were run again with plain inverse variance weights: no clipping, no floors, no rule for slow pixels (`WEIGHTS=plain`, numbers under `check_plain_weights`). Median of single ratios, ordinary and crowded field: tessreduce 0.34 and 0.25, tglc 0.38 and 0.24, tglc+ours 1.08 and 1.08. So the shared weights do not favour ours.

## Self-subtraction
TESSreduce's reference is a stack of about 4 days, so a slow object is partly in it. This is inside "light left" and S/N. Its `orbit_ref` option takes more of the light but removes more star residue.
TESSreduce masks moving sources with `moving_mask` if one gives the tracks. A blind search has none, so it was not used.

## Faults and limits
- **One of the four TESSreduce tiles in the ordinary field is misaligned** (x 256 to 512, y 1280 to 1536): the shift found by the package jumps by 0.6 px in the last 30 of 186 bins. We left it as it is. Among the 42 fakes outside that tile the ratio is 0.37 instead of 0.34, so it does not decide the result.
- TESSreduce, crowded field: the package itself warns that its star mask is too dense and that the background will be less good. It then uses its own fallback mask.
- A first TESSreduce run of one tile was killed for lack of memory and was run again from the start.
- `scene` and `scene+ours` were **not run to the end** in the crowded field (time), so they have no line there.
- The disk of the shared machine was full for a short time at 23:14 UTC. All files used here were checked for size after that.
- One quarter of the search region per field, one set of fakes per field in the main table, two chips. Ranges of the ratio of medians are wide because fakes of four brightness classes are mixed.
- Known objects in these windows are V 21.8 to 22.5. Only 2015 BL518 is seen clearly (S/N 7.6 with ours). They say little.
- S/N here is along the true track. It is not a blind search. Whether the star model changes the number of false signals was not tested.
- The noise scatter comes from the same images that hold the fakes, for all methods alike.
- A star model fitted to a star list cannot take off stars that vary, nor stars over the saturation limit.
