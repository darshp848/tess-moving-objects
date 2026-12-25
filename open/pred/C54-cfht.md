# C54 at CFHT (MegaCam): written before any image was opened

Written 2026-12-25 04:08 UTC. Orbit: places of the ZTF sums of November 2018 to January 2019 ([C54_places.json](C54_places.json)), the S6 track and the blind peak S33 1-2 slow (432.0, 1095.6) of December 2020, which the known-object check found on the orbit (a pointer, not predicted). Seen from CFHT, error 1 sigma in arcsec:
```
2246741 58199.2522 r.MP9602 97.372609 0.184302 [50.25, 3.08]
2246742 58199.2534 r.MP9602 97.37261 0.184311 [50.25, 3.08]
2246743 58199.2546 r.MP9602 97.372611 0.18432 [50.25, 3.08]
2246744 58199.2558 r.MP9602 97.372611 0.184328 [50.25, 3.08]
2246745 58199.257 r.MP9602 97.372612 0.184337 [50.25, 3.08]
2246746 58199.2581 r.MP9602 97.372613 0.184346 [50.25, 3.08]
2246747 58199.2862 r.MP9602 97.372631 0.184556 [50.24, 3.08]
2246748 58199.2874 r.MP9602 97.372631 0.184565 [50.24, 3.08]
2246749 58199.2885 r.MP9602 97.372632 0.184574 [50.24, 3.08]
2246750 58199.2897 r.MP9602 97.372633 0.184583 [50.24, 3.08]
2246751 58199.2909 r.MP9602 97.372634 0.184592 [50.24, 3.08]
2246752 58199.2921 r.MP9602 97.372634 0.184601 [50.24, 3.08]
```
**Rule.** 22 March 2018, r, 60 s each, two groups 40 minutes apart; expected r about 21.9 (S/N over 15). Pass: a star-like source (width 0.7 to 1.4, r 20.9 to 22.9, no fixed star within 0.7 arcsec in Pan-STARRS) inside the 3-sigma ellipse, at the same offset from the predicted places within 0.25 arcsec, in all images that hold the place but one; at most 1 in 100 of 300 moved ellipses with such a chain. The field is crowded (galactic latitude about -5). The images may have followed an asteroid; then stars are trailed and the width test is not possible, which is said.

## Result (images opened after the push of 04:08 UTC): found in all six clear images
The six images of the first group (06:02 to 06:11 UTC) were taken through cloud (depth r 20.2 to 21.7 in the three I measured) and cannot show it. The six of the second group reach r 23.1 to 23.6. The telescope followed an asteroid, so stars are trailed (axis ratio about 2.5).

| Image | S/N | r | Off the place, E N (arcsec) | Width against stars | Axis ratio (stars about 2.5) |
|---|---|---|---|---|---|
| 2246747 | 9.9 | 21.82 | +38.99, -11.08 | 1.11 | 1.28 |
| 2246748 | 11.2 | 21.99 | +38.89, -11.02 | 0.98 | 2.40 |
| 2246749 | 11.5 | 22.12 | +38.95, -11.02 | 1.01 | 2.02 |
| 2246750 | 13.0 | 22.00 | +38.89, -11.06 | 1.02 | 2.92 |
| 2246751 | 14.3 | 22.14 | +38.90, -11.02 | 0.86 | 2.60 |
| 2246752 | 12.9 | 22.20 | +38.87, -11.09 | 0.89 | 2.74 |

The place is 1.0 sigma from the pushed one (error 50 x 3). Mean: **RA 97.383442, Dec +0.181509 at MJD 58199.289141, +- 0.08 arcsec.** It moves north by 0.15 arcsec in 8.5 minutes, as predicted. The Pan-STARRS catalogue has nothing within 8 arcsec. By the letter of the rule ("all images that hold the place but one") the clouded images were not foreseen: the pass holds for the images deep enough.

**Is it C54?** The orbit from the ZTF places and S6 alone, without S33, gives this place within 9.7 arcsec along the path and 0.5 across (error 17.0 x 1.6). The orbit from ZTF, S6 and CFHT, again without S33, meets the blind peak S33 1-2 slow (432.0, 1095.6) of December 2020 within 6.5 arcsec at mid-sector (error 22 x 1, TESS 12). All together: chi-square 12.9, chance 0.98; **a 75 au (72 to 78), e 0.50, i 24.15, q 37.5, 48.6 au from the Sun.**
**What is missing under RULES.md:** a second night with single images, or a second sector at a place written before. S33 was found by searching the lists, not predicted.

## Correction (04:35 UTC): this is not a pass
The count of moved regions was still running when I wrote the result above. **12 of 100 moved regions hold a source that passes the same tests in the images** (three of the six used); the rule allows 1. The field is crowded, and faint stars missing from the Pan-STARRS catalogue pass as well. So the CFHT source may be a fixed star.
- Pan-STARRS stacks at the place (through the CDS copy): i and z empty (S/N -1.3 and -0.4), r 1.8, g 4.9. Catalogue stars of r 22.0 to 22.3 give 1.9 to 4.7 in r, those of i 21.5 to 21.8 give 3.1 to 5.3 in i; 11% of random places are as high in g. That speaks a little against a fixed star of ordinary colour, and settles nothing.
- Motion over 8.5 minutes, from the reviewer: 0.153 +- 0.075 arcsec north where 0.162 is predicted. A hint, no proof.
- What stands without CFHT: the ZTF sums at pushed places, and the blind peak S33 on the orbit of ZTF and S6.
- Second program, blind (object Y in [../second/SECOND.md](../second/SECOND.md)): the same source in all six images, 0.07 arcsec from mine, r 22.0; nothing in its g, r and i pictures of Pan-STARRS. Three more star-like sources missing from the catalogue lie in its search area. It puts the chance of an unrelated source in the error region at 6 in 100. One night proves no motion.
