# Independent check: s17 and p4 in Mt Lemmon (G96) images

Written 2026-12-24, about 17:40 UTC. Own code, own method (`METHOD.md`, written before the claimed places were measured, with the later
changes listed and dated). The first measurement's scripts and results were not read. Predicted places and expected brightness were taken
as given; whether the orbits used any of these images was not checked.

## Answer
Both claims hold. There is light at the predicted place of s17 and of p4 on the predicted nights, and none there on other nights. For s17 the motion inside the nights is seen as well; for p4 only weakly.
- s17: 19 nights labelled "right", exact place, no search: S/N 19.9 (expected 21.8), brightness 0.91 ± 0.05 of the expected one.
  2020-10-23 passes alone (S/N 6.7). 2020-11-11 has S/N 5.2 but **fails one of my own conditions**: it is fainter than expected (0.68 ± 0.13, 2.4 sigma).
- p4: 11 nights with a clean place: S/N 13.5 (expected 11.8), brightness 1.14 ± 0.08.
- One disagreement with what I was told: **the December nights do not have wrong time labels** (see below).

## Tests on known things
- Implanted sources of the expected brightness, put in before subtraction (s17: before the claimed places were measured; p4: afterwards):
  - s17 2020-10-23: 107 sources, recovered/implanted 0.982 ± 0.014, mean S/N 6.7, best place within 0.31" (rms).
  - s17 2020-10-23: 106 sources, recovered/implanted 1.001 ± 0.014, mean S/N 6.8, best place within 0.32" (rms).
  - s17 2020-11-11: 114 sources, recovered/implanted 1.004 ± 0.015, mean S/N 7.7, best place within 0.25" (rms).
  - s17 2020-11-11: 111 sources, recovered/implanted 0.986 ± 0.015, mean S/N 7.5, best place within 0.27" (rms).
  - p4 2022-11-02: 61 sources, recovered/implanted 1.017 ± 0.028, mean S/N 4.5, best place within 0.61" (rms).
  - p4 2022-11-02: 63 sources, recovered/implanted 1.003 ± 0.028, mean S/N 4.5, best place within 0.54" (rms).
  - p4 2023-02-10: 74 sources, recovered/implanted 0.955 ± 0.031, mean S/N 4.0, best place within 0.64" (rms).
  - p4 2023-02-10: 74 sources, recovered/implanted 1.078 ± 0.030, mean S/N 4.4, best place within 0.59" (rms).
- Known distant object (523652) 2011 LZ28, V 21.8, on 2020-10-23, six arcminutes from s17: S/N 9.8 at the exact SkyBoT place.
- Asteroid (873428), V 21.4, same night: S/N 14.2, 0.9" from the SkyBoT place (its place is uncertain by 0.7").
- On 2020-11-11 the brightest shifted place turned out to be the known asteroid 2009 UT94 (V 20.2), 1.6" from its SkyBoT place.
- Stars are tied to Gaia to 0.02" to 0.07" per axis; brightness scatters by 0.01 to 0.06 mag from star to star.

## s17, night by night
Conditions a to f are in `METHOD.md` (a S/N 3, b shifted places, c brightness, d other nights empty, e no single image, f no Gaia star near).

| night | S/N at the exact place | expected S/N | measured/expected brightness | best S/N in the circle, offset | shifted places as high (circle) | same place, other nights (S/N) | passes alone | label in `cssok` |
|---|---|---|---|---|---|---|---|---|
| 2020-07-31 | 5.2 | 5.3 | 0.99 ± 0.19 | 5.7, 1.0" | 0 of 818 | -0.2 | yes | right |
| 2020-08-27 | 4.2 | 5.0 | 0.83 ± 0.20 | 4.2, 0.0" | 3 of 716 | -0.2 | yes | right |
| 2020-09-19 | 5.8 | 5.0 | 1.15 ± 0.20 | 5.8, 0.4" | 0 of 829 | 0.1 | yes | right |
| 2020-09-27 | 1.3 | 4.0 | 0.33 ± 0.25 | 1.4, 0.6" | 197 of 829 | 0.2 | no (a, b, c, e) | right |
| 2020-10-07 | 4.0 | 4.8 | 0.85 ± 0.21 | 4.2, 0.5" | 1 of 713 | -0.2 | yes | right |
| 2020-10-14 | 7.4 | 6.2 | 1.20 ± 0.16 | 7.4, 0.2" | 0 of 728 | -0.1 | yes | right |
| 2020-10-23 | 6.7 | 7.0 | 0.96 ± 0.14 | 6.7, 0.0" | 0 of 817 | 0.1 | yes | right |
| 2020-11-11 | 5.2 | 7.6 | 0.68 ± 0.13 | 5.6, 0.5" | 3 of 770 | -0.3 | no (c) | right |
| 2020-11-23 | 3.3 | 3.5 | 0.95 ± 0.29 | 3.6, 0.5" | 2 of 784 | 0.2 | no (e) | right |
| 2020-12-02 | 2.5 | 1.8 | 1.43 ± 0.56 | 3.1, 0.2" | 1 of 726 | not measured | no (a, d, e, f) | wrong |
| 2020-12-11 | 2.3 | 2.4 | 0.96 ± 0.42 | 2.8, 0.9" | 12 of 724 | -0.3 | no (a, b, e) | wrong |
| 2021-01-10 | 2.9 | 2.8 | 1.07 ± 0.36 | 3.0, 0.4" | 7 of 834 | -0.8 | no (a, e) | right |
| 2021-09-07 | 4.0 | 5.3 | 0.75 ± 0.19 | 4.1, 0.4" | 1 of 779 | 0.2 | yes | right |
| 2021-09-16 | 4.9 | 4.5 | 1.08 ± 0.22 | 5.2, 0.6" | 0 of 816 | 0.2 | yes | right |
| 2021-10-08 | 4.3 | 5.5 | 0.79 ± 0.18 | 4.4, 0.2" | 0 of 806 | -0.4 | yes | right |
| 2021-10-14 | 3.6 | 3.4 | 1.04 ± 0.29 | 3.9, 0.8" | 1 of 709 | -0.4 | yes | right |
| 2021-10-16 | 0.6 | 0.7 | 0.81 ± 1.37 | 0.7, 0.4" | 219 of 823 | -0.3 | no (a, b, e) | right |
| 2021-10-27 | 3.2 | 3.3 | 0.95 ± 0.30 | 3.7, 1.0" | 0 of 642 | -0.2 | yes | right |
| 2021-11-07 | 3.1 | 4.4 | 0.70 ± 0.23 | 3.3, 0.6" | 9 of 730 | -0.1 | no (b) | right |
| 2021-12-10 | 2.2 | 3.8 | 0.59 ± 0.27 | 2.3, 0.6" | 14 of 776 | -0.7 | no (a, b, e) | wrong |
| 2022-10-17 | 5.2 | 5.8 | 0.90 ± 0.17 | 5.8, 0.9" | 4 of 835 | 0.8 | yes | right |
| 2022-10-26 | 7.4 | 6.3 | 1.18 ± 0.16 | 7.8, 0.4" | 0 of 778 | 2.2 | yes | right |
| 2022-12-26 | 2.5 | 2.7 | 0.92 ± 0.37 | 2.7, 0.8" | 33 of 786 | 1.2 | no (a, b, e) | wrong |
| 2023-12-05 | 4.8 | 4.1 | 1.16 ± 0.24 | 5.5, 0.7" | 1 of 828 | not measured | no (d) | wrong |

## p4, night by night

| night | S/N at the exact place | expected S/N | measured/expected brightness | best S/N in the circle, offset | shifted places as high (circle) | same place, other nights (S/N) | passes alone | label in `cssok` |
|---|---|---|---|---|---|---|---|---|
| 2021-11-04 | 5.5 | 3.7 | 1.50 ± 0.27 | 5.5, 0.0" | 1 of 486 | 0.1 | no (f) | right |
| 2022-10-07 | 3.1 | 3.9 | 0.80 ± 0.26 | 3.2, 0.2" | 5 of 539 | -0.0 | yes | right |
| 2022-11-02 | 5.1 | 4.5 | 1.13 ± 0.22 | 5.4, 0.6" | 0 of 508 | 0.2 | yes | right |
| 2022-11-25 | 0.7 | 2.2 | 0.30 ± 0.45 | 0.8, 1.1" | 243 of 536 | -1.3 | no (a, b, e) | right |
| 2023-02-10 | 3.9 | 4.1 | 0.94 ± 0.24 | 4.2, 0.6" | 0 of 503 | 0.2 | yes | right |
| 2023-03-04 | 2.6 | 2.1 | 1.24 ± 0.47 | 2.8, 0.4" | 8 of 386 | 0.2 | no (a, b, e) | right |
| 2023-04-08 | 0.8 | 2.8 | 0.29 ± 0.36 | 1.5, 1.2" | 124 of 436 | 3.0 | no (a, b, d, e, f) | right |
| 2023-09-22 | 3.9 | 3.4 | 1.16 ± 0.30 | 4.3, 0.8" | 1 of 559 | -0.2 | yes | right |
| 2023-10-21 | 3.2 | 3.3 | 0.97 ± 0.31 | 3.5, 1.1" | 0 of 535 | -0.0 | yes | right |
| 2023-11-22 | -12.1 | 1.6 | -7.52 ± 0.62 | -11.0, 1.2" | 634 of 634 | 1.2 | no (a, b, c, e, f) | right |
| 2024-09-30 | 4.4 | 4.4 | 1.01 ± 0.23 | 4.4, 0.2" | 1 of 668 | 0.6 | no (f) | right |
| 2024-10-13 | 5.2 | 3.4 | 1.53 ± 0.30 | 5.5, 0.8" | 0 of 638 | -1.3 | yes | right |
| 2024-10-25 | 5.8 | 4.7 | 1.23 ± 0.21 | 5.9, 0.4" | 0 of 560 | -0.0 | yes | right |
| 2024-11-12 | 5.7 | 3.4 | 1.66 ± 0.29 | 5.8, 0.5" | 0 of 667 | -0.1 | no (c) | right |
| 2025-01-01 | 1.6 | 2.5 | 0.64 ± 0.41 | 1.8, 1.0" | 51 of 405 | -0.1 | no (a, b, e, f) | right |
| 2025-01-05 | 3.7 | 3.8 | 0.97 ± 0.27 | 4.1, 0.7" | 2 of 500 | -0.2 | no (f) | right |
| 2025-02-24 | 4.2 | 3.3 | 1.28 ± 0.31 | 4.5, 0.6" | 2 of 524 | -0.7 | yes | right |

## Sums at the exact place (no search)
A shifted set takes one clean shifted place at random from each night.

| set of nights | nights | measured/expected | S/N | expected S/N | shifted sets as high | highest shifted set |
|---|---|---|---|---|---|---|
| s17 right | 19 | 0.91 ± 0.05 | 19.9 | 21.8 | 0 of 20000 | 5.6 |
| s17 right, place keeps the star rule | 19 | 0.91 ± 0.05 | 19.9 | 21.8 | 0 of 20000 | 6.5 |
| s17 right without 2020-10-23, 2020-11-11 | 17 | 0.94 ± 0.05 | 18.1 | 19.2 | 0 of 20000 | 5.8 |
| s17 right without those and 2020-10-14 | 16 | 0.91 ± 0.06 | 16.6 | 18.2 | 0 of 20000 | 5.9 |
| s17 right 2020 | 9 | 0.90 ± 0.06 | 14.8 | 16.5 | 0 of 20000 | 7.2 |
| s17 right 2021 | 8 | 0.87 ± 0.09 | 9.8 | 11.3 | 0 of 20000 | 4.1 |
| s17 right 2022 | 2 | 1.05 ± 0.12 | 9.0 | 8.6 | 13 of 20000 | 11.5 |
| s17 right plus the nights labelled wrong, star rule (decided afterwards) | 23 | 0.91 ± 0.04 | 20.8 | 22.8 | 0 of 20000 | 6.2 |
| s17 wrong time label (control) | 5 | 0.95 ± 0.14 | 6.5 | 6.9 | 30 of 20000 | 9.5 |
| p4 right | 17 | 0.98 ± 0.07 | 14.0 | 14.3 | 0 of 20000 | 4.5 |
| p4 right, place keeps the star rule | 11 | 1.14 ± 0.08 | 13.5 | 11.8 | 0 of 20000 | 4.2 |
| p4 the nine named nights | 9 | 1.11 ± 0.09 | 12.4 | 11.1 | 0 of 20000 | 3.7 |
| p4 star rule, without the two strongest nights | 10 | 1.14 ± 0.09 | 12.5 | 11.0 | 0 of 20000 | 4.3 |
| p4 right 2022 | 3 | 0.90 ± 0.16 | 5.7 | 6.3 | 0 of 20000 | 4.1 |
| p4 right 2023 | 4 | 1.04 ± 0.15 | 6.9 | 6.6 | 0 of 20000 | 4.6 |
| p4 right 2024 | 3 | 1.41 ± 0.15 | 9.5 | 6.7 | 0 of 20000 | 3.8 |
| p4 right 2025 | 1 | 1.28 ± 0.31 | 4.2 | 3.3 | 37 of 20000 | 4.5 |
| p4 right (variant v2 of the subtraction) | 16 | 0.98 ± 0.07 | 13.4 | 13.7 | 0 of 20000 | 4.3 |
| p4 right, place keeps the star rule (variant v2 of the subtraction) | 10 | 1.15 ± 0.09 | 12.8 | 11.2 | 0 of 20000 | 4.8 |
| p4 the nine named nights (variant v2 of the subtraction) | 9 | 1.14 ± 0.09 | 12.4 | 10.9 | 0 of 20000 | 4.6 |

The sum written down beforehand is "right". For p4 this includes nights with a Gaia star at the place and one failed night (2023-11-22, S/N -12: seeing
4.3", stars all around, the sky under the object is subtracted wrongly, also in the variant). The two rows with the star rule are the fair comparison,
because the shifted places obey that rule too, but I made this split after seeing the failed night. The answer is the same either way.
The shifted sets reach S/N 9 to 12 in a few cases (rows with few nights) because single shifted places hold a bright moving source (S/N 10 to 17 in one night). The one on 2020-11-11 is a known asteroid; those on 2022-10-17 and 2023-12-05 were not identified.

## Trying to break it
- **Does the light move?** Sum over 18 s17 nights with the motion inside each night multiplied by a factor. Factor 1: S/N 19.9; 0 (standing still): 18.2; -1 (reversed): 14.4.
  For p4 (17 nights): 14.2, 13.8, 12.8. Factor 1 is best in both. For p4 the preference over standing still is weak (about 3 sigma), because it moves only 0.1" to 1.3" in a night.
- **Is the place right?** The best offset of the sum on a 0.5" grid out to 6" is (0.0, 0.0) for s17 and (0.0, 0.0) for p4.
- **One image?** On the strong nights every image shows positive light (`images_ratio` in `nights.json`); leaving any one out keeps S/N above 4 on s17 2020-10-14, 10-23, 11-11.
- **A star or galaxy?** s17 on 2020-10-23 and 2020-11-11: no Gaia star within 30", no light in the reference, and the source is plain in the images before subtraction.
  s17 on 2020-10-14: a faint star not in the Gaia list used here stands about 5" north; it subtracts away and the other nights are empty.
  p4 on 2021-11-04: a star of G 17.6 at 7" leaves a residue 7" away; other nights with the same residue are empty at the place, but the brightness (1.50 ± 0.27) may be a little too high.
  s17 on 2022-10-26 (S/N 7.4): the reference holds faint light at the place, about as bright as s17, and the other nights give S/N 2.2 there. Part of the signal of that night may be left-over light.
  p4 on 2024-09-30: a star of G 20.4 at 1.7" had to be subtracted; do not use this night alone.
- **Nights that do not show it.** s17 on 2020-09-27: 0.33 ± 0.25 (2.7 sigma low). p4 on 2022-11-25 and 2023-04-08: S/N below 1, expected 2.2 and 2.8. Such misses are expected now and then; the scatter of
  the nights around one brightness is normal (chi-square 19 for 19 nights of s17, 12 for 11 clean nights of p4).
- **Known objects.** SkyBoT on seven strong nights (s17 2020-10-14, 10-23, 11-11; p4 2021-11-04, 2022-11-02, 2023-02-10, 2024-10-25): the nearest known object is 62" away
  (2009 UT94, 2020-11-11); on the other nights the nearest is 132" or more away.
- **Brightness of p4.** In the three clean nights of 2024 it is 1.41 ± 0.15 of the expected brightness, in 2022 and 2023 it is 0.90 ± 0.16 and 1.04 ± 0.15. I do not know why
  (true change of brightness, or faint stars in this crowded field).

## The December nights
I used the nights labelled "wrong" as empty controls. They are not empty: s17 has S/N 6.5 in 5 such nights (expected 6.9), 4.8 on 2023-12-05 alone.
Cause: in the image lists the text field `utc` of these nights is exactly one day off (one day early in leap years 2020 and 2024, one day late in 2021, 2022, 2023; also p4 2024-03-13).
The field `jd_mid` is right: it agrees with the time in the image header, with the date in the file name and with the sidereal time in the header.
The predicted places in the lists belong to `jd_mid`. Asteroids at their JPL Horizons places:

- s17 2023-12-05, asteroid 75674 (V 17.4), time from the header: S/N 563.4
- s17 2023-12-05, asteroid 75674 (V 17.4), date from the text field: S/N 0.1
- s17 2023-12-05, asteroid 28005 (V 17.5), time from the header: S/N 432.0
- s17 2023-12-05, asteroid 28005 (V 17.5), date from the text field: S/N -0.7
- s17 2023-12-05, asteroid 63626 (V 17.9), time from the header: S/N 313.0
- s17 2023-12-05, asteroid 63626 (V 18.0), date from the text field: S/N -1.8
- s17 2020-12-02, asteroid 26482 (V 17.7), time from the header: S/N 110.3
- s17 2020-12-02, asteroid 26482 (V 17.7), date from the text field: S/N 0.8
- s17 2020-12-11, asteroid 7037 (V 17.8), time from the header: S/N 166.9
- s17 2020-12-11, asteroid 7037 (V 17.8), date from the text field: S/N 0.0
- s17 2021-12-10, asteroid 9039 (V 17.4), time from the header: S/N 339.4
- s17 2021-12-10, asteroid 9039 (V 17.5), date from the text field: S/N 1.7
- p4 2023-12-04, asteroid 3650 (V 16.8), time from the header: S/N 656.9
- p4 2023-12-04, asteroid 3650 (V 16.8), date from the text field: S/N -1.0
- s17 2022-12-26, asteroid 57104 (V 17.8), time from the header: S/N 257.0

So the label "wrong" most likely comes from using the text date in the asteroid check. The nights called 2020-12-02, 2020-12-11, 2021-12-10, 2022-12-26, 2023-12-05 here are really
2020-12-03, 2020-12-12, 2021-12-09, 2022-12-25, 2023-12-04. This also means that I have no true wrong-time control; the shifted places and the other nights are the only empty controls.

## What failed or was not done
- Downloads were slow. Not measured: s17 on 2021-11-29, 2021-11-30, 2022-01-06 and all nights after 2022-10-26 except 2022-12-26 and 2023-12-05; p4 on 2023-12-04 and on all nights after 2025-02-24.
- No other night to subtract, so not measured: p4 2020-01-19 and 2020-12-17, s17 2022-09-25. p4 2024-10-26 stopped with an error in the code.
- `p4 2025-01-21` is also labelled "wrong", but its text date and `jd_mid` agree. I did not look into it.
- 2021-11-04 for p4 was measured twice: the first run used 2 of its 4 images because of a size limit (S/N 4.0), the second all 4 (S/N 5.5).
- The implanted sources have the fitted star shape, so an error of the shape itself would not show in that test; the zero point comes from the same shape, which limits the effect.
- No colour correction: the brightness is on the Gaia G scale of average stars.
- Not checked: the orbits, the choice of images, other telescopes, SkyBoT for the other nights, whether the asteroid check code really uses the text date.

Files: `chk.py`, `night.py` (one night), `sum.py`, `motion.py`, `implant.py`, `known.py`, `sky.py`, `clock2.py`; results in `nights.json`, `sums.json`, `motion.json`, `implants.json`, `known.json`,
`known_near.json`, `clock.json`, and the variant in `v2_nights.json`, `v2_sums.json`; pictures in `png/`, `s17_sum.png`, `p4_sum.png`.

# Second round

2026-12-24, 17:41 to 17:58 UTC. Method written before measuring (`METHOD.md`, second round). Same rules as above. Code: `bok.py`, `other.py`, `bokknown.py`, `sky2.py`, `round2_sum.py`.

**Dated note on the times (2026-12-24, 17:55 UTC).** The lead reports: the header times of the images are right; the time given by the CATCH list and the header keyword DATE-MID are a day off in some months;
`jd_mid` in the `*_catch.json` files was corrected at 16:50 UTC; the "wrong" labels were made with the uncorrected times. So the nights labelled "wrong" are real nights. The file date is 16:50:58. My first look at the
lists was at 16:50:16, before that; all measurements were run after it and used the corrected `jd_mid`. The findings of the first round stay as written.

## peak3, s17: nights

| object, night | telescope | S/N at the exact place | expected S/N | measured/expected brightness | best S/N in the circle, offset | shifted places as high | width factor (stars = 1) | passes alone |
|---|---|---|---|---|---|---|---|---|
| peak3 2025-03-23 | Bok | 16.1 | 14.2 | 1.14 ± 0.07 | 16.1, 0.0" | 0 of 700 | 1.05 (0.99 to 1.12) | yes |
| peak3 2026-01-14 | Bok | 10.4 | 9.5 | 1.09 ± 0.11 | 10.4, 0.2" | 13 of 802 | 1.04 (0.93 to 1.16) | no (b, d) |
| peak3 2026-05-31 | Bok | 6.3 | 5.0 | 1.26 ± 0.20 | 6.5, 0.5" | 0 of 795 | 1.04 (0.90 to 1.20) | yes |
| s17 2026-01-18 | Bok | 4.5 | 5.7 | 0.79 ± 0.18 | 4.5, 0.4" | 1 of 687 | 1.36 (0.98 to 2.00) | no (d) |
| s17 2026-02-25 | Bok | 4.4 | 5.2 | 0.84 ± 0.19 | 4.4, 0.0" | 2 of 827 | 0.85 (0.70 to 1.02) | no (d) |
| peak3 2020-04-19 | G96 | 7.4 | 4.8 | 1.56 ± 0.21 | 7.9, 0.6" | 0 of 824 | 1.26 (1.08 to 1.48) | no (c) |
| peak3 2020-05-18 | G96 | 7.2 | 5.5 | 1.30 ± 0.18 | 7.2, 0.2" | 1 of 827 | 0.93 (0.81 to 1.07) | yes |
| peak3 2021-04-05 | G96 | 7.2 | 6.8 | 1.06 ± 0.15 | 7.2, 0.2" | 1 of 787 | 1.06 (0.91 to 1.25) | yes |
| peak3 2021-04-18 | G96 | 5.5 | 4.8 | 1.16 ± 0.21 | 5.8, 0.6" | 0 of 790 | 0.89 (0.73 to 1.09) | yes |

d for s17 means "not testable in this form": there is only one other Bok night, which is the reference. Its images are empty at the place (table below). For peak3 on 2026-01-14 there is no other Bok night of the field at all: it was measured
without subtraction, no star of Gaia is within 48", but a fainter fixed source at this place cannot be ruled out by another night. Condition b fails there, most likely because unsubtracted faint stars lie on some shifted places.

## Single images

| object, night | time (UTC) | S/N at the exact place | best S/N within 1.5" | offset E, N (arcsec) | place error | G | brightness ratio | seeing |
|---|---|---|---|---|---|---|---|---|
| peak3 2025-03-23 | 10:39:15 | 9.9 | 10.0 | -0.07, +0.05 | 0.07 | 22.11 | 1.20 ± 0.12 | 1.2" |
| peak3 2025-03-23 | 10:50:41 | 11.5 | 11.8 | -0.08, -0.18 | 0.07 | 22.03 | 1.18 ± 0.10 | 1.2" |
| peak3 2025-03-23 | 10:58:45 | 9.0 | 9.0 | -0.07, +0.15 | 0.09 | 22.27 | 1.02 ± 0.11 | 1.3" |
| peak3 2025-03-23 | 11:06:50 | 9.5 | 9.5 | -0.01, +0.08 | 0.07 | 22.14 | 1.17 ± 0.12 | 1.3" |
| peak3 2026-01-14 | 11:41:47 | 4.3 | 4.3 | -0.05, -0.13 | 0.25 | 22.39 | 0.96 ± 0.23 | 2.1" |
| peak3 2026-01-14 | 11:49:51 | 6.9 | 7.5 | +0.15, -0.53 | 0.16 | 22.11 | 1.16 ± 0.17 | 1.9" |
| peak3 2026-01-14 | 11:57:54 | 5.4 | 5.5 | -0.10, +0.02 | 0.18 | 22.42 | 0.94 ± 0.17 | 2.0" |
| peak3 2026-01-14 | 12:05:57 | 6.3 | 6.3 | +0.06, +0.04 | 0.15 | 22.06 | 1.31 ± 0.21 | 2.1" |
| peak3 2026-05-31 | 07:12:11 | 3.3 | 3.3 | -0.09, +0.20 | 0.36 | 22.12 | 1.18 ± 0.36 | 1.9" |
| peak3 2026-05-31 | 07:20:13 | 5.2 | 5.4 | -0.32, +0.14 | 0.24 | 21.50 | 2.06 ± 0.39 | 2.0" |
| peak3 2026-05-31 | 07:28:14 | 0.9 | 1.7 | -0.31, -0.96 | 0.97 | 22.68 | 0.39 ± 0.41 | 2.1" |
| peak3 2026-05-31 | 07:36:17 | 2.8 | 3.3 | -1.62, -0.57 | 0.50 | 21.84 | 1.35 ± 0.48 | 2.1" |
| s17 2026-01-18 | 03:06:32 | 2.9 | 3.0 | +0.14, -0.02 | 0.31 | 22.85 | 0.72 ± 0.24 | 1.8" |
| s17 2026-01-18 | 03:14:37 | 2.8 | 2.9 | +0.12, -0.08 | 0.31 | 22.85 | 0.72 ± 0.26 | 1.9" |
| s17 2026-01-18 | 03:22:39 | 4.3 | 4.4 | -0.21, -0.16 | 0.25 | 22.58 | 0.91 ± 0.21 | 1.7" |
| s17 2026-01-18 | 03:30:41 | 3.4 | 3.7 | -0.49, -0.27 | 0.26 | 22.67 | 0.78 ± 0.23 | 1.8" |
| s17 2026-02-25 | 02:24:07 | 2.3 | 2.4 | +0.12, -0.20 | 0.50 | 22.81 | 0.76 ± 0.33 | 1.7" |
| s17 2026-02-25 | 02:32:19 | 1.8 | 2.6 | +0.74, +0.62 | 0.32 | 22.72 | 0.59 ± 0.33 | 1.7" |
| s17 2026-02-25 | 02:40:29 | 3.1 | 3.2 | -0.12, +0.00 | 0.30 | 22.43 | 1.12 ± 0.36 | 1.8" |
| s17 2026-02-25 | 02:48:39 | 2.6 | 3.2 | -0.87, -0.15 | 0.31 | 22.43 | 0.92 ± 0.36 | 1.9" |

## Motion from the four single places (straight line)

| object, night | rate E, N ("/h) | predicted E, N | chi-square for the predicted rate | chi-square for standing still |
|---|---|---|---|---|
| peak3 2025-03-23 | -2.48 ± 0.23, +1.78 ± 0.23 | -2.59, +1.55 | 10.8 | 189.3 |
| peak3 2026-01-14 | +0.86 ± 0.61, +2.22 ± 0.61 | +0.80, +1.43 | 7.4 | 20.8 |
| peak3 2026-05-31 | -5.44 ± 1.73, -3.19 ± 1.73 | -2.02, -0.64 | 8.9 | 16.1 |
| s17 2026-01-18 | -1.11 ± 0.95, -1.43 ± 0.95 | +0.55, -0.81 | 3.8 | 4.0 |
| s17 2026-02-25 | +1.07 ± 1.18, +0.11 ± 1.18 | +3.87, +0.46 | 13.7 | 8.7 |

Each chi-square has 6 degrees of freedom.

## The same sky place in other Bok nights (images themselves, no subtraction)

| place of | measured on | S/N | brightness against the expected object |
|---|---|---|---|
| peak3 2025-03-23 | 2025-03-21 | -0.6 | -0.07 ± 0.11 |
| peak3 2025-03-23 | 2025-03-23 (own night) | 18.9 | 1.13 ± 0.06 |
| peak3 2025-03-23 | 2026-05-31 | 0.3 | 0.06 ± 0.19 |
| peak3 2026-05-31 | 2025-03-21 | 0.1 | 0.01 ± 0.14 |
| peak3 2026-05-31 | 2025-03-23 | -0.9 | -0.06 ± 0.06 |
| peak3 2026-05-31 | 2026-05-31 (own night) | 5.9 | 1.24 ± 0.21 |
| peak3 2026-01-14 | 2026-01-14 (own night) | 10.4 | 1.10 ± 0.11 |
| s17 2026-01-18 | 2026-01-18 (own night) | 6.3 | 0.72 ± 0.11 |
| s17 2026-01-18 | 2026-02-25 | -0.4 | -0.08 ± 0.18 |
| s17 2026-02-25 | 2026-01-18 | 0.6 | 0.07 ± 0.12 |
| s17 2026-02-25 | 2026-02-25 (own night) | 4.7 | 0.87 ± 0.18 |

## Sums (made after the single nights were known, no search)

| set | nights | measured/expected | S/N | expected S/N | shifted sets as high | highest shifted set |
|---|---|---|---|---|---|---|
| peak3 four G96 nights | 4 | 1.23 ± 0.09 | 13.6 | 11.0 | 0 of 20000 | 5.7 |
| peak3 three Bok nights | 3 | 1.14 ± 0.06 | 20.2 | 17.8 | 0 of 20000 | 13.4 |
| peak3 all seven | 7 | 1.16 ± 0.05 | 24.3 | 20.9 | 0 of 20000 | 12.6 |
| peak3 without 2025-03-23 | 6 | 1.18 ± 0.07 | 18.2 | 15.4 | 0 of 20000 | 15.6 |
| s17 two Bok nights | 2 | 0.81 ± 0.13 | 6.3 | 7.7 | 0 of 20000 | 6.2 |

## Answers for peak3 on 2025-03-23
- **It is there, in the stack and in every single image** (S/N 9 to 12 each, pictures in `peak3_2025-03-23_singles.png`). It is point-like and stands within 0.2" of the predicted place in all four images.
- **It moves as predicted.** Standing still is excluded (chi-square 189 against 11 for the predicted rate). The predicted rate is a little less good than ideal in the north direction (images 2 and 3 are 0.18" south and 0.15" north);
  the place errors do not include the 0.04" of the tie to Gaia.
- **Not a camera fault or ghost.** The telescope pointing shifted by up to 8 pixels east-west and 11 pixels north-south between the images (7" and 10"), and the source did not shift with it. The brightest stars within reach of the cutout are G 12.2 at 275", G 12.3 at 263", G 12.9 at 71".
- **Not a satellite.** It moves 3" per hour and stays on the predicted line for 28 minutes.
- **Not a known object in SkyBoT** (station V00, asked 2026-12-24): the nearest one is 2021 JJ71, 915" away. This says only what SkyBoT holds.

## Other answers
- peak3 2026-01-14: S/N 10.4, all four images above S/N 4. By my own rule it is not "visible in each image" because one best place is 0.55" off (limit 0.5"). Moving fits better than standing still (chi-square 7 against 21).
- peak3 2026-05-31: S/N 6.3 in the stack, passes alone. The single images are too weak (S/N 1 to 5) for a motion test.
- peak3 on Mt Lemmon: seen on all four nights, S/N 5.5 to 7.4. On 2020-04-19 it is brighter than expected (1.56 ± 0.21), which fails condition c.
- peak3 is about 1.16 ± 0.05 times as bright as expected over seven nights.
- s17: S/N 4.5 and 4.4 on the two Bok nights, each at the exact place; together 6.3. The single images are too faint (S/N 2 to 4) to show the motion, and the fits do not support it either: on 2026-02-25 the predicted rate fits worse than standing still (chi-square 14 against 9), on 2026-01-18 both fit alike. The empty other night is the only sign here that the light is not a fixed star. On 2026-01-18 a star or galaxy not in the Gaia list used here stands about 5" away; it subtracts away.
- peak3 2025-03-21: not measurable, a star of G 16.3 stands 3.4" from the place.
- SkyBoT, nearest known object: peak3 2026-01-14 480", 2026-05-31 950", 2020-04-19 1304", 2020-05-18 328", 2021-04-05 497", 2021-04-18 616"; s17 2026-01-18 155", 2026-02-25 56" (1993 FB29, V 20.6).

## Tests on known things (Bok, 2025-03-23), run after the claimed place had been measured
- 229 implanted sources of G 22.32, put in before subtraction: recovered/implanted 1.005 ± 0.007, scatter 0.10.
- Known asteroid 2021 JJ71 (V 22.4): formal S/N 15.8 at its SkyBoT places, S/N 7 to 9 in each image, offsets 0.1" to 0.4".

## Not done in the second round
- Orbits, choice of images and expected brightness were taken as given. If the peak3 orbit was fitted to any of these images, the agreement of the places is not independent of it.
- The four s17 images of 2026-02-25 in field n14031 lie at the edge of the camera and were left out.
- No known-object search other than SkyBoT.
