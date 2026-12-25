# Blind measurement of 33 places: result of session second-2

**Status in one line:** 33 places in public CFHT and DECam images were measured blind. 12 are labelled "seen", 10 "not seen", 7 "not usable", 4 "not measured". At 6 of the 7 "not usable" places a clear point source is in the image and only a mask rule failed. Made by an AI program (Claude). **No astronomer has checked this work.** Nothing was sent to anyone. One image is never a discovery.

Written 25 December 2026. The rules are in `RULES.md` (pushed 01:42 UTC, before any image was opened). The locked file `positions.json` was pushed at 02:02 UTC by the machine's clock (commit c206c0b). Changes after the lock: see the last section.

## What "seen" means here
A point source of S/N 5 or more lies within 3 arcsec of the given place in this one image, has the shape of the stars, is not a Gaia star, passes the pixel rules, and is absent in the images of other nights that are named in `positions.json`. It does not say what the source is. This session did not know which places are controls and did not compute the place of any known or reported object.

## Table of all 33 places
"False peak" is the share of random places on the same chip where a source this strong lies inside 3 arcsec. Real faint stars and galaxies count in it, so it is not a noise number. The noise-only number (sign-flipped map) is in `positions.json` where it was made; it is 0.00 to 0.01 for every place labelled "seen". Where a source is there but a rule failed, the table gives the position of that source; in `positions.json` it stands under `failed_source`, and the main position is empty.

| id | image | label | S/N | false peak | RA (deg) | Dec (deg) | err RA, Dec (arcsec) | middle of exposure (UTC) | mag | from given place (arcsec) |
|---|---|---|---|---|---|---|---|---|---|---|
| M01 | DECam 1320908 N18 | seen | 14.0 | 0.095 | 351.6814475 | -19.0755410 | 0.097, 0.081 | 2024-08-24T09:13:18.2 | 21.49 i | 1.01 |
| M02 | DECam 960161 S26 | not seen | 2.4 | 0.649 | - | - | -, - | 2021-01-26T05:33:30.2 | -  | - |
| M03 | DECam 289885 N19 | not usable (source there, rule failed) | 10.2 | 0.065 | 163.6848496 | -4.6016119 | 0.105, 0.098 | 2014-03-05T06:10:55.0 | 23.27 g | 1.48 |
| M04 | DECam 414278 N14 | seen | 5.4 | 0.095 | 162.1544949 | -6.7531704 | 0.129, 0.178 | 2015-02-25T09:05:17.0 | 22.64 r | 1.92 |
| M05 | DECam 289629 N19 | not usable (source there, rule failed) | 14.4 | 0.048 | 163.7261158 | -4.6100493 | 0.070, 0.066 | 2014-03-04T03:43:38.1 | 23.25 g | 1.31 |
| M06 | DECam 193623 N20 | not seen | 4.0 | - | - | - | -, - | 2013-04-03T04:31:15.5 | -  | - |
| M07 | DECam 420185 N1 | not seen | 2.1 | - | - | - | -, - | 2015-03-10T04:27:45.7 | -  | - |
| M08 | DECam 289711 N19 | not usable (source there, rule failed) | 11.1 | 0.072 | 163.7187666 | -4.6085916 | 0.078, 0.093 | 2014-03-04T08:23:39.8 | 23.26 g | 1.16 |
| M09 | CFHT 789146p | seen | 17.5 | 0.104 | 134.8680991 | -3.8197284 | 0.032, 0.032 | 2005-04-15T06:01:35.3 | 23.14 i | 0.57 |
| M10 | DECam 420185 N1 | seen | 9.5 | 0.035 | 161.6571699 | -6.6567376 | 0.075, 0.075 | 2015-03-10T04:27:45.7 | 22.00 i | 1.40 |
| M11 | DECam 286349 S5 | not seen (source there, rule failed) | 5.5 | 0.058 | 164.2041693 | -4.6960520 | 0.204, 0.157 | 2014-02-19T06:34:24.2 | 22.77 g | 0.50 |
| M12 | CFHT 1534609p | not usable (source there, rule failed) | 12.9 | 0.011 | 166.2366861 | -0.5817145 | 0.245, 0.134 | 2012-03-28T07:25:40.6 | 22.90 r | 1.19 |
| M13 | DECam c4d_150308_025451 N10 | not measured | - | - | - | - | -, - | - | -  | - |
| M14 | CFHT 789146p | not seen | 1.9 | - | - | - | -, - | 2005-04-15T06:01:35.3 | -  | - |
| M15 | CFHT 789147p | not usable | - | - | - | - | -, - | 2005-04-15T06:13:48.8 | -  | - |
| M16 | DECam 193623 N20 | seen | 7.2 | 0.135 | 164.4032600 | -2.3849636 | 0.091, 0.091 | 2013-04-03T04:31:15.5 | 22.62 z | 1.09 |
| M17 | DECam 1320909 S29 | seen | 13.4 | 0.073 | 351.6813263 | -19.0755776 | 0.094, 0.088 | 2024-08-24T09:15:19.3 | 21.52 i | 0.48 |
| M18 | DECam 862902 N3 | seen | 8.3 | 0.059 | 150.5845273 | -15.1981865 | 0.093, 0.108 | 2019-06-06T23:08:52.3 | 22.78 g | 1.33 |
| M19 | DECam 286349 S5 | not seen | 2.7 | - | - | - | -, - | 2014-02-19T06:34:24.2 | -  | - |
| M20 | DECam 289670 N19 | not usable (source there, rule failed) | 13.5 | 0.060 | 163.7226991 | -4.6093762 | 0.068, 0.074 | 2014-03-04T05:54:16.1 | 23.17 g | 1.25 |
| M21 | CFHT 1534610p | not seen (source there, rule failed) | 5.7 | 0.033 | 166.2322023 | -0.5786320 | 0.458, 0.169 | 2012-03-28T07:31:28.9 | 23.68 r | 0.22 |
| M22 | DECam c4d_150308_025451 N10 | not measured | - | - | - | - | -, - | - | -  | - |
| M23 | DECam 1320908 N18 | not seen | 3.7 | 0.229 | - | - | -, - | 2024-08-24T09:13:18.2 | -  | - |
| M24 | DECam 420184 N1 | seen | 7.2 | 0.072 | 161.6571895 | -6.6567119 | 0.084, 0.075 | 2015-03-10T04:26:46.6 | 22.27 i | 0.87 |
| M25 | DECam 1320909 S29 | not seen | 2.0 | 0.532 | - | - | -, - | 2024-08-24T09:15:19.3 | -  | - |
| M26 | DECam 289797 N19 | seen | 7.4 | 0.085 | 163.6922997 | -4.6031536 | 0.160, 0.185 | 2014-03-05T01:25:40.8 | 23.36 g | 1.31 |
| M27 | DECam c4d_150308_025752 N10 | not measured | - | - | - | - | -, - | - | -  | - |
| M28 | DECam 414278 N14 | not seen | 2.5 | - | - | - | -, - | 2015-02-25T09:05:17.0 | -  | - |
| M29 | DECam c4d_150308_025752 N10 | not measured | - | - | - | - | -, - | - | -  | - |
| M30 | CFHT 1534610p | seen | 11.4 | 0.004 | 166.2364913 | -0.5816677 | 0.237, 0.103 | 2012-03-28T07:31:28.9 | 22.95 r | 1.00 |
| M31 | DECam 960161 S26 | seen | 17.6 | 0.086 | 149.0639036 | -22.1226643 | 0.036, 0.042 | 2021-01-26T05:33:30.2 | 21.74 i | 1.46 |
| M32 | DECam 289843 N19 | not usable (source there, rule failed) | 16.7 | 0.043 | 163.6883763 | -4.6023691 | 0.061, 0.069 | 2014-03-05T03:56:17.5 | 22.99 g | 1.46 |
| M33 | CFHT 789147p | seen | 13.7 | 0.096 | 134.8680509 | -3.8196492 | 0.034, 0.034 | 2005-04-15T06:13:48.8 | 23.34 i | 1.03 |

Counts: seen 12 (M01, M04, M09, M10, M16, M17, M18, M24, M26, M30, M31, M33); not seen 10 (M02, M06, M07, M11, M14, M19, M21, M23, M25, M28); not usable 7 (M03, M05, M08, M12, M15, M20, M32); not measured 4 (M13, M22, M27, M29). No place got the label "weak".

## Places that need a second look by a person
1. **M03, M05, M08, M20, M32 (DECam g, 4 and 5 March 2014): "not usable" only by the letter of rule 5.** Each holds a point source of S/N 10 to 17, g 23.0 to 23.3, with the shape of the stars, absent on two deep-enough other nights and in the Legacy DR10 stack. The data-quality image of the pipeline marks the pixels of each source with the value 128. The Legacy Surveys documentation names this bit as a flag for pixels that differ between exposures. The pixel values under it are real. Rule 5 says "no masked pixel inside 1 FWHM" and was written before this was known, so the label stays "not usable" and the positions are given under `failed_source`. Without that mask value all five would be "seen". M26 is in the same series, has no flag, and is "seen".
2. **M04 (DECam r, 25 February 2015): "seen", but the label depends on how rule 4 is read.** S/N is 5.4, just above the limit. The Legacy DR10 r stack shows S/N 7.2 within 1 arcsec. That stack contains this exposure and three more of the same night. The reading that such a stack cannot fail a place alone was written in the header of `code/decamA_measure.py` (commit b6faec7) before any image was opened, so it is used here. By the strict reading of `RULES.md` the label would be "not seen"; the worker that measured M04 chose the strict reading and the lead changed it before the lock. Two deep-enough single exposures of other nights (2016, 2018) show nothing (S/N 1.7 and 1.8). The source also shows in two more exposures of the same night (S/N 5.0 and 5.5).
3. **M12 (CFHT, 2012): "not usable".** A trailed source of S/N 12.5 is there, absent on other nights, but a masked column crosses its trail. Its position may be off along the trail.
4. **M30 (CFHT, 2012): "seen" with a weak tie.** The header position is off by 38 arcsec because the telescope followed a moving target. The tie to Gaia has fewer than 10 stars (6 in the locked file), which the rules name as a doubt. Errors are 0.25 and 0.13 arcsec.
5. **M09 (CFHT, 2005): "seen", but the pixel test of rule 5 was narrowed after a number was seen.** The first test used the whole 25-pixel stamp and found one pixel 7.6 sigma high, 8.8 pixels from the source (FWHM 4.1 pixels). The test was then limited to the footprint of the star shape, and M09 passes. With the first test M09 would be "not usable". The reader should weigh this.
6. **M15 (CFHT, 2005): "not usable".** The given place falls about 1 arcsec outside the chip edge by the Gaia tie.
7. **M11 and M21: a source is there, and a source shows at the same place on other nights**, so rule 4 fails: "not seen". For M11 see the review below: the fixed source is much fainter than what is in the image, so M11 may hold something more.
8. **M18:** a fixed star lies about 3 arcsec from the source and was not fitted at the same time.

## Not measured: M13, M22, M27, M29 (DECam VR, 8 March 2015)
No image could be fetched. `astroarchive.noirlab.edu` is closed by the network settings of this machine (connection reset; left alone after two tries). The Data Lab image services listed nothing at this place. The Legacy Surveys viewer holds no exposure there. Nothing can be said about these four places.

## Differences between places of the same night (from the locked numbers, worked out after the lock)
These are differences of measured positions only. No orbit and no ephemeris was used.

| pair | minutes apart | RA difference (arcsec) | Dec difference (arcsec) | rate (arcsec per hour) |
|---|---|---|---|---|
| M01 to M17 | 2.0 | -0.41 ± 0.14 | -0.13 ± 0.12 | 12.9 |
| M24 to M10 | 1.0 | -0.07 ± 0.11 | -0.09 ± 0.11 | 7.1 |
| M09 to M33 | 12.2 | -0.17 ± 0.05 | +0.29 ± 0.05 | 1.6 |
| M12 to M30 | 5.8 | -0.70 ± 0.34 | +0.17 ± 0.17 | 7.5 |
| M05 to M20 | 130.6 | -12.26 ± 0.10 | +2.42 ± 0.10 | 5.7 |
| M20 to M08 | 149.4 | -14.11 ± 0.10 | +2.82 ± 0.12 | 5.8 |
| M26 to M32 | 150.6 | -14.08 ± 0.17 | +2.82 ± 0.20 | 5.7 |
| M32 to M03 | 134.6 | -12.66 ± 0.12 | +2.73 ± 0.12 | 5.8 |

- The four pairs of March 2014 give the same rate and direction on both nights. Five of those six positions come from sources labelled "not usable" (mask value 128).
- The rates of the pairs that are 1 to 6 minutes apart are not well measured: the differences are 1 to 3 times their errors. The M01 to M17 difference is 3 times its error in RA; seeing was 1.6 arcsec.
- Whether these rates fit an object of the outer solar system was not judged here.

## How it was measured
- **Three parts, three codes.** CFHT (7 places) and 15 DECam places were measured by two subagents, 11 DECam places by the lead. All were blind. Code: `code/cfht_*.py`, `code/decamB_*.py`, `code/decamA_*.py`, `code/merge.py`. The measuring code of branch `second-1` was not used, also not as a check.
- **Star shape:** DECam: Moffat shape from Gaia stars of the same chip (lead: elliptical; worker: round). CFHT: shape built from stars of the cutout; for the 2012 images this is a trail about 5.4 to 5.9 arcsec long, built from only 4 and 6 stars.
- **Tie to Gaia DR3** at the date of the image: DECam 81 to 266 stars per chip, order 2 or 3, leave-one-out scatter 0.01 to 0.05 arcsec. CFHT 2005: 26 and 17 stars. CFHT 2012: 5 and 6 stars (doubt, see above).
- **Time (middle of exposure, UTC):** DECam: primary header `DATE-OBS` (start; equal to `MJD-OBS`; `TIMESYS` is UTC) plus half of `EXPTIME`. `OPENSHUT` is 0.03 to 0.05 s later and was not used. CFHT: `MJD-OBS` (header comment: start of observation; equal to `DATE-OBS` + `UTC-OBS`) plus half of `EXPTIME`. `SHUTOPEN` and `SHUTCLOS` in these headers are blade travel times, not clock times. In the 2012 headers `UTCEND` is 347 s after the start while `EXPTIME` is 300 s; the 47 s were taken as readout. If the shutter opened late instead, the middle would be up to 47 s later. This was not settled.
- **Other nights (rule 4):** single exposures of the same camera on other nights, measured the same way; the Legacy Surveys DR10 stack image or catalog; the Pan-STARRS DR2 stack catalog (catalog only). The images are named for each place in `positions.json`. For the 2012 CFHT places only two other CFHT nights exist (12 and 13 February 2013, 21 hours apart) plus the stack.
- **Magnitudes:** zero point from Pan-STARRS DR2 mean star magnitudes in the same band, no color term. Rough numbers.
- **Stamps:** `parts/decamA_stamps.png`, `parts/decamB_stamps.png`, `parts/cfht_stamps.png`.

## Faults found in the work and what was done
- The lead's code picked wrong columns for the star shape in its first run and stopped with an error before any place was measured. Corrected, then run.
- The lead's first lookup of the Legacy catalog asked a wrong address and gave no answer. Corrected before any catalog answer was used. The catalog found nothing within 1 arcsec of M01, M17, M18 and M31.
- One DECam worker first set pixels with mask value 128 to zero and found nothing at five places; it then kept those pixel values and reported the flag (item 1 above).
- The task text said "up to two subagents"; two measured and a third (the reviewer) started after they had ended.

## Not checked
- No planted copies at the CFHT places; their centroid errors are from a formula. The width range from planted copies was not made for M21.
- The depth of the Legacy stack was estimated roughly from the cutout scatter. Pan-STARRS stack images could not be fetched for the CFHT places.
- Colour between bands is not known, so "deep enough" for another band is a guess.
- The ties were not checked against a second catalog. Parallax of the Gaia stars was not applied (small for these faint stars).
- No fit of two sources at once where a neighbour is near (M18, M08).
- Whether the sources are known objects. That was forbidden by the task until the lock and was not done after it either.
- The "false peak" numbers of the three codes are not made in the same way (see the notes in each entry).

## Seen by accident
- The headers of the 2012 CFHT exposures and the CADC list give the target name "K12E10S-N000". It looks like a packed name of the object the telescope followed. It was not looked up.
- The Legacy Surveys exposure pages carry links to look-ups at JPL and the Minor Planet Center. They were not followed.
- The list shows pairs and series of exposures of the same night. That is a hint about which places belong together.
- After the lock the lead read `CORRECTIONS.md` on branch `checker` (state of 24 December, 20:36 UTC) and found nothing on this task. No other branch was opened.

## Hosts
Closed by the network settings: `astroarchive.noirlab.edu`. No answer or error page: `vizier.cds.unistra.fr`, `tapvizier.cds.unistra.fr`, `datalab.noirlab.edu/tap`. Used: CADC, Legacy Surveys viewer, ESA Gaia archive (several 503, retried with waits), MAST Pan-STARRS catalog and image server. No server was asked more than four times at once by this session's plan; nothing was sent, no account was used.

## Review
A reviewer on the Opus model chose 19 places itself and measured them with other code (aperture sums, moment centroid, its own tie to Gaia) before it opened the session's numbers. Its file \`review/own_numbers.json\` (sha256 c8d671fc...0a297, full value in \`review/REVIEW.md\`) was written at about 02:24 UTC, then it compared. Full text: \`review/REVIEW.md\`. In short:
- **11 places with a source:** same source in all 11. Positions differ by 0.019 arcsec per axis (root mean square); the largest is 0.057 arcsec (M33, Dec, 1.7 times the session's stated error, so that error may be too small). Times agree to 0.1 s. Magnitudes differ by -0.05 to +0.12. Both use the same pixels and the same Gaia stars, so this agreement does not prove the size of the true errors.
- **8 places without a source that counts:** the same verdict in 7. At M15 the reviewer's code missed that the place is off the chip; the reviewer says the session's "not usable" is right.
- **Labels that differ:** M03 (reviewer "seen"; it did not count mask value 128 as a defect; the session keeps rule 5 as written). M04 (reviewer S/N 4.3, "weak"; session 5.4, "seen"). The reviewer's S/N is lower in 10 of 11 places, by a factor of 1.24 in the middle, as expected for aperture sums. **M04 is a narrow call.**
- **M11:** both say "not seen" under rule 4. The reviewer adds that the fixed source near by is much fainter (g about 24.2 to 24.5) than the source in the image (g about 22.8) and 0.45 arcsec away, and that a source of like brightness shows in two more exposures of the same night, displaced. So the image at M11 is probably not empty; the label follows the rule and stays.
- **Not repeated by the reviewer:** 14 places, among them all three in the trailed CFHT images of 2012 (M12, M21, M30), M17, and the other four of the March 2014 series with mask value 128 (M05, M08, M20, M32).

## Changes after the lock
None to `positions.json`. Notes:
- 25 December 2026, after the lock: the CFHT worker's last report gives slightly different numbers for M30 and M12 than the locked file (M30: 166.2364913, -0.5816677, 9 tie stars; M12: 166.2366861, -0.5817145), about 0.02 arcsec away. The locked file holds the earlier run. The difference is far inside the stated errors and the locked numbers stand.
- 25 December 2026, after the review: no label was changed. The review's remarks on M04, M11 and M33 are added above as doubts.
