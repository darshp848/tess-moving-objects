# Positions in telescope images: our two codes against SExtractor + PSFEx + SCAMP

*24 December 2026, written by an AI session; no astronomer has checked it. Nothing was sent to anyone.*

## Result
**No difference shown between our two codes and the outside programs. We keep ours.** All 80 common asteroid images lie within 0.3 arcsec of JPL's place in every code. The stated errors of our codes are honest on this sample: no factor is needed here, but one of up to about 1.2 is not excluded (see the review below). **No alert was needed.**

80 asteroid images on 26 exposures and nights, one asteroid each, V 21 to 23, bands g 16, r 26, i 22, z 16. All three codes measured them. Offsets are code minus JPL Horizons, in arcsec. In brackets: 95% ranges.

| | C1 (ours) | C2 (ours) | Outside, own error | Outside, with our 0.02 floor |
|---|---|---|---|---|
| median offset east | +0.033 | +0.030 | +0.029 | same |
| median offset north | -0.007 | -0.011 | -0.009 | same |
| **scatter per axis, all** | 0.044 [0.031, 0.053] | 0.040 [0.030, 0.049] | 0.047 [0.034, 0.054] | same |
| scatter, V under 22 (46) | 0.031 | 0.030 | 0.035 | same |
| scatter, V over 22 (34) | 0.061 | 0.053 | 0.058 | same |
| scatter g / r / i / z | 0.030 / 0.018 / 0.058 / 0.064 | 0.033 / 0.021 / 0.050 / 0.063 | 0.032 / 0.030 / 0.052 / 0.068 | same |
| within 1 stated error (68.3% expected) | 71% | 71% | 67% | 74% |
| within 2 stated errors (95.4% expected) | 99% | 98% | 96% | 98% |
| factor that would give 68.3% | 0.96 [0.82, 1.04] | 0.97 [0.82, 1.04] | 1.03 [0.92, 1.16] | 0.91 |
| the same, if JPL's own error were zero | 1.17 | 1.25 | 1.39 | 1.12 |
| the same, JPL zero, V under 22 | 1.30 | 1.29 | 1.54 | 1.20 |
| measured / missed, of 86 without a blend | 81 / 5 | 82 / 4 | 82 / 4 | - |

- **Scatter, outside divided by ours:** 1.06 [0.89, 1.28] against C1, 1.16 [0.95, 1.34] against C2. Both ranges hold 1. C2 against C1: 0.92 [0.80, 1.09].
- **Honest errors:** the nominal shares lie in the binomial range (61 to 76% and 92 to 98% for 160 numbers) for all three. C1's 98.75% within 2 errors is a little above it, so its errors are slightly wide. For V under 22 the outside error without a floor is near the low edge (60%, range 59 to 77%).
- **Codes against each other:** they differ by about 0.004 (C1, C2) and 0.009 arcsec (outside, ours) in scatter, far less than the 0.04 against JPL. Most of the 0.04 is shared by all codes: noise in the same pixels, and JPL's orbits (median 1-sigma error 0.027). A difference between codes of a few 0.001 arcsec cannot be seen here.
- **On each code's own set** the numbers hardly change (`results.json`, `own_set`). So also with every catalog neighbour left out (76 images), and on the 40 images with the smallest JPL errors.

## Does ours lean to one side?
All codes lie 0.02 to 0.03 arcsec **east** of JPL (weighted mean +0.022 +- 0.005; mean over exposures +0.026 +- 0.008 for C1, +0.019 +- 0.009 outside). North is within 0.012.
- It is the same for asteroids moving east and west (+0.035 and +0.029 for C1), so it is not a clock error. As a clock error it would be 2.3 +- 1.7 s. On the first 59 images it was also the same on both sides of the meridian and in early and late years.
- The outside programs show it too, with their own star shape and star tie. So it does not come from our code. What all share is the Gaia tie, the pixels and JPL. A lean in JPL's orbits from older star catalogs is possible. **This was not tested.**
- It is under the alarm limit of 0.05 arcsec. The 0.02 floor covers most of it.

## Star tie or centroid?
| Centroid | Star tie | scatter |
|---|---|---|
| C1 | C1 | 0.044 |
| C1 | SCAMP | 0.048 |
| outside | C1 | 0.040 |
| outside | SCAMP | 0.047 |

The differences between the ties are no result: the ranges hold 1, and with other SCAMP settings the outside scatter moves from 0.95 to 1.07 times ours (review). SCAMP solved ten terms on one chip without a color term; ours solves six and a color term.

## Misses
| Image | V | C1 | C2 | outside |
|---|---|---|---|---|
| 304052, 377379 z | 21.0 | nothing | no usable pixels | nothing |
| 92701, 873158 z | 21.6 | S/N 4.6 | S/N 4.9 | nothing |
| 611430, 715540 i | 22.7 | S/N 3.9 | S/N 4.2 | measured |
| 478870, 873158 z | 22.3 | S/N 4.7 | measured | measured |
| 449423, 506286 i | 22.8 | measured | measured | S/N 4.7 |
| 474122, 454864 i | 22.8 | S/N 4.2 | S/N 4.3 | S/N just under 5 |

Forced fits with photutils were not run: detection misses no more than ours.

## Changes after the start, in order
1. 22:03 UTC, before any outside result: SPREAD_MODEL dropped (it took most of the time and is not used); PSF_SIZE from 35 to the default 25.
2. **22:07, after the first 11 images on 4 exposures were seen: a fault in our set-up of SExtractor mended.** It compares the filtered image with the noise of single unfiltered pixels. So the default DETECT_THRESH 1.5 means S/N 10 to 12 for a star here, and faint asteroids were missed. The threshold is now computed per chip so that a star of S/N 4 reaches it (about 0.6). The table above is this second run. **First run with 1.5:** 69 measured, 17 missed, scatter 0.039 (brighter objects only).
3. JPL's service for a field answered for 10 exposures and then timed out. For the others, rough places came from the cached orbit file (`select/local.py`; within about 1 arcmin of JPL on the 10). JPL Horizons gave the final place, magnitude and error for every asteroid used.
4. 22:18: cut to the first 24 exposures of the fixed list to save time. 22:20: one more added in place of an exposure without usable chips. 22:35: extended to all 36 when time was left. An interim table of 8 exposures had been seen by then. The list itself was never changed. Of the 36, 10 gave no image (no chip that the DR10 list uses, or no asteroid that passes).

## Review (`bench/review/positions.md`)
A second session looked for unfairness to the outside programs and found none that changes the outcome. What it adds:
- Within 1 stated error C1 has 62% of the places east and 80% north; the 71% is their average. The factor for our own error fits at 0.95 to 1.05, with a range of 0.75 to 1.20.
- The test is weak: the ratio of the scatters is known to about 20%, twice our margin of 10%.
- The lean to the east (0.021 +- 0.005 arcsec) is real in this sample. Clock, Gaia date, kind of place and pixel direction are not the cause. JPL's orbits may be; not proven. Brighter asteroids on the same chips would test it.
- C2 leaves out the parallax of the Gaia stars: under 0.001 arcsec here, but it should be mended.
- Two asteroids were probably dropped as blends because the catalog holds the asteroid itself. The same for all codes.
- PSFEx also had `SAMPLE_IMAFLAGMASK` set, which the list below does not name.

## Doubts
- Both of our codes were tested as they ran for A24. The other `mpc-*` codes were not.
- The true places are JPL's, with errors as large as those of the bright measurements. If JPL's errors are overstated, ours are a little too small; the table bounds this (at most 1.17 to 1.25, or 1.3 for V under 22).
- z band is the weakest: scatter 0.064 and a factor of 1.15 [0.82, 1.39] for C1 on 16 images.
- Asteroids at S/N under 5, trails, crowded fields, chip edges, blends, airmass over 1.8 and seeing over 1.35 were not tested.
- 3 images were left out because the DR10 catalog gave no source list there; 13 as blends.
- All codes were handed the place to 0.4 arcsec or better, so this says nothing about finding objects.
- The tie part of the outside error (10/number of stars) is our own choice; SCAMP gives no error per place.
- C1 and C2 treat every masked pixel as bad, code 7 included. The outside run does not. No object was lost by that here.

## Files
`results.json` (all numbers), `table.csv` (one line per image), `analyse.py`, `common_offset.py`, `run_ours.py`, `outside.py` with `conf/`, `mklist.py`, `select/` (choice of data). Images stay outside the repository. The outside programs are GPL; they are called by command line and nothing of them is copied. `outside.py` can be used as a third opinion: it takes a list of image names and rough places and gives positions with errors, in about 10 s per chip. Repeat: `outside.py list.csv WORK out2.json` with TAG=2, then with THRESH=1.5 to `out.json`; `run_ours.py list.csv WORK CODEDIR`; `analyse.py WORK CODEDIR OUT`.

---

## Set-up, written 24 December 2026, 21:58 UTC, before any asteroid image was fetched

**Ours.** The programs behind the 29 positions of A24, the largest set from the Dark Energy Camera, on branch `mpc-2`. C1 is `mpc/code/a24/m24.py` with `run.py`, which was adapted from `measA.py` and `measB.py` of `lead`. C2 is `mpc/code2/a24_measure.py`. Both run unchanged; only the input lists and the image folder are given (`run_ours.py`). Rule R3 of `run.py` (other nights) gets an empty list. The other `mpc-*` codes (A19, A27, A32, A5, A11, A13, A14) are close relatives but not the same files; they are not tested here.

**Outside.** SExtractor 2.29.0, PSFEx 3.24.2, SCAMP 2.15.0 from conda-forge, called as separate programs (`outside.py`, settings in `conf/`). What we had to choose:
- mask: all codes of the chip's mask except 7 ("seen in one exposure only"), which marks moving objects; weight = inverse variance, 0 where masked
- detection at 1.5 sigma, 5 pixels (defaults; changed later, see above), after a Gaussian filter as wide as the chip's stars; background mesh 64 (default)
- star shape on a pixel grid, second-degree change over the chip (default), 25 x 25 cells (default)
- SCAMP: Gaia DR3 as a local file, carried to the date with motion and parallax; no pattern matching, because the chips already have a sky solution good to under 1 arcsec; third-degree solution (default); centers from the star-shape fit, as for the asteroid
- place: XPSF_IMAGE, YPSF_IMAGE through the SCAMP solution
- stated error: that of the star-shape fit, and SCAMP's scatter against Gaia times sqrt(10/number of stars) (the average weight of ten free terms), added in squares

**Known test before the asteroids:** six faint Gaia stars on chip 977061-S25, which is not in the test set.

**Data, chosen by calculation only** (`ccds.py`, `pick.py`, `ident.py`, `choose.py`; random order with fixed seeds)
- Exposures from the DR10 list of the Legacy Surveys: 30 to 100 s, seeing under 1.35 arcsec, airmass under 1.8, within 6 degrees of the ecliptic, over 30 degrees from the Milky Way, 95 to 135 degrees from the Sun (where main-belt asteroids move slowly), one per night, bands g, r, i, z in turn. No exposure number that appears anywhere on `lead`, `mpc-1`, `mpc-2`, `mpc-3`.
- Asteroids from JPL's service for a field and time: numbered, V 21 to 23. At most two brighter and two fainter than 22 per exposure. JPL's 3-sigma error at most 0.15 arcsec on each axis; trail at most 0.4 of the seeing. Numbers that appear in result files of our sessions are left out.
- True place: JPL Horizons for station W84 at MJD-OBS + (exposure + 1.05 s)/2.
- At least 60 pixels from every chip edge, for all.
- Blends left out for all: a source of the DR10 catalog within 2 arcsec, unless it is more than 2.5 magnitudes fainter than the asteroid's V. The strict form (any source) is given too.

**Fair play.** Every code gets the same rough place, JPL's place rounded to 0.0001 degree, and may use a source within 1.0 arcsec of it (the radius built into C1 and C2). A place counts as measured if the code gives one with S/N of at least 5 by its own count. No code setting is changed after the asteroid results are seen, unless a fault in the set-up is found; then both runs are reported.

**Numbers.** Offsets code minus JPL, east (times cos Dec) and north. Scatter = 1.4826 times the median distance from the median, both axes taken together. Share of offsets within 1 and 2 stated errors per axis (68.3% and 95.4% expected), where the stated error includes JPL's own 1-sigma error. For C1 and C2 the stated error is the one for a report: fit or copies, star tie, and a floor of 0.02 arcsec (C1 adds it itself; for C2 we add it, as the rules of `mpc-2` say). The outside programs are given without and with the same floor. The ranges are 95% bootstrap ranges over asteroids. "Better" as in `BENCH-RULES.md`.
