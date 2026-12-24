# Independent check of s17 and p4 in Mt Lemmon (G96) images: method

Written 2026-12-24 about 16:55 UTC, before any flux was measured at the claimed places.
Own code (`chk.py` in this folder). The scripts and results of the first measurement
(`tools/archive/css*.py`, `css_*.json`, `*_css.json`, `css_*.log`) were not read.

## Steps for one night
1. Cutouts of 10' around the place at the middle time of the night: the 4 images of the night and, as
   reference, the images of up to 6 other nights of the same field. A reference night is used only if the object is
   at least 25" away in it.
2. Every image is tied to Gaia DR3 (places moved to the date with proper motion): weighted centroids of
   stars G 14.5 to 18.5, then a six-number linear correction with 3-sigma clipping. The left-over scatter is reported.
3. One Moffat star shape per image, fitted to isolated Gaia stars. Zero point = clipped median of
   G + 2.5 log10(flux) of these stars with the same shape. No colour term.
4. Reference = clipped mean of the other nights, scaled to one zero point, on a sky grid of 0.76".
   It is put on the pixels of each object image, convolved with a free 7x7 pixel kernel plus a tilted
   plane (least squares over the whole cutout, saturated stars masked), and subtracted. The object image itself is
   never resampled.
5. Noise per pixel: sky scatter, star light, reference noise, and 3% of the star light for subtraction errors.
6. Flux at a place: weighted least-squares fit of the star shape in the difference images, at the
   predicted place in each image, summed over the 4 images. A trial offset is the same for all images of the night.

## Shifted places
A grid of offsets with 6" spacing between 20" and 100" from the object, the same shift for all images.
Left out: places closer to a Gaia star than 4" (G 18 to 21), 8" (G 15 to 18), 20" (G 13 to 15), 40" (G below 13).
At least 300 must be left. The object's own place is tested against the same star rule and the answer is reported.
The final S/N of a night is flux divided by the scatter (from the 16 to 84 percent range) of the fluxes at the shifted
places, not the formal error. "Circle" means the best S/N on a 0.25" grid within 1.0" (s17) or 1.25" (p4).

## Tests before the claimed places
- Implanted sources of the expected G, moving like the object, put into the raw images of the night before
  subtraction, at 20 or more clean places. Wanted: mean recovered/implanted brightness between 0.9 and 1.1.
- If a list of places can be had: a known asteroid of V 20 to 21 at its computed place.

## Thresholds
One night passes alone if all of these hold:
 a. S/N at the exact place at least 3.0;
 b. at most 1% of the shifted places have a circle S/N as high as the object's circle S/N;
 c. brightness at the exact place agrees with the expected one within 2 sigma;
 d. the same place is empty in the other nights: sum of the other nights below S/N 3 (each night subtracted with
    a reference that leaves out that night and the object night);
 e. not carried by one image: leaving out any one image still gives S/N at least 2.0, and at least 3 of 4 images have
    positive flux;
 f. the place obeys the star rule.

The sum over nights uses the exact place only, no search. The number fitted is A = measured/expected brightness,
weighted with the scatter of the shifted places. Nights used: state "right" in the `cssok` lists at the time of the
run; "wrong" nights are kept as empty controls and never enter the sum. The sum passes if S/N is at least 5, no more
than 1 in 1000 shifted sets is as high, and A agrees with 1 within 2 sigma. A shifted set takes one clean shifted
place at random from every night. For s17 the sum is also given without 2020-10-23 and 2020-11-11.
Nights with a scatter so large that the expected S/N is below 0.3 stay in the sum (they carry little weight).

## Changes after the first run
- 16:59 UTC: cutouts at the edge of the camera are smaller than 10'. The code dropped images with a side below 300 pixels.
  On p4 2021-11-04 this left 2 of 4 images (first result S/N 4.0, expected 2.9). The limit was lowered to 200 pixels, for all
  nights, and that night was run again. Nothing else was changed.
- 17:06 UTC: to finish in time, from here on the "same place in other nights" test uses the 3 nearest other nights, not all
  of them. The nights done before (s17: 2020-10-14, 10-23, 11-11; p4: 2021-11-04 to 2023-10-21 of the named list) used all.
  Order of the run: nights labelled "right" first, the others afterwards.
- 17:15 UTC: downloads are slow, so from here on 4 other nights serve as reference instead of 6. A crash on p4 2024-10-26 (a shifted
  place fully inside a masked star) was fixed; such a place now counts as "not as high". Some December nights with a wrong time label
  were moved forward in the order, as control nights.
- 17:23 UTC: the nights marked "wrong" were meant as empty control nights. They are not empty (s17 on 2023-12-05: S/N 4.8). Cause found:
  in the image lists the text field `utc` of these nights is one day off, while `jd_mid` agrees with the header time, the file name and the
  sidereal time in the header. The predicted places were made with `jd_mid`. Numbered asteroids stand at their JPL places for the header time
  (`clock2.py`, `clock.json`). So these nights are true nights. The sum with "right" nights only stays as written above; a second
  sum adds these nights and is marked as decided after seeing them.
- 17:28 UTC: on p4 2023-11-22 the subtraction failed (seeing 4.3", star of G 18.9 at 5.1"): the 7x7 kernel is too small, and holes in the
  reference at bright star centres were filled with zero. A variant ("v2") fills these holes with the median image and uses an 11x11 kernel
  when the seeing is worse than 2.8". It was run for the p4 nights as a cross-check; the first version stays the main result.
- 17:39 UTC, corrections: the crash on p4 2024-10-26 came back, so it was not fixed; that night is missing. The wider kernel (v2) did not cure p4
  2023-11-22 either. The p4 implant test was run after the p4 places had been measured, not before; the s17 implants and the known distant object came first.
  The run was stopped at 17:24 with 19 "right" nights of s17 and 17 of p4 done, because downloads had become slow. The order of nights was set before
  their results were known, and none was dropped because of its result.

# Second round: Bok 2.3 m nights (V00) and peak3. Written 2026-12-24 17:41 UTC, before any flux was measured there
Same steps as before with sizes for 0.45" pixels: reference grid 0.4", kernel 11x11 pixels fitted on star pixels plus a random part of the sky, stars of
G 16 to 20.5 for the tie to Gaia, zero point and star shape. Reference = the other Bok nights of the same field; the object must be 25" away in them.
- Stack: S/N at the exact place, scatter from at least 300 clean shifted places (grid 6", 20" to 100"). Same conditions a to f, same circle (1.0").
- Single images: star-shape fit with free place within 1.5" of the predicted place. Reported: S/N at the predicted place, S/N and offset of the best
  place, brightness. "Visible in each single image" = S/N of at least 4 at a best place not more than 0.5" from the predicted one, in all four images.
- Width: factor on the star width that fits best, stack of the four images, with its error. A point source has a factor of 1 within 2 sigma.
- Motion: straight line through the four places, weighted. The place error of one image is taken from implanted sources of the same brightness. It "moves as
  predicted" if the rate agrees with the predicted rate within 2 sigma and standing still is at least 3 sigma worse.
- Same sky place in the other nights: |S/N| below 3 in the sum.
- Camera fault or ghost: is the place on the camera the same in the four images while the sky place moves? Bright stars near?
- Known objects: SkyBoT, station V00, within 9'. An answer counts only if it carries a valid flag.
- 17:44 UTC, before measuring: the test images showed that the archive gives these images with 0.906" pixels (2x2 binned), not 0.45".
  Reference grid 0.45", kernel 9x9 pixels, the rest as above.
