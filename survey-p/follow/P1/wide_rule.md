# P1: search for a wide source on the three Mt Lemmon nights. Rule

Written 25 December 2026, 03:32 UTC, before this code opened any ground image. AI checker session. Nothing was sent to anyone.
Known beforehand: the first search for star-shaped spots found nothing at these places (`look.json`). So this rule is written before the wide-source numbers, not before all knowledge of the images.

1. **Images.** The 12 Mt Lemmon images of 9 September, 24 September and 4 October 2024 in `list.json`. Only the download code of `follow_img.py` is reused. An image is dropped only if it does not load, if fewer than 8 Gaia stars can be measured, or if its median offset from Gaia is over 1 arcsec after correction.
2. **Stars.** From each image: a smooth background from masked blocks of 120 arcsec; then the stack of up to 10 images from other nights (over 4 days away) at the same sky place. Gaia stars and anything left in that stack are masked.
3. **Stack.** Each image is moved with P1. Centre: `places.json`, written before. Motion inside the night: from the TESS orbit. The three nights are added with weights 1/variance and one common offset in east and north.
4. **Statistic.** Light in circles of radius 3, 5, 10 and 20 arcsec, over its scatter in the field. The highest value within 15 arcsec of the place, for each circle. For the whole set: each of the four is put on the scale of the comparison regions (minus median, over scatter) and the highest is taken.
5. **Comparison.** The same number in at least 100 regions of the same size elsewhere in the field, centres at least 35 arcsec apart and at least 50 arcsec from the place.
6. **Pass ("light seen at P1's place"):** chance (1 + regions as high) / (1 + regions) under 0.01 for the whole set.
7. **Planted sources.** Gaussian, FWHM 5, 10 and 20 arcsec (blurred by the seeing) and a point, total G 21.3, at least 30 each, put into the images before step 2, up to 10 arcsec from the centre of their region. Recovered = passes point 6's limit. G 21.3 is used for V 21.3; an object of solar colour is about 0.2 mag brighter in G, so this is on the careful side.
8. **"Excluded" for a width** needs a failed test at P1 and at least 90% recovered. From 50 to 90%: "unlikely". Below: "not excluded".
9. **Extra, not part of the rule:** the same with 30 arcsec regions (the place on 4 October is known to about 36 x 28 arcsec), each night alone, and the DECam image of 26 August 2024.
10. **Controls.** Gaia stars and image times for every image; a known asteroid in the P1 fields if there is one; Okyrhoe on 10 and 11 September 2021 through the same code.
