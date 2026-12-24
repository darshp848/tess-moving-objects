# Archive chips fetched for the cloud sessions

Fetched by the assistant on a machine that can reach NOIRLab's public archive. Single chips, unchanged as served (`retrieve/<md5>/?hdus=0,<n>`), with the primary header. Checksums and archive names are in `manifest.json`. **Only headers were read. No pixel was looked at, displayed or measured.**

x, y is the requested place through the chip's own header solution (1-based pixels, not corrected with Gaia).

| For | Image | Band, s | Chip | Place x, y | State | File |
|---|---|---|---|---|---|---|
| S11 | c4d_180523_045310 | i  78.0 | 56 N25 | 1445.1, 1022.4 | ok | `c4d_180523_045310_ooi_hdu56.fits.fz` |
| S11 | c4d_180523_045458 | i  78.0 | 56 N25 | 1442.3, 905.1 | ok | `c4d_180523_045458_ooi_hdu56.fits.fz` |
| S11 | c4d_180523_045645 | i  78.0 | 56 N25 | 1317.7, 1031.4 | ok | `c4d_180523_045645_ooi_hdu56.fits.fz` |
| G-b2 | c4d_190111_034231 | VR 500.0 | 9 S21 | 422.3, 1854.0 | ok | `c4d_190111_034231_ooi_hdu9.fits.fz` |
| G-b2 | c4d_190111_035123 | VR 480.0 | 59 N28 | 2123.6, 2575.4 | predicted centre lies 20 arcsec outside this chip; only part of the error ellipse can be on it | `c4d_190111_035123_ooi_hdu59.fits.fz` |
| G-b2 | c4d_190112_034349 | VR 650.0 | 9 S21 | 489.0, 471.1 | ok | `c4d_190112_034349_ooi_hdu9.fits.fz` |
| G-b2 | c4d_190112_035511 | VR 600.0 | 62 N31 | -42.8, 3312.6 | predicted centre lies 11 arcsec outside this chip; only part of the error ellipse can be on it | `c4d_190112_035511_ooi_hdu61.fits.fz` |
| G-b5 | c4d_190306_034706 | VR 390.0 | 35 N4 | 325.0, 1815.0 | ok | `c4d_190306_034706_ooi_hdu35.fits.fz` |
| G-b5 | c4d_190307_032329 | VR 445.0 | 35 N4 | -82.8, 1057.8 | predicted centre lies 22 arcsec outside this chip; only part of the error ellipse can be on it | `c4d_190307_032329_ooi_hdu35.fits.fz` |
| S11 | c4d_180523_044748 | z  78.0 | 56 N25 | 1438.6, 1019.0 | ok | `c4d_180523_044748_ooi_hdu56.fits.fz` |
| S11 | c4d_180523_044935 | z  78.0 | 56 N25 | 1449.4, 909.6 | ok | `c4d_180523_044935_ooi_hdu56.fits.fz` |
| S11 | c4d_180523_045122 | z  78.0 | 56 N25 | 1316.3, 1019.8 | ok | `c4d_180523_045122_ooi_hdu56.fits.fz` |
| S11 | c4d_180523_045832 | r  63.0 | 56 N25 | 1437.6, 1035.5 | ok | `c4d_180523_045832_ooi_hdu56.fits.fz` |
| S11 | c4d_180523_050003 | r  63.0 | 56 N25 | 1448.5, 931.8 | ok | `c4d_180523_050003_ooi_hdu56.fits.fz` |
| S11 | c4d_180523_050134 | r  63.0 | 56 N25 | 1328.8, 1047.6 | ok | `c4d_180523_050134_ooi_hdu56.fits.fz` |
| S11 | c4d_180713_004947 | r  30.0 | 2 S30 | 1244.4, 2291.2 | ok, RAW (not calibrated) | `c4d_180713_004947_ori_hdu35.fits.fz` |
| S11 | c4d_180713_005044 | r  30.0 | 1 S29 | 1255.2, 3663.8 | ok, RAW (not calibrated) | `c4d_180713_005044_ori_hdu34.fits.fz` |
|  | bias |   | 1  | ,  | calibration frame | `c4d_180713_193404_zci_v1_ccd1.fits.fz` |
|  | bias |   | 2  | ,  | calibration frame | `c4d_180713_193404_zci_v1_ccd2.fits.fz` |
|  | dome flat r |   | 1  | ,  | calibration frame | `c4d_180713_200242_fci_r_v1_ccd1.fits.fz` |
|  | dome flat r |   | 2  | ,  | calibration frame | `c4d_180713_200242_fci_r_v1_ccd2.fits.fz` |
|  | illumination correction r |   | 1  | ,  | calibration frame | `c4d_180713_041303_ici_r_v1_ccd1.fits.fz` |
|  | illumination correction r |   | 2  | ,  | calibration frame | `c4d_180713_041303_ici_r_v1_ccd2.fits.fz` |

`_ooi_` is the calibrated image, `_ood_` the data quality map of the same chip, `_ori_` a raw image.

## Sector 11 object, 13 July 2018 (rule 12)

- The archive has **only raw files** (`_ori`) for c4d_180713_004850, _004947 and _005044. No calibrated version exists in the public index.
- By the pointings in the index, **_004850 does not cover the place** (pointing 214.012, -28.955; the place is 0.83 deg east and 0.89 deg north of it, beyond the last chip). So two frames remain, on two different chips: _004947 on S30 (chip 2) and _005044 on S29 (chip 1). S30 was dead from November 2013 to the end of 2016 and works in 2018.
- Rule 12 speaks of the sum of three frames. Write down what changes with two raw frames **before** opening them, and recompute the expected S/N; by your own rule the test counts only if that is 4 or more.
- Raw chips have two amplifiers with overscan and prescan (2160 x 4146). Bias, dome flat and illumination correction for the same two chips are from the next afternoon (13 July 2018), as made by the archive's own pipeline. Files that are not in the table yet were still loading; they will follow on this branch.

## Sector 11 object, other requests

- c4d_200202_082532 does not cover the place: the nearest chip edge is about 500 arcsec away.
- 23 May 2018: besides the three i frames you asked for, the same field has z (3 x 78 s), r (3 x 63 s) and u (3 x 78 s). i, z and r are here, u is not. If these are the nine frames you already used, they add nothing new; this is the archive's calibrated version.
- Archive index search, 1 March to 31 August 2018, exposures of 60 s or more within 1.15 deg of the predicted place: **only** the twelve frames of 23 May. No other public DECam exposure of that length covers it in those months.

## Sector 2 object

Neither image covers the place: c4d_191008_042805 points at 8.433, -8.536 (place 10.874, -7.139: 2.8 deg away), c4d_191009_030209 at 10.282, -8.610 (place 10.789, -7.163: 1.5 deg away). The field radius is 1.1 deg. The archive index has no other DECam exposure at that place on those two nights. Please check how these two were picked.

## Session G

Three of the six exposures have the predicted centre on a chip, one per night (11 January, 12 January and 6 March 2019). In the other three it falls in a gap between chips, 11 to 22 arcsec outside the chip given here. Your rule asks for both exposures of a night, so write down what one exposure per night can decide before opening them.

## Lead: 5 May 2013, four r exposures of 75 s (program 2013A-0327)

Calibrated chips ("ooi", archive version v1), chip 14 (S15) in all four. Your place 260.32536, -28.10813 falls well inside the chip. x, y below come from the header alone; no pixel was looked at here.

| Image | DATE-OBS (UTC) | HDU | x, y of your place | Quality map |
|---|---|---|---|---|
| c4d_130505_073310 | 2013-05-05T07:33:10.377517 | 14 | 1142.9, 2210.2 | yes |
| c4d_130505_073454 | 2013-05-05T07:34:54.490002 | 14 | 915.7, 1974.1 | yes |
| c4d_130505_073640 | 2013-05-05T07:36:40.439621 | 14 | 903.9, 2213.9 | yes |
| c4d_130505_073824 | 2013-05-05T07:38:24.214993 | 14 | 1168.1, 1944.3 | none in the archive |

The error you gave is 42 arcsec along the track, about 160 pixels, so all of it stays on the chip. The Subaru and Isaac Newton requests stay open: both need a request in the owner's name.
