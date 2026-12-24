# Independent review 2 of two ground follow-up claims of worker E

Reviewer: separate agent. I wrote none of the work under review. 24 December 2026, 18:16 to 19:15 UTC. Private. Nothing was sent to anyone.
My rules, pushed at 18:19 UTC before I read any pixel of the test images: `review_e2_rules.txt` (commit cbc9a07). My code: `code_review_e2/` (orbit and pixel code of review 1, `code_review_e/`, with one fault corrected; nothing of worker E's code).
Aim: to show that a claim is wrong, or that the object is already known.

## Verdicts (first version, 18:45 UTC; claim 2 still running)

| # | Record | Verdict | Main reason |
|---|---|---|---|
| 1 | `s0009_313_693.md` | **stands with changes** | I could not break it. Two tests of my own passed: 26 January 2019 z (S/N 11.7, 0.17 arcsec from my predicted place) and a moving pair in the two r exposures of 12 March 2018 (S/N 16.7 and 21.7), a year before. Seven positions on five nights over eleven months fit one orbit. The record needs the corrections below. |
| 2 | `s0006_548_1259.md` | **stands with changes (provisional)** | The record's orbit, not refitted, shows a source in two ZTF seasons it did not use (S/N 5.8 and 5.4, controls at most 3.4). But the source is weaker than the record's brightness implies and lies 1 and 3 arcsec east of the path. See below. |

## Claim 1: S9 1-1 fast (313.4, 692.8)

**(a) Own orbit of the record's positions.** Four DECam positions and the TESS track (10 arcsec per point): chi2 3.20 for 26 numbers, r 25.12, i 107.55, node 349.79, q 19.1, e 0.95, 32% of draws unbound. The same as the record.
- Leave one night out, each time with TESS: 16 February lies 0.9 W, 1.3 S of the predicted place (ellipse 2.4 x 2.1 arcsec, p 0.79). 28 January: 0.03 W, 0.18 S (0.17 x 0.16, p 0.73). 29 January: 0.03 E, 0.02 and 0.31 N (0.16 x 0.15, p 0.99 and 0.46).
- The four DECam positions alone (19 days) predict the TESS track 12 to 38 days later: first point 8 E, 6 N arcsec (ellipse 5.5 x 4.0), last point 20 E, 19 N (31 x 18). A TESS pixel is 21 arcsec.

**(b) Positions measured again from pixels** (my centroid, Gaia DR3 tie, noise from a box of 240 px).

| Exposure | My RA | My Dec | S/N | Width / stars | Mine minus record (E, N arcsec) | Other nights, highest S/N within 2 arcsec |
|---|---|---|---|---|---|---|
| c4d_190128_035636 r | 154.56198 | -16.49431 | 17.7 | 0.95 | 0.01, 0.11 | 3.4 (5 images) |
| c4d_190129_024956 r | 154.52100 | -16.49745 | 18.1 | 0.97 | -0.09, 0.18 | 2.5 (4) |
| c4d_190129_025055 r | 154.52097 | -16.49743 | 15.7 | 1.05 | -0.11, -0.05 | 2.5 (5) |
| c4d_190216_023302 i | 153.70530 | -16.49081 | 12.7 | 1.06 | 0.02, -0.06 | 2.8 (5) |

All four are there, star-like and absent on other nights. No fixed star. The two exposures of 29 January are 59 s apart; the orbit moves 0.1 arcsec in that time, so they cannot show motion. The March 2018 pair below does.

**(c) Unused images, rules first.**
- **T1, 26 January 2019 z (113 s): PASS.** Predicted 154.63942 -16.48725, error 0.21 x 0.16 arcsec. Found: S/N 11.7 at 154.63947 -16.48724, 0.16 E and 0.05 N of the place, width 1.10 of the stars, z 21.9 (header zero point, rough; depth 22.8). Other nights at that place: at most 2.4 on five images. Not blind: the record had seen a weak peak here. Its value of 4.7 came from the void run; the source has S/N 11.7. This is a fourth night in 2019.
- **T2, 23 February 2019 z: NO TEST.** In the two exposures the viewer serves, the predicted place falls off the CCD (32 px beyond the top edge of decam-826554-S30, 4 px beyond the side of decam-826578-S4).
- **T3, 12 March 2018, two r exposures 23.8 min apart: PASS.** Region 2.45 sigma of 213 x 53 arcsec; 68% of it is on unmasked pixels in both exposures. 631 peaks of S/N 5 or more lie in the region in the first exposure. Exactly one pair moves as predicted (2.50 W, 0.62 N) with nothing at the other place:
  - first r (c4d_180312_060456, decam-729409-S13): 155.10437 -13.68709, S/N 16.7, width 1.09;
  - second r (c4d_180312_062843, decam-729421-S1): 155.10368 -13.68705, S/N 21.7, width 1.04, r 22.24 (header zero point; depth 23.85).
  - Measured shift 2.41 W, 0.14 N arcsec in 23.8 min (6.1 arcsec per hour). Each image shows nothing at the other's place (0.6 and 0.7). So it moves inside the night, at the rate of a body near 25 au. A main-belt asteroid moves several times faster there.
  - The g exposures two minutes before each r exposure show it at the same places: S/N 12.3 and 12.4, g 22.8 (second; the first g fit is poor, width 2.6).
  - Other nights at both places: at most 1.8 on five images each.
  - The pair lies 126 E, 22 S arcsec from the place predicted by the 2019 positions and TESS (ellipse 155 x 43, p 0.67).
  - Controls: the same search with the shift reversed gives one weak pair (S/N 5.1 and 6.8, one place off the CCD); turned by 90 degrees either way: none. So a chance pair at S/N 5 to 7 is possible; one at 16 and 22 that also fits the orbit is not expected.
  - By my rule the last clause is the joint orbit: it fits (next item).

**(d) Orbit of my own seven positions (five nights, 12 March 2018 to 16 February 2019).** DECam alone: chi2 5.78 for 14 numbers (p 0.67, 0.15 arcsec per position). With TESS: 9.44 for 32 numbers.

| a (au) | e | q (au) | i (deg) | node (deg) | peri (deg) | r (au), 17 Feb 2019 |
|---|---|---|---|---|---|---|
| 258 +- 20 | 0.921 +- 0.006 | 20.12 +- 0.06 | 108.226 +- 0.002 | 350.132 +- 0.001 | 260.6 +- 0.2 | 25.226 +- 0.001 |

Heliocentric, ecliptic J2000, epoch JD 2458530.5, formal errors. All draws are bound. The record's ranges (i 106.0 to 108.5, q 18.1 to 21.6, e 0.70 to 0.995) hold this orbit; its statement "36% unbound" no longer applies.
- **TESS path:** the track lies within 6 arcsec east-west and 12 arcsec north-south of the DECam-only orbit at all nine points (orbit error there 0.4 arcsec). The largest offset is the last point (12 N). Agreed.
- **Brightness:** r 22.15 to 22.39 on four images and g 22.8 give V about 22.4 to 22.5. TESS gave V 22.2 to 22.6. Agreed. Header zero points; review 1 found them wrong by up to 0.5 mag in g, so this is rough.
- Places from this orbit (geocentre): 2021-02-24 (middle of Sector 35) RA 147.5224 Dec -22.0757, 1 sigma 25 x 1 arcsec, 22.93 au. 2026-12-25 RA 125.798 Dec -40.250, 1 sigma 340 x 3 arcsec, 20.40 au.

**(e) Known objects**, 24 December 2026.
- JPL sb_ident, asteroids and comets, Cerro Tololo, boxes of 0.06 to 0.1 deg half width at the places of 12 March 2018, 26, 28 and 29 January and 16 February 2019: only (2018 VT4) and (470262) 2007 AV30, both main-belt and 290 arcsec or more away. The record had not asked for comets.
- JPL SBDB by elements (i 100 to 116 with q 12 to 28; i 104 to 112 with node 340 to 360): (471325) Taowu, (528219) 2008 KV42, 2012 RQ22, 2025 DB51, C/1854 L1, C/1998 G1, C/2015 B2, C/2025 K3, C/2026 X1. None agrees in i, node and q together.
- **C/2026 X1 (ATLAS)** has i 108.22 against 108.23 here, node 347.1 against 350.1. It is not this object: q 2.2 au against 20.1, and JPL Horizons puts it at RA 13h45 Dec +37, 18.7 au, on 16 February 2019, about 70 deg away. The planes differ by 2.9 deg. The record says the same; I repeat it because the inclinations agree so closely and its arc is 16 days.
- Tool D's data (MPC file of 23 December 2026, 13,392 distant bodies and comets, and 3,152 reported orbits in `supp.json`): by place in space on five dates from 2019 to 2026 no body within 2.6 au (nearest: old comets on carried-on orbits). By elements the nearest are 2025 DB51 (i 104.8, node 357.2), C/2010 A4, C/2026 B3 (i 100.9), 2012 RQ22; in `supp.json` A/2025 P1 (i 117.8). None fits.
- Han et al. 2026 (tables in `LITERATURE.md`): no object with i above 38 deg; their speed range ends at 6 px/day and this track has 7.4. Not in their tables.
- So I found it in no list I could reach. That does not show that nobody has found it.

**Errors and corrections for the record**
1. "26 January z had one of 4.7 ... not measured again": the source is there at S/N 11.7. Add it as a fourth night.
2. "23 February z: on or near bad pixels and stars": in the served exposures the place is off the CCD. Either way no result.
3. "Not checked: March 2018": now checked by me, and it passes. The arc is eleven months, not seven weeks. The orbit table should be replaced (a 258 +- 20, q 20.12, i 108.23, bound).
4. The Sector 35 box (x 1289 to 1396) came from the seven-week orbit. It should be made again from the eleven-month orbit before that CCD is loaded; the place is now known to 25 x 1 arcsec.
5. The record's S/N values are 10 to 25% lower than mine (15.8, 13.3, 12.9, 12.6 against 17.7, 18.1, 15.7, 12.7). Different noise measure; no effect.
6. The positions agree with mine to 0.18 arcsec.
7. The weak points named by the record (void first pass, 16 February not wholly blind, 1 of 50 shifted places) stay true as history. They no longer carry the claim: T1 and T3 are independent of them.

**Not checked (claim 1)**
- The control 2026 BS14 and its 4 arcsec offset from JPL. My image tie to Gaia DR3 is good to 0.07 arcsec on every image, so the offset is not an error of the image astrometry; I did not test the JPL orbit.
- The count of shifted places for 16 February. The TESS cube itself (I used the stored track only). Sector 35 and Sector 62.
- DECam images of 2020, 2021, 2023 and 2024 listed by the viewer near the old places; the orbit now predicts them to arcseconds or tens of arcseconds, and they would be the next test. 6 June 2019 is not served.
- MPC isolated tracklets, SkyBoT, MPECs, embargoed lists. Shape, coma, colour beyond g - r of about 0.6.
- A zero point from catalogue stars.
