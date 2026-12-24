# Independent check of s17 and p4 in Pan-STARRS1 one-night stacks

Written 24 December 2026, 15:12 UTC. Own code in this folder. No project tool was used.
The rules are in `rules.txt`. They were written at 14:23 UTC before any stack. Six later changes are dated there with reasons.
The other measurement (`../s17_ps1_night_positions.json`, `../p4_ps1_night_positions.json`) and RULES.txt after 13:31 were opened at 14:57 UTC, after `results.json` was on disk.

## Short answer

- **s17: the claim holds.** 10 of 27 nights pass my rule alone (S/N 5.0 to 11.3). No night fails. 17 nights give no decision (6 have no good pixels, the others are too shallow, masked, or next to a star).
- **p4: the claim holds for 3 nights, not for 5.** 3 of 31 listed nights pass (2010-11-07 g S/N 5.1, 2011-10-23 r S/N 5.0, 2013-11-28 g+r S/N 6.3). Two nights that the other measurement uses do not pass here: 56292 (S/N 4.65) and 56293 (S/N 5.3, but one warp carries it). No night fails. 28 give no decision (13 have no good pixels at the place).
- Two of the three p4 passes sit at the limit (5.1 and 5.0). They pass with a false-alarm fraction of 1/387 and 1/708 in shifted places.
- I could not break either object. The tests that could have broken them came out in their favour: deep stacks show no fixed source at the places, the stack along the motion beats the sky-fixed stack, and the nights that do not pass still show positive signal at the predicted place.
- One night is not a confirmation of anything. These are peaks in one-night stacks at places predicted by an orbit.

## Method in brief

- Input: 152 listed warp cut-outs. 6 are the same exposure cut from a second skycell and were dropped. 1 has no mask file on disk and was dropped.
- Pixels: no BSOFTEN key in the cut-outs. Star magnitudes follow Gaia G with slopes of -0.17 to +0.05 mag per mag; the sign follows the filter colour. So the cut-outs are linear.
- Per warp: background in 50 px boxes, seeing from up to 60 stars, Gaussian matched filter with mask weights, noise from the scatter of the filtered image itself.
- Per night: each warp is read at the predicted place for its own time plus an offset. Weights are expected flux over variance.
- Rule: S/N >= 5, inside the 95% ellipse plus 0.3" (tested in the Gaia frame), star-like width, no single-pixel event, warps agree, not more than 1 mag too bright, and a fixed-star veto.
- Fixed-star veto: the deep PS1 stack in a filter not observed that night, read by HTTP range requests, at the sky place of the peak for the time of each warp. Veto if it holds 30% or more of the night flux.
- Control: 387 to 3751 shifted places per night with the same cuts and the same veto.
- Injections: 43 to 198 copies per night, put into the images before filtering, at sub-pixel places. They give the offset error and the depth.
- Gaia tie: 17 to 60 Gaia DR3 stars per warp, moved to the epoch with proper motion.

## What I looked for and what I found

1. **Fixed sources.** At all 13 passing places the other-filter deep stack holds between -0.37 and +0.06 of the night flux. The same-filter deep stack holds -0.02 to 0.38, close to the share the object itself puts in (its exposures over all inputs, 0.04 to 0.20). The one high value is s17 55822 in g (0.38 found, 0.06 expected, stack S/N 2.3); in r the same night gives 0.08. A fixed source would give about 1.
2. **Other nights at the same sky place.** Only two places are covered by cut-outs of another night. p4 55857 place on night 55859 (g): 0.39 +- 0.25 of the predicted flux. p4 56293 place on night 56292 (i): 0.19 +- 0.21. Both are consistent with nothing there. The first one is weak (1.6 sigma above zero, 2.4 below one).
3. **Motion.** On nights with a long track the sky-fixed stack is much weaker than the stack along the predicted motion. s17 55424 (13.5" track): 9.3 along the motion, at most 5.7 fixed. s17 55822 (5.1"): 11.3 against 5.0. p4 56624 (16.6"): 6.3 against 2.1. This is the test a star or a galaxy cannot pass.
4. **Nights that do not pass.** S/N read at the predicted place itself, with no search, summed over the nights that do not pass: p4 12.8 (14 nights, all positive, largest single night 5.3); s17 7.5 (10 nights, 9 positive). Among shifted places with no bright source in any night, 0 of 615 (p4) and 0 of 817 (s17) reach these sums; the largest are 5.9 and 4.2. The scatter of that control is 1.2, not 1.0, so my S/N scale may be up to 20% high in crowded fields.
5. **Brightness.** The passing nights read 0.07 mag brighter to 0.43 mag fainter than predicted, median about 0.2 mag fainter, in all four filters. A Gaussian filter loses the wings of the star image, so part of this is my flux scale. The zero point was checked against Gaia G only to about 0.3 mag.
6. **Width.** All passing peaks have 0.83 to 1.22 times the star width.

## p4, the weak nights one by one

- **55507 (g, pass, S/N 5.1).** Four warps listed, two are fully masked at the place (CONV.BAD). The two left give 3.6 and 3.6. Nearest bad pixel 23" away. No spike, ghost or streak bits within 10". Nearest fixed source 13.8" (i 20.5). Offset +0.43" E, 0.00" N. Control 1 of 387. Rests on two warps of one visit pair.
- **55857 (r, pass, S/N 5.02).** Two warps, 3.1 and 4.0. A star of i 14.9 lies 12.0" away. No spike or ghost mask bits within 10" and the nearest bad pixel is 14" away, so I see no sign of a spike or wing. Control 1 of 708. Right at the limit: a change of half a percent in the noise estimate changes the verdict.
- **56292 (i, no decision, S/N 4.65).** The other measurement has 5.1 and uses it. Two warps. A fixed source of z 19.4 lies 7.0" away. Expected S/N for the predicted magnitude is 4.8, so a pass here needs help from noise.
- **56293 (g+r, no decision).** S/N 5.3 at +0.08" E, +0.14" N (WCS frame), but the four warps give 2.4, 0.5, 1.1 and 5.3. The last r warp (56293_29991, seeing 1.07") carries the night: without it the S/N is 2.3, below my limit of 2.5. The two r warps differ by 2.4 sigma (1.16 +- 0.22 and 0.31 +- 0.27 of the predicted flux). The surroundings are clean. The other measurement has 5.5 and uses it.
- **56624 (g+r, pass, S/N 6.3).** Eight warps listed, two masked. The six left give 1.5 to 3.7 each. S/N without the strongest warp 5.1. Clean surroundings. Control 0 of 1540. This is the firm p4 night.
- **55500 (r, no decision).** A fixed star (i 18.4) lies 0.5" from the peak in the ellipse. Both measurements agree.
- No p4 night rests on a single warp. No passing p4 night has a spike, ghost or streak bit within 10". The crowded field shows in the controls: up to 18 control places per night hold a source that passes R1 to R5 and R7, and the fixed-star veto leaves 0 to 2 of them.

## s17, notes on single nights

- **56468 (z, pass, S/N 6.1) is a single warp.** A GHOST mask region starts 3.7" from the peak (9% of the pixels within 5" are masked). One warp cannot show a repeat. Weaker than the other passes.
- **55376 (z, pass, S/N 5.3).** Chip edge 4" away. Two faint fixed sources at 2.9" and 4.0" (i 22.2 and 21.8). My N offset is -0.40" with a semi-axis of 0.55", so it is inside but not by much. The other measurement has S/N 6.0 and a position 0.15" W and 0.23" N of mine (1.1 and 1.6 sigma).
- **55839 (i, pass, S/N 5.02).** Right at the limit. The other measurement has 5.4.
- **55764 (z, no decision, S/N 4.58).** The other measurement has 5.0 and uses it. Expected S/N 5.1. A threshold case.
- **55523 (z, no decision).** A star of i 13.9 lies 4.9" away; its wing fills the ellipse. The other measurement rejects it on width. Agreed.
- **55827 (g g r).** My first rule called this "fail". That was wrong: the r warp is masked at the place and the expected S/N there is 4.2. Now "no decision". Both verdicts are in `results.json`.

## Tables

Positions are for the mid time of the reference exposure of the night (UTC from the input list). The stack follows the predicted motion, so the place holds for that time if the predicted rate is right. Errors are the scatter of injected copies plus the Gaia tie (floor 0.02").

### s17: verdict per night

| night (MJD) | filters, warps used/listed | expected S/N | S/N found | verdict | dE, dN (") | false alarms | note |
|---|---|---|---|---|---|---|---|
| 55376 | zz, 2/2 | 6.33 | 5.3 | pass | +0.06±0.10, -0.40±0.11 | 0/2130 | width 1.07 x star; 0.19 mag fainter than predicted; static/night flux -0.02 |
| 55424 | grrrggg, 7/7 | 11.55 | 9.3 | pass | +0.04±0.12, +0.14±0.14 | 0/2297 | width 0.92 x star; 0.23 mag fainter than predicted; static/night flux -0.00 |
| 55429 | iiii, 4/4 | 10.58 | 9.1 | pass | -0.23±0.16, -0.13±0.13 | 0/1326 | width 1.18 x star; 0.17 mag fainter than predicted; static/night flux 0.00 |
| 55447 | gggrrrr, 0/7 | - | - | no decision | - | - | no good pixels at the place |
| 55455 | ii, 2/2 | 8.32 | 6.9 | pass | -0.09±0.15, -0.01±0.12 | 0/1576 | width 0.91 x star; 0.21 mag fainter than predicted; static/night flux -0.37 |
| 55523 | zz, 2/2 | 5.6 | max 9.4 in ellipse | no decision | - | 0/1305 | no peak passes; night too shallow or partly masked (injection recovery 68%, ellipse covered 100%); wing of a star of i 13.9 at 4.9" |
| 55764 | zz, 2/2 | 5.15 | max 4.6 in ellipse | no decision | - | 0/2014 | no peak passes; night too shallow or partly masked (injection recovery 39%, ellipse covered 100%) |
| 55812 | i, 1/1 | 4.45 | max 4.7 in ellipse | no decision | - | 1/1417 | no peak passes; night too shallow or partly masked (injection recovery 12%, ellipse covered 100%) |
| 55822 | ggrr, 4/4 | 15.3 | 11.3 | pass | -0.04±0.06, -0.06±0.07 | 0/2959 | width 0.94 x star; 0.33 mag fainter than predicted; static/night flux -0.03 |
| 55827 | ggr, 3/3 | 4.24 | max 2.5 in ellipse | no decision | - | 0/2586 | no peak passes; injections recovered 87% elsewhere in the cut, but at the place the expected S/N is 4.2 and only 17% of the ellipse has all warps |
| 55839 | ii, 2/2 | 6.05 | 5.0 | pass | -0.06±0.21, +0.01±0.22 | 0/1955 | width 0.96 x star; 0.20 mag fainter than predicted; static/night flux 0.06 |
| 55902 | zz, 2/2 | 3.11 | max 0.6 in ellipse | no decision | - | 0/1883 | no peak passes; night too shallow or partly masked (injection recovery 3%, ellipse covered 100%) |
| 56149 | zz, 2/2 | 4.91 | max 2.3 in ellipse | no decision | - | 0/2681 | no peak passes; night too shallow or partly masked (injection recovery 36%, ellipse covered 100%) |
| 56192 | r, 0/1 | - | - | no decision | - | - | no good pixels at the place |
| 56204 | i, 0/1 | - | - | no decision | - | - | no good pixels at the place |
| 56207 | gg, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 56233 | r, 1/1 | 5.3 | max 4.0 in ellipse | no decision | - | 0/3067 | no peak passes; night too shallow or partly masked (injection recovery 58%, ellipse covered 100%) |
| 56261 | rr, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 56468 | z, 1/1 | 5.72 | 6.1 | pass | +0.14±0.13, -0.14±0.13 | 0/2866 | width 1.00 x star; 0.07 mag brighter than predicted; static/night flux 0.02; SINGLE WARP |
| 56532 | i, 0/1 | - | - | no decision | - | - | no good pixels at the place |
| 56535 | gg, 2/2 | 4.41 | max 2.6 in ellipse | no decision | - | 0/3452 | no peak passes; night too shallow or partly masked (injection recovery 24%, ellipse covered 100%) |
| 56544 | gggg, 4/4 | 5.35 | max 4.3 in ellipse | no decision | - | 0/2718 | no peak passes; night too shallow or partly masked (injection recovery 46%, ellipse covered 100%) |
| 56558 | rr, 2/2 | 10.09 | 9.2 | pass | +0.13±0.07, -0.06±0.07 | 0/2172 | width 1.00 x star; 0.10 mag fainter than predicted; static/night flux -0.06 |
| 56563 | gggg, 4/4 | 2.02 | max 3.8 in ellipse | no decision | - | 0/3447 | no peak passes; night too shallow or partly masked (injection recovery 0%, ellipse covered 100%) |
| 56571 | rr, 2/2 | 6.74 | 6.0 | pass | -0.13±0.19, +0.08±0.17 | 0/2681 | width 0.88 x star; 0.13 mag fainter than predicted; static/night flux -0.02 |
| 56589 | iii, 3/3 | 9.75 | 6.5 | pass | +0.23±0.13, -0.01±0.15 | 0/3751 | width 1.09 x star; 0.43 mag fainter than predicted; static/night flux -0.01; 2 of 3 warps at the peak, one masked |
| 56640 | z, 1/1 | 2.46 | max 2.1 in ellipse | no decision | - | 0/2415 | no peak passes; night too shallow or partly masked (injection recovery 1%, ellipse covered 100%) |

### s17: positions of passing nights (Gaia DR3 frame at epoch, ICRS)

| mid UTC of reference exposure | RA (deg) | Dec (deg) | err E (") | err N (") | S/N | Gaia stars | same-filter deep stack: found / expected for a mover / night flux |
|---|---|---|---|---|---|---|---|
| 2010-06-29T11:11:54.836 | 335.554833 | +25.818594 | 0.10 | 0.11 | 5.3 | 60 | z 0.15 / 0.08 / 0.84 |
| 2010-08-16T12:31:55.484 | 334.280071 | +25.994974 | 0.12 | 0.14 | 9.3 | 27 | g 0.08 / 0.20 / 0.81; r 0.12 / 0.13 / 0.81 |
| 2010-08-21T08:52:21.870 | 334.108198 | +25.945831 | 0.16 | 0.13 | 9.1 | 47 | i 0.08 / 0.16 / 0.86 |
| 2010-09-16T06:04:51.326 | 333.207730 | +25.494013 | 0.15 | 0.12 | 6.9 | 59 | i 0.07 / 0.07 / 0.83 |
| 2011-09-18T06:39:39.982 | 338.005550 | +25.607598 | 0.06 | 0.07 | 11.3 | 53 | g 0.38 / 0.06 / 0.74; r 0.08 / 0.06 / 0.74 |
| 2011-10-05T07:14:54.701 | 337.498790 | +25.180092 | 0.21 | 0.22 | 5.0 | 17 | i -0.02 / 0.05 / 0.83 |
| 2013-06-25T13:08:13.030 | 349.479862 | +25.547890 | 0.13 | 0.13 | 6.1 | 38 | z 0.09 / 0.04 / 1.07 |
| 2013-09-23T07:28:17.079 | 347.327569 | +25.344329 | 0.07 | 0.07 | 9.2 | 28 | r 0.14 / 0.10 / 0.91 |
| 2013-10-06T06:08:30.858 | 346.918688 | +25.035848 | 0.19 | 0.17 | 6.0 | 39 | r 0.10 / 0.09 / 0.88 |
| 2013-10-24T05:25:54.924 | 346.467917 | +24.545934 | 0.13 | 0.15 | 6.5 | 35 | i 0.02 / 0.04 / 0.67 |

### p4: verdict per night

| night (MJD) | filters, warps used/listed | expected S/N | S/N found | verdict | dE, dN (") | false alarms | note |
|---|---|---|---|---|---|---|---|
| 55451 | z, 0/1 | - | - | no decision | - | - | no good pixels at the place |
| 55452 | z, 0/1 | - | - | no decision | - | - | no good pixels at the place |
| 55455 | zz, 2/2 | 5.2 | max 4.9 in ellipse | no decision | - | 0/528 | no peak passes; night too shallow or partly masked (injection recovery 49%, ellipse covered 82%) |
| 55500 | rrrr, 4/4 | 5.92 | max 86.7 in ellipse | no decision | - | 2/450 | no peak passes; night too shallow or partly masked (injection recovery 69%, ellipse covered 100%) ; peaks >=5 in area fail: SN 86.7 R5/R7 |
| 55507 | gggg, 4/4 | 4.82 | 5.1 | pass | +0.43±0.16, +0.00±0.15 | 1/387 | width 1.22 x star; 0.06 mag brighter than predicted; static/night flux -0.07; 2 of 4 warps at the peak, two masked |
| 55516 | ii, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 55595 | zz, 2/2 | 4.08 | max 3.6 in ellipse | no decision | - | 1/436 | no peak passes; night too shallow or partly masked (injection recovery 14%, ellipse covered 100%) |
| 55791 | zz, 2/2 | 3.75 | max 3.4 in ellipse | no decision | - | 0/674 | no peak passes; night too shallow or partly masked (injection recovery 9%, ellipse covered 100%) |
| 55843 | zzzz, 0/4 | - | - | no decision | - | - | no good pixels at the place |
| 55853 | ii, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 55857 | rr, 2/2 | 6.21 | 5.0 | pass | +0.26±0.16, +0.06±0.20 | 1/708 | width 0.83 x star; 0.23 mag fainter than predicted; static/night flux 0.05 |
| 55859 | gg, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 55863 | gg, 2/2 | 2.0 | max 2.9 in ellipse | no decision | - | 0/688 | no peak passes; night too shallow or partly masked (injection recovery 3%, ellipse covered 53%) |
| 55955 | zzzz, 4/4 | 3.97 | max 2.6 in ellipse | no decision | - | 0/644 | no peak passes; night too shallow or partly masked (injection recovery 15%, ellipse covered 99%) |
| 56200 | zzzz, 4/4 | 2.79 | max 3.3 in ellipse | no decision | - | 0/1071 | no peak passes; night too shallow or partly masked (injection recovery 2%, ellipse covered 100%) |
| 56243 | gg, 2/2 | 2.22 | max 2.2 in ellipse | no decision | - | 0/1031 | no peak passes; night too shallow or partly masked (injection recovery 0%, ellipse covered 100%) |
| 56290 | rr, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 56291 | ii, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 56292 | ii, 2/2 | 4.78 | max 4.7 in ellipse | no decision | - | 0/738 | no peak passes; night too shallow or partly masked (injection recovery 32%, ellipse covered 100%) |
| 56293 | ggrr, 4/8 | 6.57 | max 5.3 in ellipse | no decision | - | 0/965 | no peak passes; night too shallow or partly masked (injection recovery 70%, ellipse covered 100%) ; peaks >=5 in area fail: SN 5.3 R5 |
| 56302 | gg, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 56582 | rr, 2/2 | 3.56 | max 3.8 in ellipse | no decision | - | 1/1571 | no peak passes; night too shallow or partly masked (injection recovery 9%, ellipse covered 100%) |
| 56618 | z, 1/1 | 3.97 | max 3.5 in ellipse | no decision | - | 1/1029 | no peak passes; night too shallow or partly masked (injection recovery 14%, ellipse covered 100%) |
| 56623 | gg, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 56624 | rggrrggr, 8/8 | 7.55 | 6.3 | pass | +0.35±0.17, -0.24±0.19 | 0/1540 | width 0.83 x star; 0.20 mag fainter than predicted; static/night flux -0.00; 6 of 8 warps at the peak, two masked |
| 56633 | iir, 0/3 | - | - | no decision | - | - | no good pixels at the place |
| 56638 | ii, 0/2 | - | - | no decision | - | - | no good pixels at the place |
| 56663 | rr, 2/2 | 3.7 | max 3.5 in ellipse | no decision | - | 0/1239 | no peak passes; night too shallow or partly masked (injection recovery 9%, ellipse covered 100%) |
| 56937 | zz, 2/2 | 3.42 | max 3.6 in ellipse | no decision | - | 0/2565 | no peak passes; night too shallow or partly masked (injection recovery 3%, ellipse covered 100%) |
| 56994 | iii, 3/3 | 4.34 | max 4.1 in ellipse | no decision | - | 0/2232 | no peak passes; night too shallow or partly masked (injection recovery 47%, ellipse covered 100%) |
| 57004 | rrrr, 0/4 | - | - | no decision | - | - | no good pixels at the place |

### p4: positions of passing nights (Gaia DR3 frame at epoch, ICRS)

| mid UTC of reference exposure | RA (deg) | Dec (deg) | err E (") | err N (") | S/N | Gaia stars | same-filter deep stack: found / expected for a mover / night flux |
|---|---|---|---|---|---|---|---|
| 2010-11-07T13:04:40.092 | 56.658750 | +37.562263 | 0.16 | 0.15 | 5.1 | 38 | g 0.03 / 0.10 / 1.05 |
| 2011-10-23T14:07:07.551 | 59.280347 | +37.989954 | 0.16 | 0.20 | 5.0 | 50 | r 0.10 / 0.05 / 0.81 |
| 2013-11-28T12:11:57.676 | 62.797349 | +38.638278 | 0.17 | 0.19 | 6.3 | 44 | g 0.24 / 0.10 / 0.83; r 0.15 / 0.13 / 0.83 |

### Comparison with the other measurement (theirs minus mine)

Offsets from the predicted place of the input list were recomputed by me from both sets of RA, Dec. Sigma = their "sig" and my error added in quadrature.

| object night | their S/N, use | my S/N, verdict | their dE,dN (") | my dE,dN (") | diff E,N (") | diff E,N (sigma) |
|---|---|---|---|---|---|---|
| s17 55376 | 6.0, True | 5.3, pass | -0.10, -0.17 | +0.06, -0.40 | -0.15, +0.23 | -1.1, +1.6 |
| s17 55424 | 9.0, True | 9.3, pass | +0.04, +0.04 | +0.04, +0.14 | -0.01, -0.10 | -0.1, -0.6 |
| s17 55429 | 9.2, True | 9.1, pass | -0.17, -0.06 | -0.23, -0.13 | +0.06, +0.07 | +0.3, +0.5 |
| s17 55455 | 7.0, True | 6.9, pass | -0.16, -0.05 | -0.09, -0.01 | -0.07, -0.03 | -0.4, -0.2 |
| s17 55523 | 5.6, False | max 9.44, no decision | -0.48, +0.14 | - | - | - |
| s17 55764 | 5.0, True | max 4.58, no decision | +0.26, +0.36 | - | - | - |
| s17 55822 | 12.3, True | 11.3, pass | -0.04, -0.05 | -0.04, -0.06 | -0.00, +0.01 | -0.0, +0.1 |
| s17 55839 | 5.4, True | 5.0, pass | -0.01, +0.05 | -0.06, +0.00 | +0.06, +0.05 | +0.2, +0.2 |
| s17 56468 | 6.1, True | 6.1, pass | +0.14, -0.08 | +0.14, -0.14 | +0.00, +0.06 | +0.0, +0.4 |
| s17 56558 | 9.1, True | 9.2, pass | +0.10, -0.04 | +0.13, -0.06 | -0.03, +0.02 | -0.3, +0.2 |
| s17 56571 | 6.6, True | 6.0, pass | +0.01, +0.14 | -0.13, +0.08 | +0.14, +0.05 | +0.6, +0.2 |
| s17 56589 | 6.5, True | 6.5, pass | +0.01, -0.05 | +0.23, -0.01 | -0.22, -0.04 | -1.4, -0.2 |
| p4 55500 | 91.2, False | max 86.69, no decision | +1.54, -0.10 | - | - | - |
| p4 55507 | 5.1, True | 5.1, pass | +0.38, -0.23 | +0.43, -0.00 | -0.05, -0.23 | -0.3, -1.3 |
| p4 55857 | 5.1, True | 5.0, pass | +0.26, +0.01 | +0.26, +0.06 | -0.01, -0.05 | -0.0, -0.2 |
| p4 56292 | 5.1, True | max 4.65, no decision | +0.02, -0.21 | - | - | - |
| p4 56293 | 5.5, True | max 5.28, no decision | +0.07, -0.02 | - | - | - |
| p4 56624 | 6.2, True | 6.3, pass | +0.22, -0.09 | +0.35, -0.24 | -0.13, +0.15 | -0.7, +0.7 |

13 nights measured by both: mean difference -0.032" E, +0.014" N; scatter 0.093" E, 0.108" N; rms in sigma 0.59 E, 0.66 N; largest 1.6 sigma.

s17, nights that do not pass (10, star-blended night 55523 left out): S/N read at the predicted place itself, no search, summed with weights = expected S/N: 7.5. Expected for the predicted magnitude: 13.6. Nights with a positive value: 9 of 10.

s17, all nights with data (20, star-blended night 55523 left out): S/N read at the predicted place itself, no search, summed with weights = expected S/N: 23.5. Expected for the predicted magnitude: 32.9. Nights with a positive value: 19 of 20.

p4, nights that do not pass (14, star-blended night 55500 left out): S/N read at the predicted place itself, no search, summed with weights = expected S/N: 12.8. Expected for the predicted magnitude: 15.1. Nights with a positive value: 14 of 14.

p4, all nights with data (17, star-blended night 55500 left out): S/N read at the predicted place itself, no search, summed with weights = expected S/N: 15.9. Expected for the predicted magnitude: 18.6. Nights with a positive value: 17 of 17.

## Nights where the verdicts differ

| night | theirs | mine | why |
|---|---|---|---|
| s17 55764 z | pass, S/N 5.0 | no decision, 4.58 | My S/N is lower by 0.4. Expected S/N is 5.1. Threshold case. |
| p4 56292 i | pass, S/N 5.1 | no decision, 4.65 | My S/N is lower by 0.45. Expected S/N is 4.8. Threshold case. |
| p4 56293 g+r | pass, S/N 5.5 | no decision, 5.3 | One warp carries the night (my rule R5). |

All other nights agree, including the two rejected ones (s17 55523, p4 55500). On the 13 nights that pass in both, my S/N is on average 3% lower than theirs (ratio 0.88 to 1.04). I did not find the cause. Their S/N is in units of the scatter of shifted places; mine is from the scatter of each filtered warp.

## Mistakes found

In the other measurement or its inputs:
1. The input list for this check holds 6 exposures twice (p4 55843 and 56293, skycells 2097.045 and 2097.055). Their own image lists for 56293 use one skycell only, so their stacks are not affected. Anyone who stacks the list as given counts those exposures twice.
2. One mask file of the list is missing on disk (p4 56293, 2097.045, g, 56293_27402).
3. p4 56293 is used as a pass although it rests on one warp. Their rule has no test for that. I count this as a weakness of the rule, not an arithmetic error.
4. Two nights (s17 55764 at 5.0, p4 56292 at 5.1) pass by less than the difference between two honest noise estimates. They should be marked as threshold cases if they go into an orbit fit.
5. The dE, dN in `s17_ps1_night_positions.json` differ from (their RA, Dec minus the predicted place of the input list) by up to 0.25". So the s17 file and the input list use different predictions. The RA, Dec themselves agree with mine.
6. No error found in their positions. They agree with mine to 0.09" E and 0.11" N (scatter), mean difference -0.03" E and +0.01" N, rms 0.6 to 0.7 sigma, largest 1.6 sigma. Their star tie is right: without my Gaia tie my positions would sit 0.10" W and 0.16" N of theirs.

In my own measurement (all fixed, all dated in `rules.txt`):
1. The ellipse test first used offsets in the warp WCS frame. The warp WCS read with astropy sits about 0.15" W and 0.17" N of Gaia DR3 on every night. It is now tested in the Gaia frame. No verdict changed.
2. The first "fail" rule used injections that did not stand for the target place (s17 55827).
3. The first width fit used too large a box (found on the test night s17 55376, after its target peak was seen).
4. Three file-list bugs made the Gaia tie and the veto script stop early; found and rerun. One Gaia tie (s17 56468) was missing until 15:06 UTC.
5. The nights were run three times as the code changed. The final run is one code version for all nights.

## What I did not check

- Known objects. No check of the places against known asteroids or other moving objects (SkyBoT refuses this machine). A main-belt asteroid would move faster than these tracks, but that was not tested with a catalogue.
- Whether the orbits that made the input places really used no Pan-STARRS data. The p4 covariance matches the RULES.txt entry of 13:31 (ZTF-only orbit, covariance widened 3 times). The offsets are small against that covariance (0.4" against 1.3" to 3"), which fits a widened covariance. For s17 I did not trace the input.
- Other nights at the same sky place beyond the cut-outs on disk. No extra warps were downloaded. The deep stacks stand in for them.
- y band, and deep stacks in more than two filters per place.
- The zero points beyond a 0.3 mag comparison with Gaia G. No colour terms. Magnitudes here are relative to the predicted ones.
- The star image is taken as a round Gaussian. No trailing within an exposure (under 0.1").
- The veto can miss a very red or very blue fixed source, because the static filter differs from the night filter. The same-filter stack was read as well and shows nothing, but it holds the object's own exposures.
- Time stamps: I used `jd_mid_utc` of the input list as given. I did not check it against TAI or the shutter times.
- The cause of the 3% S/N difference between the two measurements, which decides the two threshold nights.
- Diffraction spikes and ghosts were checked through the mask bits only, not by eye. No figure was made.
- Nothing was committed or pushed. No file outside this folder was changed.

## Files

- `rules.txt` rules and dated changes. `results.json` all nights, all peaks in the ellipse, verdicts, positions.
- Code: `lib.py`, `night.py`, `static.py`, `gaia.py`, `verdict.py`, `compare.py`, `samefilter.py`, `othernights.py`, `p4check.py`, `motion.py`, `report.py`.
- `aux/` comparison table, same-filter stack values, other-night values, mask and neighbour check, motion test, summed S/N control.
