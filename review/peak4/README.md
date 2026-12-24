# Peak 4: second independent review (session R, subagent)

24 December 2026, 12:23 to about 14:30 UTC. Private. Nothing was sent or submitted to anyone. No account or login was used.
All code here is my own (`eph.py`, `lib.py`, `dl.py`, `extract.py`, `analyse.py`, ...). I read their scripts but did not import them.
Rules and their times are in `rules.txt`. Downloads are in `/home/user/work-r/peak4/` (not in the repository).

## Answer first

I tried to break the claim and could not. The source is real, it moves on the claimed orbit, and it is not a fixed sky source or subtraction residue.

- An orbit that I fitted myself to ZTF images **before 1 April 2021 only, with no TESS term and no prior**, predicts the 550 later images (April 2021 to October 2026). Stacked at the exact predicted places, with nothing fitted: **S/N 26.0** (expected 24.8 from their magnitudes). 196 rigidly shifted tracks reach 3.1; 300 scrambled stacks reach 2.5.
- The same sky one year earlier and one year later is empty: S/N -0.2 and +0.4, where a source like this would give 37 and 33.
- My ZTF-only orbit falls on the TESS peaks through my own TESS geometry: 0.15 pixel from the Sector 19 peak at its time, 0.35 and 0.5 pixel from the Sector 59 and 73 places.
- No timing or light-time mistake in the peak 4 code path. Two real but harmless flaws in their text and test design are listed under "Mistakes".
- There are still **no single-night positions**. No ZTF night can reach S/N 5 (best expected 3.5). The Pan-STARRS1 test is in section 7.

Verdict in the repository's words is at the end.

## What I used

| | |
|---|---|
| Ephemeris | `eph.py`: barycentric n-body, Sun and 8 planet systems (DE440s positions), DOP853, light time once, astrometric places, Palomar from the image header values. Agrees with their printed places to 0.05" (`t_eph.py`). Sun-only instead of all planets changes the 2024 place by 0.14"; no light time at all by 3.6" |
| Image list | `getlist.py`: IRSA, the place every 6 days from March 2018 to December 2026. 1,398 g and r difference images hold the place and pass infobits < 2^25 and listed depth >= 19.5. About 4% of their images are not in my list (place near a chip edge within my 3-day window) |
| Per image | `dl.py`: 660" cutout, matched filter with the image's own difference PSF, one noise value, S/N map set to unit scatter |
| Used | 1,134 images on 522 nights (585 before April 2021, 549 or 550 after). Dropped: place masked or off the chip, noise check, failed subtraction |
| Time | header: `OBSJD` = `UTC-OBS`, shutter opens 0.5 s later and closes 30.0 s after that. I use OBSJD + 0.5 s + 15 s. Their `zm.py` line 8 uses start + half the exposure: right to 0.5 s (0.0005") |

Two changes to my cuts were made after the first look at the early images (not the held-out ones); both are written in `rules.txt` with the reason: seven failed subtractions carried 96% of the weight, and a small positive sky level in every image added up to +6 in the stack. Both were fixed without using the target place.

On their final orbit my stack of all 1,134 images gives **S/N 37.8** at the exact place, with the map maximum at offset 0.0", 0.0" (theirs: 29.1 with 497 images). Brightness: r 22.25 +- 0.03, g 22.93 +- 0.06 (ZTF zero points, no colour term). That agrees with their 22.33 and 22.93, not with the first review's 22.61 and 23.19. The first review used a Gaussian filter; I used the real PSF. V is about 22.6.

## 1. Own stack, zero freedom (`fit_early.py`, `extract.py`, `analyse.py`, `result_T1_heldout_on_early_orbit.json`)

**The early-only orbit is not stored in the repository.** Only the final orbit is in `peak4_orbit.json`; the early fit was in a scratch folder that is gone. So I fitted my own: six corrections to the state, maximising the stack S/N of the 585 images before 2021-04-01. No TESS term, no prior. One million random points in a box of +-6" (rms image shift) in each of six directions, then refinement of the 40 best. The script reads only the early images.

| Early-only fit | |
|---|---|
| S/N on the early images | 26.4 (their final orbit on the same images: 26.25) |
| Distance from their final orbit | under 0.1" rms in each direction on the early images; 0.4" to 0.8" in 2024 to 2026 |
| Elements | a 39.1908, e 0.1033, i 16.802, node 335.627, peri 122.94 (theirs: 39.1917, 0.1033, 16.802, 335.624, 122.95) |
| Same six-number fit at an empty place moving with the object (60" E, 45" N) | best S/N 5.05 (`fit_freedom_control.json`). So the freedom is worth about 5, as the first review found |

Held-out images, exact predicted place, nothing fitted. A = S/N at the exact place. Controls: 196 tracks shifted along and across the motion by 30" to 300"; 300 scrambled stacks (each image read at the offset that belongs to another image).

| Set | Images | Expected | A | Map maximum (E, N) | Rigid controls: mean, sd, max | Scrambled: max |
|---|---|---|---|---|---|---|
| all held out | 550 | 24.8 | **26.0** | 27.1 at -0.25", -0.25" | +0.07, 0.98, 3.1 | 2.5 |
| g | 185 | 11.4 | 10.4 | -0.25", -0.25" | +0.07, 0.99, 2.4 | 3.3 |
| r | 365 | 22.0 | 23.9 | -0.25", -0.25" | +0.05, 0.96, 2.5 | 2.5 |
| odd images | 275 | 17.3 | 18.9 | -0.50", -0.25" | -0.04, 0.98, 2.2 | 2.6 |
| even images | 275 | 17.8 | 17.9 | -0.25", -0.25" | +0.14, 0.93, 3.1 | 2.7 |
| season 2021-22 | 95 | 9.3 | 10.2 | 0.00", -0.50" | -0.03, 1.06, 2.1 | 3.2 |
| season 2022-23 | 161 | 13.8 | 15.2 | -0.25", -0.25" | +0.13, 0.98, 2.4 | 3.4 |
| season 2023-24 | 111 | 11.2 | 12.3 | -0.25", -0.25" | +0.05, 0.98, 2.8 | 2.7 |
| season 2024-25 | 89 | 10.4 | 11.6 | -0.25", -0.25" | +0.06, 1.06, 2.7 | 2.9 |
| season 2025-26 | 78 | 9.3 | 7.0 (9.0 at -0.75", -0.25") | -0.75", -0.25" | -0.12, 0.92, 2.0 | 2.8 |
| season 2026-27 | 12 | 3.5 | 4.0 | -0.50", 0.00" | +0.10, 0.90, 3.3 | 5.0 |

(Four images of April to June 2021 give 1.0, expected 1.4.) No control reaches A in any set but the last two small ones. The rule in `rules.txt` is passed: A >= 5, above every control, maximum 0.35" from the exact place. The formal prediction error from the fit grows to 1.3" in 2022 and 5" in 2025 (`prederr.json`); the real offset is much smaller, so the formal error is too large, not too small. Picture: `maps_T1_heldout_on_early_orbit.png`.

What follows: the later images were predicted by an orbit that never saw them or any TESS data after 2019. The season 2025-26 and 2026-27 images were not in any fit of theirs either.

## 2. Fixed sky source or residue?

(a) Who carries the sum (held-out set; `result_T1_...json`, key `shares`):
- Without the 28 images (5%) with the largest contribution: S/N 22.5, expected 25.1 for the remaining weight (0.90; the rule asked for 0.8).
- 262 nights. The strongest night carries 2.5% of the signal with 1.6% of the weight. Highest single image S/N 4.5; 87% of the images are positive. Fluxes scatter about the stack flux with chi-square 0.94 per image.
- 32 field-chip-quadrant combinations. The largest carries 17.4% of the signal with 15.2% of the weight; the shares of signal follow the shares of weight.

(b) Same sky, other time (`result_T2b_same_sky_other_year.json`). Each image taken 365.25 days before a date is read at the object's place of that date (same sky, the object is 1.5 deg away). 1,095 such images: **S/N -0.24**; a source of this brightness fixed on the sky there would give 36.9. One year after: 978 images, **S/N +0.40**, where 33.3 would be expected. No season above 1.9. Pass.

What follows: nothing stays on the sky along the track. The adviser's worry (a shared subtraction leftover that survives an odd/even split) is answered by (b) and by the rigid and scrambled controls: a leftover tied to stars would also show at the same sky a year apart and at shifted tracks.

## 3. Motion inside a season (`t3_blocks.py`, `t3_blocks_ex_final_all.json`)

Every season with enough weight, three time blocks of equal weight, on their final orbit. Centroid of the stack peak against the orbit.

- 24 blocks, 23 with S/N >= 5 (5.3 to 10.5). Offsets: rms 0.35" east, 0.21" north; mean along the track +0.08", across -0.06". The motion in the blocks is 32" to 79" per day, so a rate wrong by one part in a thousand would show.
- My errors (width / S/N) are about 25% too small: chi-square 1.55 per number. Largest offset: 2024 block 1, 1.18" east (4 of my sigma, S/N 5.8).
- On the early-only orbit, season 2022-23 (two years after the last fitted image): along-track offsets -0.26", +0.02", +0.22" (drift +0.48 +- 0.22" in 148 days). The middle block is 0.64" across the track, 3.5 of my sigma. By the letter of my rule (all within 3 sigma) that block fails; with errors widened by the measured 25% it is 2.8 sigma. I report it as it is.
- Shape: stack width sigma 1.44" to 1.47". A point source filtered with the real PSFs gives 1.51" to 1.58" (`t5_psf.py`, 79 images). The Gaussian guess from the listed seeing gives 1.23", which is why the first review found the stack "a little wide". It is not wide.

## 4. Timing, light time, WCS

Sizes for this orbit (`t4_timing.json`). The apparent motion is 3.6"/h near opposition.

| Mistake | What it would do | In the peak 4 path? |
|---|---|---|
| BTJD used as the time at the spacecraft | BARYCORR is 448 to 485 s in the three sectors (headers, `t4_tess.json`). Shift 0.45" to 0.47" = 0.022 TESS pixel, nearly the same all sector long | **No** in the orbit path: `search/orbit.py` line 66 and `search/joint.py` line 20 subtract the light-travel term (barycentric TESS position from Horizons, direction of the tile). **Yes** in the blind search geometry, `search/geom.py` lines 16-31 and `search/stack.py` line 20: harmless at 0.022 pixel. A fit would absorb it as a constant shift |
| Light time left out, or applied twice | 3.6" either way (the light time is 286 min) | No. Applied once: `orbit.py` lines 77-84 and 210-214. My places agree to 0.05" |
| Exposure start used as middle | ZTF: 0.015". TESS 30 min frames: 0.9" = 0.04 pixel | No. `zm.py` line 8 adds half the exposure; the cube uses (TSTART + TSTOP) / 2 (`load.py` line 60) |
| UTC and TDB mixed (69 s) | 0.07" | No. `followup.py` line 42 and `zfit.py` line 5 convert UTC to TDB |
| Geocentre instead of Palomar | 0.04" to 0.13" | No. Their site is 300 m from the header value: 1e-5" |
| TESS position at the wrong time | covered by the first row | No |
| Worker B's `tref + 56999.5 - 69.2/86400` (`tools/b/peak_check.py` line 29) | not used for peak 4 | Not in this path |

WCS: `search/load.py` lines 136-139 hold the fix of `tools/c/FINDING-WCS.md` (the SIP reference pixel moves with the 44 trimmed columns). The cube stores the header, so the fix acts whenever the cube is read. `known.trimmed_wcs` (`known.py` line 110) changes the header before the WCS is built, which is also right.

**Independent end-to-end check (`t4_tess.py`).** My all-ZTF orbit (`orbit_ztf_all.json`, no TESS information in it), the untrimmed FFI header WCS from the public bucket, TESS from Horizons, time = BTJD - BARYCORR:

| Sector | Their peak (x, y) | My orbit | Difference |
|---|---|---|---|
| 19 cam 1 CCD 4 | 71.9, 1900.3 at spacecraft BTJD 1828.6332 | 71.86, 1900.45 at that time | -0.04, +0.15 pixel (3") |
| 59 cam 1 CCD 4 | 1202.7, 1565.3 (cube mid-time not stored) | path passes 0.35 pixel away, at BTJD 2923.7 (mid-sector 2924) | 0.35 pixel |
| 73 cam 1 CCD 3 | 1917.7, 1536.9 (rounded in `jp4.py`; mid-time not stored) | path passes 0.50 pixel away, at BTJD 3299.3 (mid-sector 3300) | 0.50 pixel |

The S19 and S73 peaks were found blind before any ZTF image was read. An orbit from ZTF alone lands on them to a fraction of a TESS pixel. This also shows that the fixed WCS, the times and the TESS position are right in this path. The TESS pixels themselves were not stacked again by me: the cubes are no longer on the machine.

## 5. Chance and freedom

- **Their S/N 29** came from maximising over six orbit numbers (`zorb.py`: 6,000 random starts and a walker run), after image cuts, with a prior from TESS. As a number it has no simple chance value. The right way to read it: fitting freedom is worth about 5 (my control fit: 5.05; first review: 4.6 to 6.7), and their 636 rigid shifts reached 3.8.
- **The held-out test is the evidence.** In my version nothing is fitted on the held-out images and one statistic was named in advance (S/N at the exact place). Result 26.0. The 496 controls have mean 0.07, scatter 0.98 to 1.03 and maximum 3.1. Counted directly: p < 1/497. If the controls are Gaussian, as they look, 26 sigma has no meaningful chance value even after a trial factor of millions. The subsets (g, r, seasons, halves) are five or more separate passes at S/N 10 to 24.
- **Their held-out number (17.0)** is weaker than it reads, for two reasons that the first review also saw: it is the best value within 1.5" (their log gives 11.4 at the exact place), and the "early" fit carried a prior from the three-sector TESS chain, which includes Sector 59 (2022) and Sector 73 (2023-24). See "Mistakes". My test removes both and the result gets stronger, so the conclusion stands.
- **S59 forced sum: 5.25, 5.7 and 5.83 are three different numbers, not a typing mistake.** 5.25 (`peak4_rules.txt`, 11:34) is the best value over the allowed S19+S73 orbits, in units of the control scatter; rule written at 11:32, 0 of about 1,000 shifted copies as high (highest 3.6), so p is about 0.001. That test is fair: the controls take the maximum over the same family of tracks (`s59.py` lines 10-15). 5.7 (`STATUS.md` line 44) is the value after the three-sector fit, which was tuned on Sector 59 itself, so it is not a test value. 5.83 (`peak4.md` line 45) is the value on the ZTF orbit in the search's own units. `STATUS.md` joins 5.7 with the p value that belongs to 5.25. Sector 59 is a modest detection (about 5 sigma, flux 2 sigma below Sector 19) and the blind search did miss it. I could not redo it from pixels.

## 6. Known objects (`jpl_ident.py`, `jpl_ident.json`)

JPL small-body identification, asked on 24 December 2026 at 12:35 to 12:40 UTC, site I41, box of +-2 arcmin, asteroids and comets, two-pass: 2019-12-11 06:00, 2021-12-01 08:00, 2024-11-11 09:00, 2026-12-24 06:00 UTC. **No object in the box on any date** (2,449 to 4,521 first-pass candidates each, 0 in the second pass). This says only that JPL's file of that day holds nothing there. MPC files, isolated tracklets and SkyBoT were not searched by me; the first review covers the MPC files.

## 7. Single-night positions

**ZTF (`t7_ztf_nights.json`).** For r 22.27 the best night is expected to give S/N 3.5; no night can reach 5, and 15 of 522 nights can reach 3. Seven 7-day bins can reach 5 in expectation. So ZTF cannot give single-night positions for this object. The 23 block stacks of section 3 (S/N 5 to 10 each, 1 to 5 months long, centroids good to 0.2" to 0.4") are the nearest thing; they are sums along the orbit, not single-night positions. No rule for single nights was written before I saw nightly sums, so I claim none.

**Pan-STARRS1 warps, 2009 to 2014.** See the section "Pan-STARRS1" below (rule in `rules.txt`, written before any pixel).

**CFHT and others.** Not searched by me. Their note says CADC holds no CFHT, Subaru or Gemini image of the place.

PANSTARRS_SECTION

## Mistakes found

1. `results/followup/code/zorb.py` lines 8-10 with `peak4.md` lines 5 and 40. The fit "on images up to March 2021" uses a prior built from the three-sector TESS chain (`j4b.pkl`: Sectors 19, 59 and 73), widened about three times. Sectors 59 and 73 are from 2022 and 2023-24. So "an orbit fitted to the images up to March 2021 predicted the later ones, up to 3.8 years ahead" is not fully true: later TESS data shaped the early orbit. Effect on the conclusion: none. My fit without any TESS term passes more strongly (26.0 at the exact place).
2. `peak4.md` lines 5 and 40: "S/N 17" is the best value within 1.5" of the path, not the value at the predicted place (11.4 by their log, as the first review reports). The text should say so.
3. `STATUS.md` line 44: "S/N 5.7 ... (p < 0.002)". The p value belongs to the pre-fit value 5.25; 5.7 is after a fit that used Sector 59.
4. `search/geom.py` lines 16-31 and `search/stack.py` line 20: BTJD is passed to the TESS position as if it were the time at the spacecraft (it is up to 8.1 minutes later here). For peak 4 this is 0.022 pixel and harmless; the orbit path (`orbit.py` line 66) does it right. It matters more for nearer objects.
5. `peak4.md` line 12: a 39.19 +- 0.01 is given as formal. My all-ZTF fit gives 39.188, the early-only fit 39.191. Consistent. No mistake, but the json `formal_sigma` (0.003) is smaller than the text.
6. First review, section 2 and T5: "a little wide" (21%) and "fluxes 0.82 of theirs". Both come from its Gaussian filter. With the real PSF the width is that of a point source and r is 22.25. Not a mistake in the claim.
7. Mine, found and fixed: with bilinear reading my first fit stopped exactly on the grid node that sits on their final orbit (the stamps were centred there). That was a leak. I changed to cubic splines; the fit then stops 0.04" to 0.08" away. Written in `fit_early.py`.

## What was not checked

- TESS pixels: no cube was on the machine. S/N 9.6, 8.2 and 5.8 in the three sectors are not reproduced, only the geometry.
- MPC orbit files, isolated tracklets, SkyBoT, MPEC texts: not searched by me.
- i-band ZTF images; ZTF images whose place is within about 3' of a chip edge at some dates (4% of their list).
- Whether the object is in the 3:2 resonance.
- Relativity and bodies other than the Sun and eight planets in my ephemeris (well below 0.01").
- ZTF colour terms and phase effects; the magnitudes are on ZTF zero points.
- CFHT, Subaru, DECam archives.
- I did not write a rule before looking at nightly ZTF sums, so no nightly value is evidence.

VERDICT_SECTION
