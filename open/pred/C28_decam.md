# C28, S35 1-1 fast (1835.2, 672.8): DECam images of 2019 and 2020

Written 2026-12-25 02:14:39 UTC, before these images were opened. **Seen so far:** TESS S35 (z 35), TESS S8 2-4 (S/N 41 to 48 in a box pushed before, open/pred/C28_tess.md; V 20.6 where 20.8 was expected), ZTF images of 32 to 76 days from the sector (S/N 11, places pushed before), and one DECam image of 23 January 2021 with a point of S/N 6.3 at RA 145.68074 Dec -14.49821. The orbit through the two TESS sectors alone puts the object 4.0 arcsec from that point (1 sigma 21 x 10).
Orbit through both sectors and the DECam place: q 17.87 au, e 0.97, i 55.15, node 170.82; a is not measured. It is probably a comet, 17.9 au from the Sun.

| Image | RA | Dec | 1 sigma (arcsec) |
|---|---|---|---|
| c4d_190214_032327 i, N22 | 132.076538 | -20.521801 | 3.0 x 2.8 |
| c4d_190222_052408 z, N6 | 131.768531 | -20.272998 | 3.6 x 3.0 |
| c4d_190224_051644 r, N9 | 131.696507 | -20.206603 | 3.9 x 3.1 |
| c4d_200201_074526 g, N4 | 139.030450 | -17.730258 | 37.5 x 1.6 |

**Rule for a comet:** in each image the source of S/N 5 or more in 3 sigma, in a star-width filter or in a filter of 1.5 arcsec sigma, that is not at the same place on other nights (under 3.5). It may be wider than a star, but not narrower than 0.7 (cosmic ray). Core magnitude between 20.0 and 23.6. One orbit with everything (chance at least 0.01). Moved places: at most 2 of 100 pass, counted with the same freedom. **Seen again** if at least two of the four nights pass.

## Result, 2026-12-25 02:20 UTC
| Image | What is there | Moved places that pass | By the rule |
|---|---|---|---|
| 14 February 2019 i | RA 132.077921 Dec -20.520941, 5.5 arcsec from the place (1.7 sigma); core S/N 13.5, i 22.2, 1.6 stars wide; a star of 18.7 is 5 arcsec away; under 2.6 on two other nights | 11 of 100 | does not count (limit 2) |
| 22 February 2019 z | the place lies on a star of 16.1 | 19 of 100 | no test |
| 24 February 2019 r | nothing; the image reaches 23.1 for a point and 21.3 for spread-out light | 0 of 100 | miss, but too shallow for a core of 23 |
| 1 February 2020 g | RA 139.01792 Dec -17.73535, 46 arcsec along the long region (chi2 2.4); core S/N 12.6, g 23.35, 1.34 stars wide; light in a filter of 1.5 arcsec sigma g 21.5 (S/N 12), so it has a halo; one other night usable | 10 of 100 (program c28b.py, elongated region) | does not count (limit 2) |

**So the test as written is not passed.** What speaks for the two sources: both have more light than a point, and one orbit fits both TESS sectors and all three DECam places (chi2 10.6 for 10, chance 0.39). With the place of 1 February 2020 the argument of perihelion becomes 333.4 +- 0.1; the ZTF images alone, which were not used, give 333.7 (332.6 to 334.7). The TESS sectors with January 2021 only had left it open (331.6 +- 1.4).
"Seen again" for C28 rests on the other route of rule 1: the DECam image of 23 January 2021 and TESS Sector 8 at a box written before, with ZTF as a third witness.

**2026-12-25 02:22 UTC: this object is known.** It is DSO0004 on SkyDex, reported by Frank Liao on 17 December 2026 as a candidate comet, from TESS and DECam images, some of them the same. The credit is theirs. What is written above stays as a record and as a test of our chain.
