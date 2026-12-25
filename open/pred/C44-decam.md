# C44 in DECam images: written before any image was opened

Written 2026-12-25 03:50 UTC. Orbit: ZTF places of autumn 2020, the S31 track and eight of the 159 Euclid places ELC000Q (21 to 23 November 2023, MPC isolated tracklet file, measured by others). Public images from the Legacy Surveys table that hold the place; error 1 sigma. V from the TESS brightness and the distances.

| MJD start | Filter | s | Depth (S/N 5) | RA | Dec | Error (arcsec) | V expected |
|---|---|---|---|---|---|---|---|
| 57614.1638 | z | 84 | 22.76 | 337.533231 | -4.860744 | 70.4 x 1.38 | 24.94 |
| 57952.3138 | z | 80 | 23.03 | 350.360178 | -3.742996 | 56.0 x 0.7 | 24.63 |
| 57961.2500 | r | 98 | 23.85 | 350.073942 | -3.978746 | 56.8 x 0.82 | 24.59 |
| 57966.1307 | z | 132 | 22.64 | 349.871329 | -4.128793 | 57.2 x 0.89 | 24.57 |
| 57985.1824 | r | 64 | 23.38 | 348.816567 | -4.834579 | 58.7 x 1.24 | 24.51 |
| 57986.1598 | g | 194 | 24.18 | 348.753136 | -4.874991 | 58.8 x 1.26 | 24.50 |
| 58013.0760 | r | 53 | 23.67 | 346.842977 | -6.056910 | 59.9 x 1.79 | 24.46 |
| 58407.1761 | z | 152 | 22.8 | 359.374439 | -7.021066 | 45.6 x 1.75 | 23.91 |
| 59571.1319 | i | 90 | 23.61 | 74.450356 | -3.416511 | 26.9 x 1.03 | 22.01 |
| 60401.1016 | r | 90 | 23.98 | 144.357983 | +7.397981 | 3.5 x 2.65 | 22.65 |

**Rule** (as for the other signals, RULES.md): star-like source, S/N 5 or more, inside the 3-sigma ellipse, brightness within 1 mag, nothing at the place on other nights, at most 1 in 100 of 100 moved places passes. Order: 1 April 2024 r, then 23 December 2021 i with the better orbit, then 2017 (r and g). **If the April 2024 image, which would show it at S/N of about 15, is empty, the link to the Euclid places is in doubt.**

## 1 April 2024 r (c4d_240401_022619 N13, opened after the push of 03:50 UTC)
**One source, S/N 14.1, r 22.74, width 1.04, 1.85 arcsec west and 0.37 north of the place (error 3.5 x 2.6):** RA 144.357465, Dec +7.398085, MJD 60401.102141. S/N 1.0 and 0.8 at the same place on two other nights. 0 of 100 moved places holds a passing source; 93% of planted stars come back. Its axis ratio is 1.36; my program allows 1.35, which is not in the written rule (RULES.md, notes on use). By the written rule it passes; by my program it does not.

## 23 December 2021 i (c4d_211223_030957 N23): passed
With April 2024 in the orbit the place was RA 74.451648, Dec -3.416255, error 1.5 x 0.5 arcsec. **By a fault this better place was not pushed before the image was opened (03:52 UTC); the pushed prediction is the wider one in the table above (26.9 x 1.0 arcsec).**
**One source, S/N 23.3, i 21.75, width 0.94, axis ratio 1.25:** RA 74.452112, Dec -3.416203, MJD 59571.132439; 1.7 arcsec from the better place, 6.4 from the pushed one, along its long axis. S/N 1.4 and 0.7 there on two other nights. 0 of 100 moved places passes; 72% of planted stars come back.
One orbit through TESS, ZTF 2020, both DECam images and the Euclid places: chi-square 3.6, all DECam and Euclid residuals under 0.1 arcsec: a 10.10, e 0.468, i 21.61, q 5.37.
**So C44 is seen on two single-image nights, in two ZTF seasons' worth of sums, and in places measured by others.** The images of 2016 to 2018 would need S/N 5 at V 24.5; they are too shallow and were not opened.
