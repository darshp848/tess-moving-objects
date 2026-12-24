# A13 on single nights: rule, written before any of these images was opened

Written 16:02 UTC, 24 December 2026. Orbit: `results/A13_frozen_all.json` (ZTF 2019 to 2021 and the TESS lines), frozen. The lists of CCDs and exposure times of the Legacy Surveys viewer (90Prime and Mosaic3, data release 9) were read; no pixel. These exposures held the place:

```
482 exposures with times; 9 held the place
   mosaic 151124084104-CCD3-z 2015-11-24 118.1 s k4m_151124_084104_ooi_zd_ls9.fits.fz 109.74454 +41.37806 [5.3, 0.7]
   mosaic 151124084729-CCD1-z 2015-11-24 118.1 s k4m_151124_084729_ooi_zd_ls9.fits.fz 109.74446 +41.37810 [5.3, 0.7]
   mosaic 64234-CCD2-z 2016-01-26 86.1 s k4m_160126_063207_ooi_zd_ls9.fits.fz 108.12905 +41.66636 [6.1, 0.8]
   90prime 74220080-CCD3-r 2016-02-04 154.2 s ksb_160204_050339_ooi_r_ls9.fits.fz 107.89914 +41.65913 [6.2, 0.8]
   90prime 74240061-CCD3-g 2016-02-06 231.6 s ksb_160206_045351_ooi_g_ls9.fits.fz 107.85079 +41.65574 [6.2, 0.8]
   90prime 74310048-CCD2-r 2016-02-13 133.4 s ksb_160213_040436_ooi_r_ls9.fits.fz 107.69218 +41.63893 [6.2, 0.7]
   mosaic 3106316-CCD1-z 2017-02-03 250.1 s k4m_170203_051656_ooi_zd_ls9.fits.fz 110.16453 +41.55168 [3.9, 0.6]
   90prime 77980077-CCD4-r 2017-02-14 230.2 s ksb_170214_043324_ooi_r_ls9.fits.fz 109.90566 +41.53063 [4.0, 0.6]
   90prime 78320043-CCD1-r 2017-03-20 110.5 s ksb_170320_025939_ooi_r_ls9.fits.fz 109.43151 +41.35442 [4.0, 0.5]
```
(name, date, exposure, file, predicted RA and Dec at mid-exposure, one sigma E and N in arcsec)

**Measure.** The CCD image from the viewer (`image-data`), matched filter with a Gaussian of the seeing measured on its own stars, S/N map scaled to the spread of blank sky within 1 arcmin. Brightness tied to Pan-STARRS or Legacy Surveys stars on the CCD. Search region: the ellipse of 2.45 sigma (95%) of the 400 orbits, plus 1.0 arcsec on every side for the star tie and the formal errors.
**An exposure is deep enough** if at least 50% of 200 planted sources (r 22.4, g 23.2, z 22.0) come out at S/N 5 or more within 1.5 arcsec. Otherwise it does not count, in either direction.
**A night passes** if in a deep enough exposure (1) the highest peak in the region has S/N 5 or more; (2) it is star-like: width within 0.7 to 1.4 times that of the stars, not a cosmic ray, 5 pixels or more; (3) the same place has S/N under 3.5 in at least two exposures of other nights that are as deep (or there is no source within 1.0 arcsec in the Legacy Surveys catalogue to 1 mag fainter); (4) at most 2% of 200 shifted regions of the same shape on the same CCD pass (1) to (3).
**A13 is "confirmed from the ground on single nights"** if two or more nights pass and one orbit fits TESS, ZTF and all passing places, with every place within 0.5 arcsec. All eight exposures are reported, also the misses. After two passes the orbit is fitted again and the other nights are predicted anew; those new places are written down before the second look.

## Result, 16:22 UTC (`results/A13_single_log.txt`)
The list has nine exposures on eight nights (the rule text says eight exposures). **Four nights pass all clauses:** 4 Feb 2016 (r, S/N 9.2), 13 Feb 2016 (r, 11.1), 14 Feb 2017 (r, 8.8), 20 Mar 2017 (r, 10.7); shifted regions passing 0, 3, 0 and 0 of 200.

| Night | Result |
|---|---|
| 24 Nov 2015, 2 exposures | the second has S/N 13.5, z 22.0, star-like, empty on other nights, but 12 of 200 shifted regions pass as well (limit 4): **does not pass**. The first has a brighter non-stellar peak in the region (S/N 39, no width): does not pass |
| 26 Jan 2016 | a fixed star of z 19.8 lies in the region: does not pass |
| 6 Feb 2016 | not deep enough (18% of planted sources found): does not count |
| 3 Feb 2017 | a bright fixed source lies in the region: does not pass |

## Orbit from the four passes, and rule for the second look, 16:26 UTC, before the second look
One orbit fits the four nights with ZTF and TESS: residuals 0.10, 0.03, 0.04 and 0.03 arcsec, chi-square 0.7 for 8 numbers (errors 0.1 arcsec or more), prior 2.4 for 6. a 68.77 +- 0.02, e 0.5350 +- 0.0002, i 19.108, node 27.358, q 31.976 +- 0.002, r 37.576 au (Jan 2020, heliocentric; `results/A13_ground4.json`).
The other exposures are measured again at the new places, same code and clauses, with a search region of 0.6 arcsec around the place (the first region was up to 28 x 6 arcsec). A pass now is a detection at a place known beforehand to 0.1 arcsec. The offsets of the first look at 24 Nov 2015 (second exposure) were seen before this was written, so that exposure is **not blind** and will be marked so.
```
   mosaic 151124084104-CCD3-z 2015-11-24 118.1 s k4m_151124_084104_ooi_zd_ls9.fits.fz 109.74253 +41.37836 [0.1, 0.1]
   mosaic 151124084729-CCD1-z 2015-11-24 118.1 s k4m_151124_084729_ooi_zd_ls9.fits.fz 109.74245 +41.37840 [0.1, 0.1]
   mosaic 64234-CCD2-z 2016-01-26 86.1 s k4m_160126_063207_ooi_zd_ls9.fits.fz 108.12675 +41.66668 [0.1, 0.1]
   90prime 74240061-CCD3-g 2016-02-06 231.6 s ksb_160206_045351_ooi_g_ls9.fits.fz 107.84846 +41.65605 [0.1, 0.1]
   mosaic 3106316-CCD1-z 2017-02-03 250.1 s k4m_170203_051656_ooi_zd_ls9.fits.fz 110.16309 +41.55193 [0.1, 0.0]
```

## Result of the second look, 16:28 UTC (`results/A13_second_look.json`)
| Exposure | S/N | Offset from the place written before, E and N, arcsec | Shifted regions passing | Verdict |
|---|---|---|---|---|
| 24 Nov 2015 08:41 z | 7.1 | -0.10, +0.02 | 1/200 | passes |
| 24 Nov 2015 08:47 z | 13.4 | +0.03, +0.07 | 2/200 | passes (not blind) |
| 26 Jan 2016 z | 9.5 | -0.01, +0.07 | 0/200 | passes |
| 6 Feb 2016 g | - | - | - | not deep enough (24%), does not count |
| 3 Feb 2017 z | 7.0 | -0.12, +0.05 | 0/200 | passes |

With the first look: **eight places on seven nights, November 2015 to March 2017.** One orbit takes all of them with ZTF and TESS: largest residual 0.09 arcsec, chi-square 2.7 for 16 numbers. a 68.776 +- 0.014, e 0.5351 +- 0.0001, i 19.108, node 27.358, q 31.975 +- 0.002 au (`results/A13_ground8.json`).

## Rule for CFHT MegaCam, 16:28 UTC, before any of these images was fetched
The CADC list has these exposures near the path at the right time (centre within the camera; some may miss it by a gap):
```
2228737 2017-11-17 u.MP9302 80 s 58074.486184 RA 114.37344 Dec +40.98114 1 sigma 0.11 x 0.03"
2228768 2017-11-17 CaHK.MP9303 200 s 58074.578748 RA 114.37223 Dec +40.98196 1 sigma 0.11 x 0.03"
2228769 2017-11-17 CaHK.MP9303 200 s 58074.581612 RA 114.37220 Dec +40.98199 1 sigma 0.11 x 0.03"
2228779 2017-11-17 u.MP9302 80 s 58074.608737 RA 114.37185 Dec +40.98223 1 sigma 0.11 x 0.03"
2229185 2017-11-22 r.MP9602 153 s 58079.513710 RA 114.30389 Dec +41.02588 1 sigma 0.11 x 0.03"
2229186 2017-11-22 r.MP9602 147 s 58079.515928 RA 114.30385 Dec +41.02590 1 sigma 0.11 x 0.03"
2229193 2017-11-22 r.MP9602 131 s 58079.530543 RA 114.30363 Dec +41.02603 1 sigma 0.11 x 0.03"
2229463 2017-11-23 r.MP9602 30 s 58080.485117 RA 114.28901 Dec +41.03444 1 sigma 0.11 x 0.03"
2229464 2017-11-23 r.MP9602 30 s 58080.485947 RA 114.28900 Dec +41.03445 1 sigma 0.11 x 0.03"
2229465 2017-11-23 r.MP9602 300 s 58080.488338 RA 114.28896 Dec +41.03447 1 sigma 0.11 x 0.03"
2229709 2017-11-24 r.MP9602 163 s 58081.479498 RA 114.27329 Dec +41.04317 1 sigma 0.11 x 0.03"
2229716 2017-11-24 r.MP9602 137 s 58081.550442 RA 114.27212 Dec +41.04378 1 sigma 0.11 x 0.03"
2229723 2017-11-24 r.MP9602 132 s 58081.565175 RA 114.27188 Dec +41.04391 1 sigma 0.11 x 0.03"
2229724 2017-11-24 r.MP9602 121 s 58081.567122 RA 114.27185 Dec +41.04393 1 sigma 0.11 x 0.03"
2240458 2018-01-16 u.MP9302 80 s 58134.389035 RA 112.96311 Dec +41.37663 1 sigma 0.08 x 0.03"
2240964 2018-01-18 u.MP9302 80 s 58136.388354 RA 112.90574 Dec +41.38164 1 sigma 0.08 x 0.03"
2241150 2018-01-19 u.MP9302 80 s 58137.386432 RA 112.87720 Dec +41.38388 1 sigma 0.08 x 0.03"
2334145 2018-11-13 CaHK.MP9303 200 s 58435.626906 RA 116.72700 Dec +40.69719 1 sigma 0.10 x 0.04"
2334549 2018-11-15 CaHK.MP9303 200 s 58437.619957 RA 116.70755 Dec +40.71550 1 sigma 0.10 x 0.04"
```
The r exposures of 22 to 24 November 2017 are measured with the same code, the same clauses and a region of 0.6 arcsec. "Empty on other nights" uses the Legacy Surveys exposures of that place. The u and CaHK exposures are not opened: r - u of such an object is about 2 to 3 mag, too faint for 80 to 200 s. A night passes if one of its exposures passes; a deep enough exposure without a source is a miss and is reported.

## Result, CFHT, 16:34 UTC (`results/A13_cfht.json`)
Four of the eight r exposures hold the place on a CCD; the others miss it (gap or outside the camera). **All four pass:** 23 Nov 2017 S/N 14.7, 16.8 and 36.9 (30, 30 and 300 s), 24 Nov 2017 S/N 40.1. Offsets from the pushed places, one shift per CCD as star tie: at most 0.10 arcsec, except 24 November (0.33 arcsec north). Shifted regions passing: 0, 0, 3 and 1 of 200.
**A change made after the look:** the star tie of the CFHT frames was one shift, as for the others. On the CCD of 24 November the stars scatter by 0.28 arcsec around that. A linear tie did not cure it (0.34), a cubic one did (0.005 arcsec, 90 stars) and moved the place by 0.27 arcsec onto the orbit. All four CFHT places use the cubic tie. The verdicts "passes" do not depend on it: S/N and region were taken with the first tie. Without CFHT the orbit is the same within its errors.

**Final: twelve places on nine nights, 24 November 2015 to 24 November 2017.** One orbit with ZTF 2019 to 2021 and TESS: chi-square 6.4 for 24 numbers, largest residual 0.11 arcsec (`results/A13_orbit_final.json`).
