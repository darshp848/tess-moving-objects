# Old images of A36: Sloan 2000 and 2001, CFHT 2001 (jobs 4a, 4b, 5)

25 December 2026, 07:27 UTC. An AI program did this. **No astronomer has checked it. Nothing was sent to anyone.** Rules: `RULES.md`, "Old images, fixed now", unchanged.

**Result: none of the four old positions is a doubt by the rule.** What speaks against them comes first.

## Doubts
1. **CFHT: my whole-chip run of the second program rejects the source, by 0.001 mag.** A fixed source 1.80 arcsec away (r 25.0, z 24.5) must be 2.5 mag fainter; in z it just is not, in r it is 3.0. The blind run of `p4-1` accepted it (2.53). The neighbour is too faint for this image, so it is not the source.
2. **Sloan g, 2000:** 0.27 arcsec from the prediction (chance 0.10).
3. **Two single Pan-STARRS detections near the CFHT place:** 1.27 arcsec (i 21.6, 2014) and 1.50 arcsec (g 16.8, 2013). Neither repeats. Far deeper images show nothing there. I count them as false detections.
4. In CFHT B the source is 1.2 times as wide as the stars (R: 0.95). Not explained.
5. Same pixels, star catalogue and mostly the same code as `p4-1`.

## Region and chance
Prediction from all other nights (`splits.py`); region 3 sigma, with the measuring error.

| Image | Miss, arcsec | Prediction, 1 sigma | Region, square arcsec | Chance of the miss | Moved regions with a source both programs accept |
|---|---|---|---|---|---|
| Sloan r 2000 | 0.08 | 0.03 | 0.22 | 0.65 | 0 of 1,000; 0 of 199,940 |
| Sloan g 2000 | 0.27 | 0.03 | 0.44 | 0.10 | 0 of 1,000; 0 of 199,947 |
| CFHT R 2001 | 0.04 | 0.05 | 0.10 | 0.82 | 0 of 1,000; 0 of 199,944 |
| Sloan r 2001 | 0.06 | 0.03 | 0.30 | 0.87 | 0 of 1,000; 0 of 199,952 |

- Limit for a doubt: 1 in 100.
- Peaks were found once per frame, then both programs' written limits were applied. The second program repeats its blind verdict for 35 of 35 Sloan sources and 21 of 22 at CFHT (doubt 1).
- In the three Sloan frames both accept A36 each time, and **one** other source in all: a chance below 2 in a million per region (95%).
- Circles of 1.5 arcsec, as `p4-1` searched: at most 2 of 199,940.
- **Pair r and g of 2000:** no other place in the frame has an accepted source in both.

## Is something fixed there?
Legacy Surveys DR10, other years. Picture: `old-images.png`.

| Place | Depth in r (5 sigma) | Nearest source |
|---|---|---|
| Sloan 2000 | 24.2 | 2.53 arcsec, r 23.5 |
| CFHT 2001 | 26.3 | 1.80 arcsec, r 25.0 |
| Sloan 2001 | 26.4 | 5.3 arcsec, r 21.0 |

A36 has r about 22. Nothing like it is within 1.5 arcsec.

**Listed asteroids** (SkyBoT): nearest 648 arcsec (2000), 73 (CFHT: (363977), 13 times faster), 354 (Sloan 2001).

**Defect or ghost at CFHT?** Four other images of that night show nothing at these pixels. No bright light at the same or mirrored pixel of the other chips. The nearest star brighter than G 10.5 is 13 arcmin away. No optical ghost model was made.

## CFHT B image, 198 s later
| Movement | East, arcsec | North, arcsec |
|---|---|---|
| Measured, field stars taken off | -0.171 | -0.028 |
| Expected for A36 | -0.153 | -0.045 |
| Error | 0.025 | 0.027 |

A fixed source is excluded at about 6 sigma.

Brightness from 35 to 48 Pan-STARRS stars per image, with colour terms:

| | R | B | B - R |
|---|---|---|---|
| Star-shape fit | 21.78 | 22.78 | 1.00 +- 0.07 |
| Circle, radius 0.7 arcsec | 21.81 | 22.72 | 0.90 +- 0.08 |
| Circle, radius 1.0 arcsec | 21.78 | 22.71 | 0.92 +- 0.10 |

- **B - R is 0.9 to 1.0, error 0.1.** The Sun has about 1.0. Plausible, at the blue end for distant objects.
- "1.6 mag too bright" came from a rough zero point and a colour assumed too red.
- The DECam pairs of 2017, measured the same way, give B - R 0.9 to 1.1 (from g - r 0.32 +- 0.09 and 0.44 +- 0.11). **The colours agree.**

## Job 5: time of the Sloan frames
Formula of the file: header TAI - 32 s + row x 0.02633 s - 26.95 s. Known asteroids of S/N above 10 in r and g, against JPL Horizons (station 645). Negative: the stated time is too late. Picture: `old-times.png`.

| Run | Asteroids | Mean, s | Scatter, s | Only JPL error (3 sigma) under 0.1 arcsec |
|---|---|---|---|---|
| 1659 (2000) | 28 | -4.6 +- 1.1 | 5.3 | 8: -3.0 +- 2.0 |
| 2576 (2001) | 17 | -2.3 +- 1.8 | 14.3 | 10: -0.6 +- 1.6 |
| Both | 45 | -4.0 +- 0.9 | | 18: -1.5 +- 1.2 |

- **The reading is right: middle of the exposure, good to about 5 s.** Start or end would be off by 27 s and is excluded.
- For A36 (3 arcsec per hour) 5 s is **0.004 arcsec**.
- The seconds that remain may be orbit errors of the asteroids. I chose the last column after seeing the numbers. One more asteroid was lost beside a bright star.

## Not checked
NOIRLab Source Catalog (server error). JPL's search service (no answer; see job 6). Other Sloan nights. Moved regions for images not in the file.

Numbers: `old-images.json`. Code: `code/old/`.
