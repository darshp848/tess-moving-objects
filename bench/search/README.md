# Search: our program against KBMOD and two TESS programs

*24 December 2026. Made by an AI session; no astronomer has checked it. Two chips with planted objects. Nothing here is a discovery. A second AI session tried to show that the comparison is unfair (`bench/review/search.md`); its points are taken over, and its numbers were run again here with our own code (`verdict.py`).*

## Result in short
- **As the programs stand, our list holds more planted objects than KBMOD's at the same number of reversed (false) signals.**
- **The lead comes from the noise step, not from the grid search.** We divide each S/N by the noise that random tracks of the same speed show in the same 256 px tile. If KBMOD's list is divided by our factor, it finds as many as ours: 88 against 88 in the ordinary field, 40 against 37 in the crowded one.
- **Verdict by the rule for "better"** (10 points or more, 95% range above zero):

| Compared with ours | Ordinary field | Crowded field |
|---|---|---|
| KBMOD with its default filter (sigma-G on) | ours better | ours better |
| KBMOD with sigma-G switched off, its better setting here | **no difference shown** (+6.1, under 10) | ours better by the letter (+14.4), but mostly because of one corner; without it +6.1, **no difference shown** |
| KBMOD, sigma-G off, ranked with our noise factor | **no difference shown** (0.0) | **no difference shown** (-1.7) |

- Taking the factor out of our final ranking alone costs us only 4 faint objects in the ordinary field and 8 in the crowded one, because the factor has already steered our search and its floor by then. So the clean test is the other way round: KBMOD's list with the factor put in.
- So: keep the noise factor. It is no evidence that KBMOD's search is weaker.
- Nothing in KBMOD was found that would improve ours. Its sigma-G filter did not help when added to our list, also not in the field held out for that test.

## Main table
Planted objects found, of 60 each at V 20, 21, 22 and 22.5. "Faint" is V 21 to 22.5 together, of 180. The limit of each program is set where n = 2 reversed signals are left in the region (chosen before the results). The range is ours minus that row, in percentage points of the faint ones, 95%.

**Ordinary field, Sector 10 camera 1 chip 4**

| Program | Limit | V 20 | 21 | 22 | 22.5 | Faint | Ours minus this |
|---|---|---|---|---|---|---|---|
| ours | 5.80 | 58 | 56 | 29 | 3 | **88** | |
| KBMOD, sigma-G off | 5.83 | 60 | 54 | 23 | 0 | **77** | +6.1 (1.1 to 11.5) |
| KBMOD, default | 6.33 | 60 | 51 | 18 | 0 | **69** | +10.6 (4.6 to 14.9) |
| KBMOD, sigma-G off, with our noise factor | 6.53 | 60 | 55 | 32 | 1 | **88** | 0.0 (-4.4 to 5.7) |
| ours, ranked without the noise factor | 5.02 | 58 | 55 | 28 | 1 | 84 | +2.2 (0.0 to 5.7) |

**Crowded field, Sector 13 camera 1 chip 3**

| Program | Limit | V 20 | 21 | 22 | 22.5 | Faint | Ours minus this |
|---|---|---|---|---|---|---|---|
| ours | 6.10 | 59 | 37 | 0 | 0 | **37** | |
| KBMOD, sigma-G off | 10.77 | 55 | 11 | 0 | 0 | **11** | +14.4 (1.2 to 21.0) |
| KBMOD, default | 11.54 | 52 | 5 | 0 | 0 | **5** | +17.8 (7.4 to 23.2) |
| KBMOD, sigma-G off, with our noise factor | 6.49 | 60 | 40 | 0 | 0 | **40** | -1.7 (-4.7 to 2.3) |
| ours, ranked without the noise factor | 8.09 | 58 | 29 | 0 | 0 | 29 | +4.4 (0.0 to 18.6) |

**One corner of the crowded field sets KBMOD's limit.** Chip x 896 to 1152, y 128 to 384 (one 256 px square) holds most of its strongest reversed signals. A user would mask such a place. Without that square, of 164 faint objects at n = 2: ours 35, KBMOD without sigma-G 25 (+6.1, 0.0 to 9.7), default 15, with our noise factor 39 (-2.4, -5.7 to 2.5).

**At other n (faint objects, of 180):**

| n | Ordinary: ours / KBMOD off / default / off with factor | Crowded: the same |
|---|---|---|
| 0 | 86 / 77 / 69 / 84 | 35 / 0 / 0 / 34 |
| 1 | 88 / 77 / 69 / 85 | 37 / 3 / 0 / 39 |
| 2 | 88 / 77 / 69 / 88 | 37 / 11 / 5 / 40 |
| 5 | 88 / 77 / 73 / 91 | 37 / 13 / 7 / 42 |

Larger n are not shown. Our list stops at a floor and holds only 11 and 13 reversed signals in these regions, so for n of 10 or 20 the counts would not be equal. For the same reason our own count hardly grows above n = 1.

**How the ranges are made.** 5,000 draws of the 16 squares of 256 px. The planted objects and the reversed signals of a drawn square come along, and each limit is set anew. Two fields, 16 squares each: the ranges are rough.

**The rule also looks at V 22 alone.** Ordinary field, KBMOD without sigma-G: ours +10.0 points (0.0 to 21.6). The range touches zero, so the rule is just not met. With our noise factor: -5.0 (-16.0 to 8.3). In the crowded field nobody finds an object of V 22 at n = 2.

**Extra KBMOD runs, n = 2, faint objects**

| Run | Ordinary | Crowded |
|---|---|---|
| default, straight lines on images not corrected for the Earth's motion | 65 (ours +12.8, 5.8 to 21.3) | 4 (ours +18.3, 7.6 to 23.7) |
| default, speed step 0.07 in place of 0.10 px/day | 72 (ours +8.9, 3.9 to 14.2) | not run |
| sigma-G off, speed step 0.07 | 74 (ours +7.8, 2.5 to 11.9; at V 22 +15.0, 5.7 to 25.0) | not run |
| default, simple difference images | 5 (ours +46.1, 39.0 to 54.2) | not run (disk space) |

KBMOD holds a few more with the correction for the Earth's motion (69 against 65) and with the finer step (72 against 69, twice the cost). These small steps were not tested for chance. With sigma-G off the finer step brings nothing (74 against 77).

**The "no difference shown" against KBMOD without sigma-G is a close call.** With the finer step the rule would be met at V 22 (+15.0). We keep the verdict on the setting that is better for KBMOD.

The last row tests the star removal, not the search. The simple images are the 3 hour mean minus the median of each pixel over the sector, with the pixel's own scatter as error and bright stars masked. Star residue gives reversed signals up to likelihood 24. Difference images made with care (matched star shapes, as in KBMOD's papers) were not tried.

## S/N of the same objects
Raw S/N (before any noise factor) over the S/N summed along the true path, medians of the objects found, V 20 / 21: ours 1.00 / 1.01 (ordinary), 1.01 / 1.04 (crowded). KBMOD without sigma-G 0.91 / 0.93 and 0.95 / 0.97. KBMOD default 0.90 / 0.90 and 0.94 / 0.95. KBMOD rounds to whole pixels and to the speed grid; we refine between them. At V 22 the medians are drawn up by the choice of the lucky ones, so they are not given here.

## Known objects in the regions (n = 2)
- Ordinary, 7 on the list: ours holds 5 (2011 GM27, 2015 BL518, 2015 GO50, 2010 EQ65, 2026 DO69), KBMOD without sigma-G 3, default 2. Not found by any: 2026 ER137, 2026 FL37. They are too few for a comparison.
- Crowded, 6 on the list, V 21.8 to 22.4: none found by any program.
- Known objects are from the list of all Minor Planet Center orbits and JPL, made today.

## Cost of the search step, same region, same cleaned images, forward plus reversed
| | CPU seconds | Memory |
|---|---|---|
| ours, ordinary / crowded | 13 / 16 | 1.2 to 1.3 GB in each of 4 processes, much of it the shared image file |
| KBMOD, its own processor loop (from the rate below) | about 9,000 to 10,000 | 4.8 to 5.0 GB |
| KBMOD with `kbcore.c` in place of that loop | about 230 to 260 | 5.6 GB at most |

- KBMOD's own loop took 0.92 to 0.96 CPU seconds per speed and 512 x 512 px on a busy machine (tests of 106 and 109 speeds). The region needs about 1,170 speeds, 4 tiles, 2 directions; the product is an estimate, not a run.
- KBMOD is written for graphics cards. We have none. This row says nothing about its speed there.
- Not in the table: star removal, the same for both (56 to 75 CPU seconds for the whole chip), and resampling of the images for KBMOD (1 to 2 minutes a direction).
- Three agents shared 4 cores, so wall times mean little and CPU times may be too long by up to a factor of about 2.

## Set-up
**Data** (`prep.py`). Regions of 1,024 x 1,024 px on the 128 px grid, the window with most catalogued objects (V up to 22.5, 1 to 6 px/day), from the catalogue only: Sector 10, x 256 to 1280, y 896 to 1920; Sector 13, x 896 to 1920, y 128 to 1152. Fakes: functions of `search/inject.py`, seeds 101 and 102, V exactly 20, 21, 22, 22.5, random forward orbits at 20 to 160 au, put in before star removal.

**Same for both.** Star removal by our `search/clean.py`, 3 hour bins. Forward search on the cube with fakes, reversed search on the cube without fakes, so that planted light cannot make false signals. Found means a listed signal within 3 px and 0.35 px/day at mid-sector. Signals are joined over tiles and distances by the rule of our list (6 px at two or more of nine times).

**Ours.** Branch `speed`, `TESS_FAST=1`, slow range, unchanged, whole chip, final list after cuts, cut to the region.

**KBMOD** commit `127d0ab`, built without a graphics card (`build_kb.sh`; the empty folders of pybind11 and Eigen were filled with pybind11 3.1.0 from PyPI and Eigen at the commit KBMOD names). Its own tests: 421 passed, 46 skipped (`test_regression_test.py` was not run). Choices:

| Choice | Value | Why |
|---|---|---|
| psi and phi | our filtered sum and its variance, handed over with a 1 x 1 star shape | the same data as our search sees; KBMOD would make the same from residual, variance and star shape |
| motion of the Earth | images resampled for guessed distances from TESS, 47.5 and 23.3 au (ordinary), 41.3 and 21.6 au (crowded) | the idea of KBMOD's `reprojection.rst`. Its own function places the observer on the Earth, so ours uses the place of TESS. Two distances keep the bend of a path right to about 0.5 px over 20 to 160 au |
| resampling | after the star filter; Lanczos for psi, linear for phi | loses less than resampling raw TESS pixels |
| speeds | square grid of 0.1 px/day over all bound forward orbits of 0.8 to 6.4 px/day | same range and step as ours; at the ends of the sector a step is 1.3 px |
| time zero | the good image nearest mid-sector | halves the smear at the ends |
| `num_obs` | half of the images | an example in the docs asks for more than half |
| `lh_level` | 4.5 instead of 10 | to have enough reversed signals for the limit |
| `sigmaG_lims`, `results_per_pixel`, `near_dup_thresh`, `cluster_eps` | 25 to 75, 8, 10, 20 | defaults |
| `cluster_type` | `nn_start_end` | the docs call it effective and easier to understand than the default |
| stamp filters, neural network | off | off by default; no trained model for TESS |

**`kbcore.c`** does KBMOD's grid sum with the loops in another order. It is new code. Checks: on made-up images the same 815 best tracks as KBMOD's loop; on a real tile with 106 and 109 speeds the same 51 and 35 signals after all filters, with no difference in likelihood. Everything after the sum is KBMOD's own. For this run KBMOD was compiled for this processor type; the time above is from the stock build.

## Failures on the way
1. **First KBMOD runs were wrong, by our fault.** KBMOD drops images that are more than half masked. The image we used as time zero was one of them, so the time axis slipped. Bright fakes came out with S/N 12 in place of 40. Mended before any comparison, all runs made again.
2. The first `lh_level` of 6 left no reversed signal in the ordinary field. Changed to 4.5 before any comparison, runs made again. Our own counts in the region had been seen by then, KBMOD's had not.
3. One run died when memory ran out and was repeated.
4. The README first planned n up to 20 and the usual limits (ours 7.5, KBMOD 10) as rows. Both were dropped after the review: the first is not an equal count, the second compares two different units. They are in `results.json`.
5. The runs without sigma-G and with our noise factor were added after the default result was seen. They were not planned.

## Sigma-G in our list
Written new from the paper (Smotherman et al. 2021), defaults 25 to 75 and 2 sigma. Our cuts kept, ranking by the clipped S/N: ordinary -0.6 points (-1.7 to 0.0), crowded -1.7 (-3.9 to 0.0) at n = 2. In place of our cuts: 0.0 and -1.1 (-3.3 to 1.1). No gain. Our images are already clipped at 5 sigma, so there is little left for it to remove. (Here the limits were kept fixed in the ranges.)

## The two TESS programs
- **tess-tno-shift-stack** (`4842ceb`, no license; its function was called on local files, nothing copied, no server, no network): **not suited to this test.** It works on cut-outs of 19 px and on a fixed range of speeds. In the ordinary field only 47 of 240 fakes have a speed inside that range, in the crowded one 192. Objects of several px a day leave such a cut-out within days. Of those in range its single best peak was right for 3 and 2, and none passed its own checks. With much brighter test sources on straight lines, 10 of 20 at V 17 and fewer at V 18.5 came out with about the right speed, so the files are read rightly, but the set-up is weak also for bright objects. It is not ranked against ours. 480 cut-outs per field, 59 and 73 CPU seconds.
- **tess-trans-neptune-recoveries** (`54855df`, no license): **not run.** The code in the repository stacks along a known path and tries small offsets around it. The wider search in its scripts calls a package `p9search` that is not in the repository.

## Limits of this test
- Two chips, one slow range. Planted objects share the star shape, the orbit limits and the WCS with our search. Many reached positions 10 px from another fake, which costs both programs a few.
- The variance given to KBMOD is ours, and it is off by a factor that changes over the chip and with speed. A user with a better variance would lose less. One factor per tile without the speed did not close the gap (71 faint found in the ordinary field), so the speed matters: star removal eats the noise of slow tracks too.
- Not checked: the reversed KBMOD search on the cube with fakes (planned, not run); KBMOD on a graphics card, on finer pixels, with its neural network, with masks made by hand, and the fast range.

## Files
`verdict.py` main table; `compare.py` lists and matching; `kbrun.py`, `kbcore.c`, `kbmod_config.json`, `run_kbmod.sh` KBMOD; `test_core.py` test of `kbcore.c` (seconds); `own_check.py`; `hybrid.py` KBMOD lists with parts of ours; `sigmag.py`; `losses.py`; `ours_run.py`, `ours_cost.py`; `prep.py`, `pickregion.py` data; `ts_*` the TypeScript program; `collect.py` writes `results.json`. Large files stayed in `/opt/b`.
