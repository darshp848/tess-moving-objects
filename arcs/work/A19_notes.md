# A19 in other years: notes (25 December 2026)

Made by AI sessions. No astronomer has checked it. Nothing was sent to anyone. Data: `../positions.json`; every exposure: `../EXPOSURES.md`; pictures: `A19_stamps.png`.

**Result: 15 accepted positions on 9 nights, 28 March 2012 to 26 January 2021.** They come from CFHT MegaCam (2) and DECam (13). The old arc was 12 March 2018 to 1 February 2020.

## Every image that was opened and not accepted
| Image | S/N | Miss from the final orbit E, N (") | Why not |
|---|---|---|---|
| CFHT 1534608p, 28 March 2012 | 8.1 | about -0.6, +0.3 (3.5 sigma) | rule 6: a dead column crosses the middle of the trail. The second program, which treats the column in another way, finds the trail (S/N 9.1) nearer to the orbit |
| DECam 289928, 5 March 2014 | 12.5 | +0.38, -0.53 | rule 4: a fixed source of S/N 11 to 22 at 0.4" in six other images |
| DECam 286350 and 286351, 19 February 2014 | 4.1, 3.4 | +0.36, +0.28 (286350) | weak |
| DECam 414276, 414277, 25 February 2015 | 3.8, 4.5 | -0.14, +0.14; +0.01, +0.08 | weak |
| DECam 414279, same night | 5.9 | -0.01, -0.21 | width 2.62, outside the range of planted copies |
| DECam 420183, 420186, 10 March 2015 | 3.8, 2.3 | +0.08, +0.32 | weak, nothing |
| DECam 291328, 291329, 291344, 291345, 11 March 2014 | 2.6 to 4.0 | | weak or nothing |
| DECam 192832, 1 April 2013 | 4.5 | +0.02, -0.04 | weak |
| DECam 506089, 27 December 2015 | 4.0 | +0.12, -0.26 | weak |
| DECam 193621, 3 April 2013; 289587, 4 March 2014 | | | on masked pixels 3 and 6 pixels from the edge |
| DECam 916609, 12 December 2019 | 6.9 | within 0.05 | rule 6: flagged pixels within 4 pixels of the center |
| DECam 1201507, 11 May 2023 | 2.8 | | cloud, limit r 20.5; the object has r about 21.7 |
| CFHT 821543p to 821546p, 4 November 2005 | 3.1 to 3.6 | 0.5 to 1.6 off, each elsewhere | nothing; limit r 23.0, the object has r about 23.9 |

No image that should have shown it clearly failed to show it, except on 19 February 2014: three g images with an expected S/N near 10 give 5.3, 4.1 and 3.4. Their real limits (g 22.4 to 22.6 for S/N 5, the Moon was bright) are a magnitude worse than the estimate, and the object has g about 23.3. So the light found there is even more than expected, and 0.4" east. A faint fixed source or noise may have a part in it. The place is empty in 2017 and 2021.

## The same object in a catalogue made by others
NSC DR2 (NOIRLab) lists single detections within 0.15" of the places of our orbit: 19 February 2014 (two i images we could not fetch, 0.08" and 0.11"), 4 March 2014 (three), 5 March 2014 (two) and 10 March 2015 (one). It was made with other software and without knowing of A19. It uses the same telescope, and partly the same images.

## Checks
- **Second program,** written by a session that knew only image names and places rounded to 2": all 15 agree within 0.035", except 1534610p (0.17", 0.9 sigma). It finds S/N under 5 for 286349 and 414278.
- **Empty on other nights:** every place, S/N at most 2.7 within 1" (rule 3.5), on two or more nights deep enough; for 3 April 2013 only on one.
- **Time:** eight known asteroids in five exposures (2013 to 2019), on other chips, lie within 5 s and 0.08" of JPL. Not checked: 28 March 2012, 19 February 2014, 26 January 2021.
- **Chance:** in 530,553 square arcsec of an image of 5 March 2014, 34 star-like sources of like brightness are absent on the night before (A19 among them, and real asteroids). That is 6.4e-5 per square arcsec. We searched 1.5" around each place in 37 images: 0.017 unrelated sources expected in all. With the larger ellipse of the rules it would be about 0.04 (reviewer). Clause (c) of the rules, under 0.01, is **not** met; the second way is (two or more nights: there are nine).
- **We searched a radius of 1.5"**, not the larger ellipse that the rules allow. For 2005, 2012 and 2013 the error of the old orbit along the path was 0.9 to 2.8". After the 2014 images it was under 0.2".

## Doubts
- The stated errors are too large by 1.5 to 2 times (reviewer; the chi-square chance of 0.90 says the same). They come from planted copies and a floor of 0.02 or 0.04". We left them.
- All positions but two are from one telescope. Rules were written after reading the old notes.
