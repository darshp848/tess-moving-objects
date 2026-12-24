# Independent review of peak 4

Reviewer: separate agent, own code in `/home/user/review4/`. 24 December 2026. Nothing was submitted or sent to anyone. Aim: show that the object is not real, or is already known.

## Predictions and pass rules, written before looking at pixels (12:05 UTC, 24 December 2026)

At this time I had my own ephemeris and an image list in progress (names, dates, listed depth). I had opened one cutout (2019-12-11 r, in their list) to read its header, world coordinates and noise level. I had not looked at any pixel at the predicted places, and at no stack.

Orbit under test: the state vector in `peak4_orbit.json`, not refitted. My ephemeris: Sun and 8 planet systems from DE440, light time, seen from Palomar (`eph.py`). Predicted places (Palomar, astrometric): 2019-12-11.0 UTC RA 76.56015, Dec +39.75768; 2021-12-01 08:00 UTC 81.65436, +39.77065; 2024-12-01 08:00 UTC 88.87274, +39.39452; 2026-12-25.0 92.94961, +38.93387. Motion up to 3.3"/h.

Images: all ZTF difference images listed by IRSA that hold the predicted place at least 72" from an edge, 2018 to 2026, listed depth 19.5 or deeper, cutouts of 240". I split them into "theirs" (the 497 names in `peak4_orbit.json`) and "not theirs" (all others, including any epoch after December 2024).

Measurement: per image, a Gaussian matched filter with the listed seeing, noise from the robust scatter of the cutout, flux scaled with MAGZP. Stack: inverse-variance weighted mean flux over its error. Cuts made without looking at the target place: non-finite pixels in the 15" box, noise zero or more than 3 times the value expected from the listed depth, cutout not returned.

Expected: r 22.33, g 22.93 (their values). Expected S/N for any subset is computed from these two fluxes and my noise values before the stack is made.

- **T1 (all images, exact orbit, no freedom).** Pass: S/N >= 10 at the predicted place, the highest pixel of the stack map within 1.0" of it, and none of 400 rigid shifts (15" to 100") as high. Fail: S/N < 5.
- **T2 (images not in their list).** Pass: S/N at the exact place at least 0.6 of the expected value and above every one of 400 shifted places. Fail: expected S/N >= 6 and measured < 2.5. Otherwise no decision.
- **T3 (fixed source).** In each image I also measure the sky place where the object was one day before and one day after. A star residue would stay there; a moving object would not. Pass: both stacks below S/N 3.5.
- **T4 (spread).** Pass: S/N without the ten strongest images at least 0.8 of the full value; g and r each >= 5; every season with expected S/N >= 6 shows >= 3; the scatter of single-image fluxes about the mean has reduced chi-square 0.7 to 1.4.
- **T5 (shape).** Pass: stack width within 30% of the weighted mean seeing, centre within 0.7" of the prediction.
- **T6 (other split).** Fit six orbit corrections on odd seasons only (2018-19, 2020-21, 2022-23, 2024-25) by maximising the stack S/N; predict the even seasons with no freedom. Pass: S/N >= 5 at the exact predicted place and above all 200 shifted places. The same fit is repeated at 100 shifted places to measure how much the fitting freedom alone raises the S/N.
