# Blind review of session second-2

25 December 2026. An AI program (Claude, Opus model) made this review. **No astronomer has checked it.** Nothing was sent to anyone.

## What was done
- The reviewer chose 19 of the 33 places and measured them with its own code (`review/code/`). It had not opened the session's numbers, code or stamps.
- Its numbers were written to `own_numbers.json` first (about 02:24 UTC). Only then was `positions.json` opened.
- sha256 of `own_numbers.json`: `c8d671fcaa282424a9e4725d6bba283251cad5fb88bef2924d8196550d70a297`. A first version was replaced a minute earlier, also before `positions.json` was opened, to correct one sentence and add three same-night checks for M04. No measured number was changed by that.
- Method: aperture photometry with a sky ring. S/N is the flux over the scatter of the same aperture at up to 400 blank places near by. The position is a moment centroid with a Gaussian window. The tie to Gaia DR3, moved to the date, is the reviewer's own. Magnitudes come from Pan-STARRS DR2 stars. The session used a star-shape fit.
- Time: DECam `DATE-OBS`, CFHT `DATE-OBS` + `UTC-OBS`, each plus half of `EXPTIME`.

## Places with a source in the image (11)
Differences are reviewer minus session. Errors are RA, Dec in arcsec.

| Place | Session label | Reviewer label | S/N session | S/N reviewer | dRA cos Dec (arcsec) | dDec (arcsec) | Session errors | Reviewer errors | dTime (s) | dMag |
|---|---|---|---|---|---|---|---|---|---|---|
| M01 | seen | seen | 14.0 | 11.3 | +0.006 | -0.006 | 0.097, 0.081 | 0.095, 0.095 | +0.03 | +0.02 |
| M03 | not usable | seen | 10.2 | 8.2 | -0.037 | +0.002 | 0.105, 0.098 | 0.091, 0.092 | +0.07 | +0.04 |
| M04 | seen | weak | 5.4 | 4.3 | +0.026 | -0.028 | 0.129, 0.178 | 0.194, 0.194 | +0.09 | +0.12 |
| M09 | seen | seen | 17.5 | 12.6 | -0.013 | +0.003 | 0.032, 0.032 | 0.039, 0.039 | -0.03 | +0.09 |
| M10 | seen | seen | 9.5 | 9.5 | -0.000 | -0.004 | 0.075, 0.075 | 0.069, 0.069 | +0.04 | -0.05 |
| M11 | not seen (rule 4) | not seen (rule 4) | 5.5 | 4.7 | -0.017 | +0.020 | 0.204, 0.157 | 0.152, 0.152 | +0.06 | -0.01 |
| M16 | seen | seen | 7.2 | 6.7 | +0.012 | -0.000 | 0.091, 0.091 | 0.099, 0.099 | +0.07 | -0.03 |
| M18 | seen | seen | 8.3 | 7.3 | -0.015 | +0.014 | 0.093, 0.108 | 0.088, 0.088 | +0.01 | +0.07 |
| M24 | seen | seen | 7.2 | 5.2 | -0.014 | -0.019 | 0.084, 0.075 | 0.114, 0.114 | +0.04 | +0.10 |
| M31 | seen | seen | 17.6 | 16.0 | -0.007 | -0.003 | 0.036, 0.042 | 0.046, 0.046 | +0.01 | +0.03 |
| M33 | seen | seen | 13.7 | 10.6 | -0.002 | -0.057 | 0.034, 0.034 | 0.055, 0.054 | +0.04 | +0.05 |

The root mean square difference is 0.019 arcsec per axis. The largest is 0.057 arcsec (M33, Dec). Magnitudes differ by -0.05 to +0.12. Times agree to 0.1 s, which is the rounding of the session's times.
The two sets use the same pixels and the same Gaia stars, so their noise is shared. The small differences do not show that the true errors are this small.

## Places without a source that counts (8)

| Place | Session label | Reviewer label | Reviewer 5 sigma limit | Remark |
|---|---|---|---|---|
| M02 | not seen | not seen | 23.0 i | only a peak of S/N 3.0, 2.9 arcsec away; the stack has a fixed source there |
| M06 | not seen | not seen | 22.8 z | peak of S/N 3.7 at 3.0 arcsec, on the rim; the stack has a fixed source there |
| M07 | not seen | not seen | 22.5 i | |
| M14 | not seen | not seen | 24.2 i | |
| M15 | **not usable** | **not seen** | none | the reviewer was wrong, see below |
| M19 | not seen | not seen | 22.6 g | |
| M23 | not seen | not seen | 22.3 i | |
| M28 | not seen | not seen | 22.6 r | |

## Disagreements
1. **M15: the reviewer was wrong.** The place is off the chip: the reviewer's own pixel position is 2 pixels below the lower edge (the session says 6 pixels). The reviewer's code gave "nothing found" without an edge warning. "Not usable" is right. The limit of 24.1 in `own_numbers.json` for M15 has no meaning. The file was not changed after the comparison.
2. **M03: same source, other label.** Both find it at the same position. The session calls it not usable because the pipeline mask has value 128 there. The reviewer did not count that value as a defect. The session follows its rule 5 as written. The reviewer's reading is looser than that rule. The label says nothing against the source: the shape is like a star, and it is absent in two images of other nights (one deep enough for S/N 5, one nearly) and in the stack.
3. **M04: seen or weak.** The session has S/N 5.4, the reviewer 4.3. The limit between the labels is 5. The place depends on the way S/N is measured, so "seen" is a narrow call. The r stack shows S/N 7 at the place. That stack includes four exposures of this same night, and the reviewer finds the source in the three others too (S/N 4 to 5.6). The stack is therefore no proof of a fixed source. Of the reviewer's two other nights, one is deep enough and shows nothing (S/N 2.4 at most within 1 arcsec). The other falls a little short and shows nothing.
4. **M33: Dec differs by 0.057 arcsec**, 1.7 times the session's stated error of 0.034 and 0.9 times the two errors combined. The source is about 85 pixels from the chip edge, where the tie is poorly held. The reviewer used 10 stars and a first-order tie, the session 17 stars and second order. The session's error may be too small here. Its centroid error comes from a formula, not from planted copies. The reviewer did not find out which position is better.
5. **S/N:** the session's values are higher in 10 of 11 places, by a factor of 1.24 in the middle. A star-shape fit normally gains over an aperture, so this is expected. It moves a label only for M04.

## M11 needs a careful reading
Both label it "not seen" under rule 4. This does not mean that the image is empty. A source of g about 22.8 is there. The fixed source near by is much fainter (about 24.2 to 24.5) and lies about 0.45 arcsec east. The reviewer also finds a source of like brightness in exposures 286350 and 286351 of the same night, 0.4 and 1.4 arcsec west of the first position after 3 and 6 minutes, with errors near 0.2 arcsec. So something that is not on the sky on other nights is probably in the image. The faint fixed source may pull the measured position.

## What was not checked
- Fourteen places: M05, M08, M12, M13, M17, M20, M21, M22, M25, M26, M27, M29, M30, M32. Among them are all places in the 2012 CFHT images with star trails (M12, M21, M30). The session has a "seen" there (M30), and this review did not repeat it. The four VR places could not be fetched.
- M17, the second exposure of the pair with M01, was not repeated.
- No image of another night was measured one by one for the places without a source. For those only the DR10 stack was used.
- For M24 only one single image of another night was measured, plus the stack. For M16 only one of two was deep enough.
- The reviewer did not see the fixed star about 3 arcsec from M18 that the session names, and did not test its effect.
- The clocks of the cameras were not tested. The times are what the headers say.
- The code of the session was not read. No place of a known object was computed, so this review does not say what any source is.
- An error in the first run on the CFHT images (search circle not corrected for a header offset of about 1 arcsec) was found and corrected before the numbers were locked.

## Seen by accident before the lock
Nothing.
