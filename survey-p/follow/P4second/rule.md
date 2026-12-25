# P4: second program. Rule and predicted places

Written 2026-12-25 04:08 UTC, 25 December 2026, before this code opened any image at P4's places. AI checker session. Nothing was sent to anyone.
I was given the orbit (epoch JD 2460571.5 TDB, barycentric equatorial: [41.82335135805386, -9.126318741450799, 10.935605469467578, 1.6134377721557162e-05, 0.0016458847931432388, 0.001884972042162647]) and the list of nights. I have not read `SIGNALS.md`, `FOLLOW-TEST.md` or the files in `P4*`. **The orbit was fitted by the first program to its own places on some of these images. So light at these places is not an independent discovery; this tests whether separate code measures the same light.**
Propagation: Sun and four giant planets, light time; checked on Haumea against JPL to 0.001 arcsec over two years.

## A. Ground
Nights: every Mt Lemmon night from August 2023 to December 2025 whose image holds the place, not only those named to me. Named: all but 2023-10-05, 2025-09-21, 2025-10-28, 2025-12-10.

| Night, UTC middle | images | RA | Dec |
|---|---|---|---|
| 2023-09-16 05:59 | 4 | 346.748948 | +13.787048 |
| 2023-10-05 03:47 | 4 | 346.403146 | +13.643284 |
| 2023-10-11 04:04 | 4 | 346.303773 | +13.592524 |
| 2023-11-05 04:41 | 4 | 345.982654 | +13.377172 |
| 2023-12-05 03:09 | 4 | 345.862684 | +13.168413 |
| 2023-12-17 01:40 | 4 | 345.906856 | +13.116799 |
| 2024-09-07 05:41 | 4 | 347.714791 | +14.766396 |
| 2024-09-27 06:01 | 4 | 347.334075 | +14.630257 |
| 2024-10-04 04:51 | 4 | 347.210263 | +14.573908 |
| 2024-10-23 02:27 | 4 | 346.919347 | +14.409379 |
| 2024-11-23 03:49 | 4 | 346.659699 | +14.154745 |
| 2024-12-13 02:45 | 4 | 346.673565 | +14.040916 |
| 2024-12-24 01:48 | 4 | 346.744027 | +14.004296 |
| 2025-06-20 09:25 | 4 | 349.527062 | +15.571900 |
| 2025-09-21 06:36 | 4 | 348.258382 | +15.600903 |
| 2025-10-15 03:13 | 4 | 347.840440 | +15.404980 |
| 2025-10-18 04:01 | 6 | 347.794614 | +15.377870 |
| 2025-10-28 03:35 | 4 | 347.660127 | +15.287973 |
| 2025-12-10 03:02 | 4 | 347.448650 | +14.964438 |
| 2024-08-26 06:30 DECam, moved to the true time | 1 | 347.943371 | +14.822696 |

1. Star-shaped light measured in each image, moved with the orbit, less the light at the same sky place on up to 10 other nights (over 4 days away). Places with static light over 4 sigma, or a Gaia star, are not used: the night is then "covered by a star", not "empty".
2. Per night: S/N at the exact place, and the highest within 1.5 arcsec. The same at 200 or more random places of that night. S/N is divided by the scatter of the random places.
3. Sum over all Mt Lemmon nights at the exact places, weights 1/variance, against 1,000 sets in which every night gets its own random shift. **Ground light confirmed by the second program:** sum S/N 5 or more and no more than 1 of 1,000 sets as high. The sum is also given for the nights named to me and for the others.
4. A night counts as "seen" if the S/N within 1.5 arcsec is 4 or more and under 1 in 100 random places are as high.
5. Own places from seen nights; own orbit from those only, six free numbers, compared with the orbit given.
6. Other nights at the same sky places, and Gaia DR3 plus Legacy Surveys catalogue sources within 3 arcsec.

## B. TESS Sector 56, camera 1 CCD 3
Path from the same orbit, computed before reading (trimmed columns, rows, both from 0):

| BTJD | x | y |
|---|---|---|
| 2834.5 | 2048.15 | 1734.05 |
| 2836.5 | 2041.70 | 1734.58 |
| 2838.5 | 2035.36 | 1735.21 |
| 2840.5 | 2028.60 | 1736.08 |
| 2842.5 | 2021.63 | 1736.68 |
| 2844.5 | 2014.76 | 1737.05 |
| 2846.5 | 2008.03 | 1737.24 |
| 2848.5 | 2001.46 | 1737.31 |
| 2850.5 | 1995.09 | 1737.27 |
| 2852.5 | 1988.96 | 1737.25 |

Rows 1690 to 1790, columns 1880 to 2047, 3 h bins, stars taken out with a pixel median and a low-rank fit. Used from the time the place is 1.5 px inside the chip (x under 2045.5).
**Pass:** S/N 4 or more at the fixed place (best within 1 px), and under 1 in 100 of at least 300 shifted places as high (each also with its best within 1 px). A 5 x 5 px map shows where the peak is.
**Expected value:** written below, after the ground brightness is measured and before any Sector 56 pixel is read.

**Expected value, written 04:20 UTC, before any Sector 56 pixel was read.** Ten Mt Lemmon nights measured so far give G about 22.2, so V about 22.4 and about 0.30 e/s in TESS. P1 in Sector 83 gave S/N 13 for 0.73 e/s in 599 hours with the same method. For about 428 hours this means **S/N about 4.5 (3.5 to 6)** if the noise near the chip edge is like that. So even a real object misses S/N 4 in about 3 of 10 cases; a miss would not be strong evidence against it.

## C. DECam first (request from the lead, order changed). Written 2026-12-25 04:26 UTC, before any of these frames was opened
Refined orbit, same epoch and axes: [41.82244398232172, -9.126123482356647, 10.935365626697873, 1.335329390691323e-05, 0.0016463738492060616, 0.001884309961331808]. It was fitted by the first program, probably on some of these frames. The Mt Lemmon nights and Sector 56 were measured on the first orbit before this message; that stays as it is.
Same method as A: exact place, best within 1.5 arcsec, at least 200 random places. Seen: S/N 5 or more within 1.5 arcsec and under 1 in 100 random places as high, no source there on other dates. Star-likeness: width of the light against the stars of the frame, 0.7 to 1.4 is star-like. Then my own orbit from my own DECam places alone predicts the Mt Lemmon nights.

| UTC | RA | Dec | first orbit minus refined, arcsec |
|---|---|---|---|
| 2015-10-29 02:00 (time not given, true time is used) | 339.790680 | +5.900277 | -7.2, -5.1 |
| 2017-07-21 05:42 | 342.977951 | +8.331259 | -4.0, -2.6 |
| 2017-07-21 05:44 | 342.977932 | +8.331260 | -4.0, -2.6 |
| 2017-07-25 06:49 | 342.922178 | +8.332514 | -4.0, -2.6 |
| 2017-08-21 04:20 | 342.471030 | +8.273662 | -4.2, -2.6 |
| 2024-08-26 06:28 | 347.943402 | +14.822706 | -0.0, -0.0 |

Added 04:32 UTC: the frame I first took for 21 August 2017 (670328-N27-r) is from 22 August 04:01 UTC by its header; it was not measured then. It is now measured as one more night that was not named to me. The frame for 21 August is 669945-S28-r.

Added 04:39 UTC: one more frame not named to me, 24 August 2024 04:15 UTC (decam 1320762-S11-i), measured after this line.
