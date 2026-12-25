# P4: second program, own numbers

25 December 2026, 04:03 to 04:50 UTC. AI checker session; no astronomer has checked this. Nothing was sent to anyone. Rule: `rule.md`; code: `ground.py`, `tess56.py`.
**Result: the ground light is confirmed by separate code. The TESS Sector 56 test did not pass.** The numbers below were written before any file of the first program was opened, except the two orbits it handed over.
**Not independent:** the places searched come from the first program's orbits, which were probably fitted to several of these images. The code and measurements are mine; the pixels, the Gaia list and the Mt Lemmon image list (CATCH) are the same.

## DECam single exposures
| Mid-time UTC, band | RA | Dec | error, arcsec | S/N | mag, tied to Gaia G* | width / stars | minus refined orbit, arcsec (E, N) | random places as high | same place, other dates, S/N |
|---|---|---|---|---|---|---|---|---|---|
| 2015-10-29 00:53:18 z | 339.791104 | +5.900564 | 0.10 | 6.7 | 23.43 +- 0.15 | 1.06 +- 0.14 | -0.08, -0.08 | 13 of 844 | -0.6, -0.3, 1.1, 0.5, -1.1, 0.1 |
| 2017-07-21 05:42:20 r | 342.977947 | +8.331214 | 0.04 | 15.5 | 22.38 +- 0.06 | 1.10 +- 0.07 | +0.00, -0.16 | 4 of 792 | 1.5, -0.4, 0.6, 0.9, -0.9, -0.5, 0.1 |
| 2017-07-21 05:44:38 g | 342.977926 | +8.331238 | 0.05 | 19.2 | 21.75 +- 0.05 | 0.98 +- 0.05 | +0.00, -0.08 | 7 of 858 | 0.9, -0.9, -0.3, 1.4, -0.3, 0.7, 0.3 |
| 2017-07-25 06:49:34 r | 342.922172 | +8.332470 | 0.04 | 17.1 | 22.27 +- 0.06 | 0.86 +- 0.06 | +0.00, -0.16 | 0 of 582 | 0.2, 0.5, 0.9, -0.0, -0.7, -0.1, 0.7 |
| 2017-08-21 04:20:01 r | 342.470962 | +8.273685 | 0.09 | 12.8 | 22.48 +- 0.08 | 1.05 +- 0.08 | -0.24, +0.08 | 13 of 803 | 0.7, -1.3, 0.4, -1.8, -2.4 |
| 2017-08-22 04:01:55 r **(not named to me)** | 342.452591 | +8.269405 | 0.03 | 14.3 | 22.46 +- 0.06 | 1.00 +- 0.05 | +0.00, -0.16 | 0 of 62 | -0.1, -0.3, 0.7, 0.2, -1.6, -0.5 |
| 2024-08-26 06:28:56 i | 347.943390 | +14.822659 | 0.07 | 10.4 | 22.78 +- 0.09 | 0.92 +- 0.09 | +0.00, -0.16 | 0 of 520 | 1.3, -0.3, 0.4, -1.6, -1.2 |

*Zero point from Gaia G stars of all colours; for g, r, i and z frames it can be off by several tenths. It is not a magnitude in the band.
- Gaia tie: 14 to 43 stars per frame, scatter 0.03 arcsec or less, median offset at most 0.08 arcsec, taken out. Nearest Gaia star 8 arcsec or more.
- Every place is star-like by the rule. No light above 1.6 sigma there on any other date.
- **By the strict rule five frames of seven count as seen, 22 August 2017 with too few random places.** 29 October 2015 and 21 August 2017 have S/N 6.7 and 12.8, but 1.5% and 1.6% of random places are as high (limit 1%), probably real sources that the other nights do not remove fully. The random test allows 1.5 arcsec; the light lies within 0.26 arcsec.
- 22 August 2017 had only 62 random places (chip edge), fewer than the 200 of the rule.
- 24 August 2024 (1320762-S11-i): the place is 6 pixels from the chip edge; not measurable.
- **22 August 2017 was predicted from my other six places:** the light is +0.10, -0.01 arcsec from the prediction (error of the prediction 0.05, of the place 0.03).

## Own orbit from the seven DECam places alone (2015 to 2024)
Chi2 16.1 for 8 (21 August 2017 is off by 0.2 arcsec in each axis). At JD 2460571.5: a 41.612 (95% 41.605 to 41.620), e 0.0813, i 31.044, node 321.816, q 38.231 (38.224 to 38.238), r 44.186 au. The refined orbit given: a 41.615, e 0.0813, i 31.044, q 38.234, r 44.187, chi2 67 for 14 with my errors: my errors are somewhat too small, or the places differ by a few hundredths of an arcsec.

## Mt Lemmon, 19 nights on the first orbit
| Night | S/N exact | best in 1.5 arcsec | G | random as high |
|---|---|---|---|---|
| 2023-09-16 | 5.3 | 5.3 | 22.20 | 0 of 552 |
| 2023-10-05 | 10.7 | 11.1 | 20.72 | 0 of 310 |
| 2023-10-11 | 5.5 | 5.7 | 21.80 | 0 of 541 |
| 2023-11-05 | 4.0 | 4.1 | 22.25 | 0 of 554 |
| 2023-12-05 | 3.9 | 4.6 | 22.01 | 4 of 565 |
| 2023-12-17 | 4.3 | 4.4 | 22.22 | 2 of 557 |
| 2024-09-07 | 1.8 | 1.9 | 23.03 | 50 of 540 |
| 2024-09-27 | 4.6 | 4.9 | 22.08 | 2 of 550 |
| 2024-10-04 | 3.8 | 3.8 | 22.50 | 2 of 554 |
| 2024-10-23 | 4.9 | 5.1 | 22.40 | 0 of 551 |
| 2024-11-23 | 3.7 | 3.9 | 22.46 | 1 of 558 |
| 2024-12-13 | 0.4 | 1.8 | 22.67 | 99 of 557 |
| 2024-12-24 | 4.1 | 4.2 | 22.24 | 0 of 561 |
| 2025-06-20 | 3.2 | 3.3 | 21.74 | 2 of 533 |
| 2025-09-21 | covered by a star | | | |
| 2025-10-15 | 4.1 | 4.2 | 21.82 | 33 of 492 |
| 2025-10-18 | 3.4 | 3.6 | 21.92 | 26 of 499 |
| 2025-10-28 | 3.5 | 3.6 | 22.33 | 2 of 558 |
| 2025-12-10 | 2.1 | 2.4 | 22.69 | 16 of 543 |

Seen by the rule: 9 of 18 usable nights. **Sum at the exact places: S/N 17.0, mean G 22.2; none of 1,000 shifted sets as high (highest 11.0).** Nights named to me: 15.0 (highest shifted 11.4). Three not named: 8.5 (highest 4.5), but mostly from 5 October 2023. That night the light is 1.5 mag too bright (G 20.7), with only 4 comparison images and poor seeing: probably something else adds light. 13 December 2024 shows nothing (0.4), 7 September 2024 little (1.8).
The orbit from DECam alone predicts the seen Mt Lemmon nights to 1.3 arcsec or better, most to 0.7; one pixel there is 1.5 arcsec.

## TESS Sector 56: not passed
Expected S/N about 4.5 (written before reading). Measured at the fixed place: **2.3**; best within 1 px also 2.3, at offset zero; 15 of 348 shifted places as high (4%). Pass needed 4.0 and under 1%. Light 0.38 e/s, V about 22.1.
| 5 x 5 px, S/N | -2 | -1 | 0 | +1 | +2 |
|---|---|---|---|---|---|
| +2 | -1.0 | -0.8 | -0.7 | -1.0 | -1.3 |
| +1 | 0.2 | 0.5 | 0.9 | -0.2 | -0.8 |
| 0 | 0.4 | 1.3 | **2.3** | 1.0 | 0.2 |
| -1 | 0.1 | 0.5 | 1.0 | 0.1 | -0.4 |
| -2 | 0.5 | 0.9 | 0.6 | 0.1 | 0.1 |

First half 1.8, second 1.6; odd bins 1.7, even 2.3. Other star subtraction, tried after: 2 low-rank parts 2.3; **10 parts 4.4 with 0 of 358 as high.** The rule did not fix the number of parts, and 5 was the setting run first, so the 4.4 does not count as a pass. The noise is larger than I assumed: at the expected light the main setting would give about 1.8. So Sector 56 agrees with P4 but does not confirm it.

## Known objects and catalogues
SkyBoT (IMCE, station W84), 180 arcsec round each of the seven DECam places: nothing, except the main-belt asteroid 2003 WY134 (V 19.8) 146 arcsec away on 21 August 2017. JPL's service (station G96) lists nothing within 60 arcsec, and nothing slower than 4 arcsec per hour within about 108, on 15 of the 19 Mt Lemmon nights. It did not answer for 23 October 2024 and 18 October 2025; the run was stopped by its time limit before 28 October and 10 December 2025. It did not answer for the DECam dates. **The Legacy Surveys catalogue could not be read** (server errors at both hosts); empty images of other dates stand in for it. Pan-STARRS was not asked. This is not a full search for known or reported objects.

## Compared with the first program (its files opened 04:42 UTC, after everything above was written, except the SkyBoT lines)
| | First program | This program |
|---|---|---|
| DECam places | | differ by 0.02 to 0.12 arcsec in E, 0.03 to 0.22 in N; mid-times the same |
| S/N 2015 z; 21 July 2017 r, g; 25 July r; 21 Aug r; 26 Aug 2024 i | 6.3; 12.0, 14.6; 9.2; 9.8; 8.0 | 6.7; 15.5, 19.2; 17.1; 12.8; 10.4 |
| 22 August 2017 | masked, not measured | **14.3**, on my prediction from the other places |
| G, 2015 | 22.9 | 23.4 |
| Mt Lemmon places, 11 nights | | differ by at most 0.4 arcsec per axis |
| Mt Lemmon sum | 14.5 (15 nights, each left out of the orbit) | 17.0 (18 nights, places not left out); 15.0 without four extra nights |
| a, au | 41.615 +- 0.005 | 41.612 (41.605 to 41.620), DECam alone |
| Sector 56 | expected 7 | measured 2.3 |

- My higher S/N come from light divided by the scatter of random places with Gaussian weights; I did not trace the difference further.
- **Disagreement:** the first program expected 7 in Sector 56; this code finds 2.3 with more noise than assumed.
- The first program says 15 October 2025 passes all its cuts (5.0). Here it is 4.2, and 33 of 492 random places are as high, so it does not count.

**What P4 is, on this evidence:** one real, slow, star-like object in DECam images of 2015, 2017 (four nights) and 2024, measured by two programs, on one orbit with a 41.6 au. Whether another team already has it is not settled here.
Not done: motion inside a night, colours, other DECam frames that may hold it. For about four minutes two of my programs ran at once and one used 2.3 GB, over the limits; the system reported one process killed for lack of memory. My runs went on; whether another session lost one I do not know.
