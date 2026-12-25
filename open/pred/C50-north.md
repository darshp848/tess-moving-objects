# C50 in BASS and MzLS images: written before any image was opened

Written 2026-12-25 04:01 UTC. Orbit: eight normal places of ZTF sums (October 2019 to April 2020, [C50_obs.json](C50_obs.json)) and the S20 track. Images: single chips of the Bok 2.3 m (90prime) and Mayall 4 m (mosaic) telescopes from the public Legacy Surveys DR9 north viewer. The time in the list is taken as the start of the exposure. Error 1 sigma, long and short axis.

| Chip | Middle, UTC | Band | s | RA | Dec | Error (arcsec) |
|---|---|---|---|---|---|---|
| 90prime-73390127-CCD1 | 2015-11-13 12:24:37 | g | 102 | 101.903738 | +50.215794 | 94.71 x 12.43 |
| mosaic-68181-CCD4 | 2016-02-12 03:14:28 | z | 80 | 99.546053 | +50.405780 | 111.75 x 10.36 |
| mosaic-68186-CCD1 | 2016-02-12 03:24:18 | z | 80 | 99.545912 | +50.405742 | 111.75 x 10.36 |
| 90prime-77810092-CCD1 | 2017-01-28 07:33:05 | g | 250 | 101.731369 | +50.570927 | 70.01 x 7.44 |
| 90prime-77820096-CCD1 | 2017-01-29 07:48:00 | g | 219 | 101.705326 | +50.567763 | 70.12 x 7.44 |
| 90prime-77840089-CCD2 | 2017-01-31 05:01:49 | g | 147 | 101.657649 | +50.561392 | 70.31 x 7.44 |
| 90prime-77840089-CCD4 | 2017-01-31 05:01:49 | g | 147 | 101.657649 | +50.561392 | 70.31 x 7.44 |
| 90prime-78060037-CCD2 | 2017-02-22 02:48:02 | g | 169 | 101.202255 | +50.445770 | 71.76 x 7.55 |
| 90prime-78060037-CCD4 | 2017-02-22 02:48:02 | g | 169 | 101.202255 | +50.445770 | 71.76 x 7.55 |
| mosaic-116119-CCD4 | 2017-03-22 04:11:32 | z | 234 | 100.964777 | +50.215016 | 71.08 x 8.05 |
| mosaic-137687-CCD2 | 2017-09-01 10:46:10 | z | 250 | 105.279650 | +49.645129 | 38.59 x 10.54 |
| mosaic-139043-CCD3 | 2017-09-10 10:06:43 | z | 250 | 105.468596 | +49.711308 | 37.58 x 10.01 |
| 90prime-80850126-CCD2 | 2017-11-27 07:55:44 | r | 167 | 105.314728 | +50.450371 | 35.81 x 5.41 |
| 90prime-80850146-CCD3 | 2017-11-27 09:03:45 | r | 146 | 105.313671 | +50.450757 | 35.81 x 5.41 |
| 90prime-81700095-CCD1 | 2018-02-21 04:19:54 | g | 250 | 103.064666 | +50.532619 | 40.67 x 4.75 |
| 90prime-81700095-CCD3 | 2018-02-21 04:19:54 | g | 250 | 103.064666 | +50.532619 | 40.67 x 4.75 |

**Rule.** First the two r images of 27 November 2017, 68 minutes apart (expected r 22.3). Pass: a star-like source (width 0.7 to 1.4 of the stars, S/N 5, r 21.3 to 23.3, no fixed star within 0.7 arcsec in Pan-STARRS) in both images inside the 3-sigma ellipse, at the same offset from the predicted places within 0.5 arcsec (so with the predicted motion); at most 1 in 100 of 300 moved ellipses holds such a pair. If it passes, the orbit is fitted again, the places of the other nights are pushed, and they are opened one after another under the same rule, single images allowed. C50 then counts as seen again if two nights show it.

## 27 November 2017 (opened after the push of 04:01 UTC): no pass, no pair possible
On the first chip the middle of the ellipse lies 250 pixels off the edge; the second chip holds it and shows no passing source (depth r 23.5).

## Step 2, written 04:08 UTC
The orbit now also has the blind TESS peak S47 1-2 slow (1208.2, 258.5), which the known-object check found 23 arcsec from the orbit of ZTF and S20 (error 40): joint chi-square 4.7, chance 1.0. New places move by up to 23 arcsec along the path; errors 29 x 4.6 arcsec in November 2017, 31 x 5.2 in September 2017, 37 x 4.1 in February 2018, 66 x 6.4 in January and February 2017. All these images are now searched at the new places; same rule, single images as candidates, and **C50 passes only if sources on at least two nights join one orbit, and at most 1 in 100 of moved bundles does the same.** This is one more look at the images of 27 November 2017.

## Result of step 2 (04:17 UTC): not found, no decision
| Image | Depth (S/N 5) | Passing sources in the ellipse |
|---|---|---|
| Mosaic z, 1 September 2017 | 22.8 | 1 of S/N 5.4 (149 of 300 moved regions hold one too) |
| Mosaic z, 10 September 2017 | 22.7 | 0 (121 of 300) |
| Mosaic z, 22 March 2017 | 23.2 | 6 of S/N 5 to 7, chance level |
| Bok g, 28 and 29 January 2017 | 23.8 | 0 |
| Bok r, 27 November 2017, at the new place | 23.5 | not finished |
| Bok g, 25 February 2018 | - | too few good stars for my program |
| Bok g, 31 January and 22 February 2017 | - | stopped for lack of time |

Expected g about 22.9, r 22.3, z about 21.8 to 22. The Bok nights of January 2017 should have shown it at S/N 10 if the ellipse (66 x 6 arcsec) holds it and the place is not on a star; planted stars were not run, so this is a point against the orbit, not a verdict.

## Step 3, written 04:29 UTC: last look, with the final ZTF orbit
ZTF places of all four windows (S/N 13.6) with S20 and S47:
```
90prime-73390127-CCD1 57339.5171 g 101.938824 50.216463 [24.58, 3.71]
mosaic-68181-CCD4 57430.135 z 99.583133 50.406814 [30.52, 3.46]
mosaic-68186-CCD1 57430.1419 z 99.582994 50.406777 [30.52, 3.46]
90prime-77810092-CCD1 57781.3147 g 101.757812 50.571062 [18.2, 2.61]
90prime-77820096-CCD1 57782.325 g 101.731775 50.567911 [18.24, 2.61]
90prime-77840089-CCD2 57784.2096 g 101.684109 50.56154 [18.31, 2.6]
90prime-77840089-CCD4 57784.2096 g 101.684109 50.56154 [18.31, 2.6]
90prime-78060037-CCD2 57806.1167 g 101.228657 50.446168 [18.88, 2.54]
90prime-78060037-CCD4 57806.1167 g 101.228657 50.446168 [18.88, 2.54]
mosaic-116119-CCD4 57834.1747 z 100.990549 50.215783 [18.77, 2.47]
mosaic-137687-CCD2 57997.4487 z 105.29636 49.64575 [8.06, 2.25]
mosaic-139043-CCD3 58006.4213 z 105.48499 49.711824 [7.67, 2.2]
90prime-80850126-CCD2 58084.3304 r 105.33056 50.450072 [7.44, 1.88]
90prime-80850146-CCD3 58084.3776 r 105.329514 50.450464 [7.44, 1.88]
90prime-81700095-CCD1 58170.1805 g 103.081374 50.532587 [9.91, 1.67]
90prime-81700095-CCD3 58170.1805 g 103.081374 50.532587 [9.91, 1.67]
```
Read now: the Bok images of 27 November 2017 (r, both chips), 28, 29, 31 January 2017 and 22 February 2017 (g). Same rule: C50 passes only if passing sources of two nights join one orbit. This is the third look, the last one allowed.

## Result of step 3 (04:31 UTC): not found
| Image | Depth (S/N 5) | In the 3-sigma ellipse |
|---|---|---|
| Bok r, 27 November 2017, CCD3 | 23.5 | no passing source; none either in the much wider ellipse of step 1 (107 x 16 arcsec) around this chip's place |
| Bok g, 28 and 29 January 2017 | 23.8 | none |
| Bok g, 31 January 2017, CCD4 (5 stars only) and 22 February 2017, CCD4 | 23.8 | none; one fixed star |
| Bok r, 27 November 2017, CCD2; g, 31 January and 22 February 2017, CCD2 | - | place off the chip, or too few good stars |

An object of r 22.3 would be at S/N about 14 in the r image and about 8 in the g images. No planted stars were run, and a place on top of a fixed star cannot be excluded in one image. **So this counts clearly against C50 as an object on this orbit, but it is not a verdict by F1.** Three looks are used up; no further look is taken here.
