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
