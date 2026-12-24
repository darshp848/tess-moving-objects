# S11 cam1 ccd4 peak (x 973.4, y 1831.6)

24 December 2026, about 14:45 UTC. Private. Nothing was submitted or sent to anyone.

**Status: linked candidate (Sectors 11 and 37), with images from the ground on two nights that met the written rules.** I do not write "confirmed from the ground" yet: one of the two nights had been measured once before with another profile, and one night in 2016 is a miss. The clean test (13 July 2018, rule 12) waits for files that this machine cannot reach (`/WANTED.md`).

What it is, as far as measured: a backward, near-parabolic orbit and a spread-out source. No list checked below holds it. That does not show that nobody has found it.

## Orbit
Fit to both TESS sectors, 23 May 2018 (0.3") and 15 and 27 February 2019 (1.2"). Heliocentric, J2000 ecliptic, epoch JD 2458610.238 TDB. Second row: TESS errors made about 5 times larger than formal, to allow for track errors of several arcsec at the sector ends.

| | e | q (au) | i (deg) | node | peri | r in May 2019 (au) |
|---|---|---|---|---|---|---|
| value, formal 1 sigma | 0.9988 +- 0.0004 | 16.737 +- 0.003 | 151.405 +- 0.001 | 70.333 | 189.40 +- 0.03 | 17.51 |
| with larger TESS errors | 0.9988 +- 0.0005 | 16.734 +- 0.008 | 151.404 +- 0.003 | 70.332 | 189.36 +- 0.08 | 17.51 |
| TESS only, no limit on e | 1.004 +- 0.004 | 16.70 +- 0.02 | 151.40 | 70.33 | 188.9 +- 0.2 | 17.51 |

Nearest the Sun about December 2015, now moving away. e and q rest on the two February positions and on 23 May 2018. If those are wrong, only the last row stands. State vector: `s11peak_orbit.json`.

## TESS
1. **Same signal from my own load** of the raw frames: z 25.5 (survey 27.0). With a separate method (running median, no survey cleaning): S/N 9.8, and 12.2 without the days of scattered light. Spacecraft orbits 8.1 and 3.3. Of five time pieces, three show it (3.8, 9.0, 7.5), one gives 3.1 with a control at 3.6, and 1615.0 to 1619.4 gives nothing (-0.1). The matched filter does show it there (S/N 5 to 9.6).
2. **Backward or forward?** The speed alone does not decide, the shape of the path does. Seven positions (14 numbers): chi2 3.7 at 16 au from TESS, backward; 45 at 12 au, 230 at 9 au, forward, with errors of 2 px. Both spacecraft orbits say the same. Control, 2013 AZ60 in the same field: forward, 10.7 au (JPL 11.3), backward excluded.
3. **Sector 37** cam1 ccd2, two years later (rule 4, box written before loading): blind search, z 23.4 at x 375.5, y 1525.5, velocity -12.2, -1.0 px/day. Predicted box x 338 to 1200, y 1325 to 1542, 11.6 to 14.8 px/day. Highest time-reversed peak 7.0. One orbit keeps both signals (25.6 and 23.4). No known object there. It lies at the edge of the box: only 46 of 204,800 single-sector orbits pass within 4 px, because that prior gives little weight to near-parabolic orbits.
4. **Other sectors: none.** I asked for S9 to 13, 36 to 39, 63 to 66 and 90 to 94. Only S11 1-4 and S37 1-2 hold the orbit. No third TESS sector is possible.
5. **Width.** S11 raw stack 2.50 +- 0.25 by 2.04 +- 0.10 px, 2013 AZ60 1.91 +- 0.16 by 1.56 +- 0.13 px. The TESS profile model is nearly the same at both places. So the object looks wider, by about 3 sigma. One comparison object only.

## Ground
A = light in units of what TESS sees (V 20.8, solar colours). ZTF: no use, IRSA has no image here before 2021 and no difference image for the 21 of 2021.

**First, the failures.** Rule 1 (star-like source, V about 20.8) failed on DECam 15 and 27 February 2019 and on VST 13 and 18 March 2019. Control: 34 of 36 known asteroids with V below 21.9 are in the same VST lists. With the Sector 37 orbit the region is only 25" x 4.5", and still holds no star-like source. So the TESS light is not in a point source.

**Then the spread-out source.**

| Night | Rule | Result | Verdict |
|---|---|---|---|
| 15 and 27 Feb 2019 g, i | 6 (joint, FWHM 5") | S/N 8.0, p 0.003, A 0.31 and 0.36 | used in the fit, not a test |
| 23 May 2018, 9 frames z, r, g | 8 (FWHM 5") | S/N 13.9, 2 of 300 controls as high, p 0.00997. A 0.45 +- 0.03, all nine frames 0.33 to 0.53 | passes, narrowly by p |
| 18 March 2019 VST g | 9 (FWHM 3") | S/N 4.7, expected 4.8, p 0.0033 | passes; not a first look |
| 17 March 2019 VST g, raw | 12b | S/N 2.9, expected 3.1, p 0.09 | too shallow to count |
| 13 March 2019 VST r | 9 | S/N 2.4, expected 3.8 | too shallow to count |
| 7 April 2017 z, r, g | 9 | S/N 6.2, expected 11.6, p 0.023 | does not pass |
| 24 August 2016 g, r | 9 | S/N 2.1, expected 7.6 | **miss** |
| 22 and 25 Aug 2016, 6 April 2017 | 9 | 2.7, 2.9, 4.2; expected 2.2, 2.1, 3.6 | too shallow to count |
| 2 Feb 2020 r | 9 | 3.7, expected 5.9 | does not pass |
| 1 and 2 March 2021 i | 9 | 3.5 of 7.0 (bright star 10" away), 4.5 of 4.7 (p 0.06) | do not pass |
| 25 July 2021 g | 9 | 2.6, expected 4.1 | does not pass |
| 15 July, 14 August 2019 z | 9 | 4.7 and 3.1, expected 2.9 and 2.0 | too shallow to count |

- **Motion on 23 May 2018.** 18 minutes: best motion -12, +3"/h (steps of 3), orbit -11.2, +3.0. S/N 16.2 with it, 11.0 without motion, 9.5 reversed (point profile). The place is empty in 13 frames of other nights (at most 2.2 sigma).
- **Shape.** On that night A is 0.11 in a point profile, 0.45 at FWHM 5", 0.73 at 10". The ratio of the first two is 4; for 2014 UN271, nearly point-like in 2014, it is 1.7.
- **Control.** 2014 UN271 through the same code: found on 3 of 3 frames within 0.4". C/2019 E3 could not be measured. There is no control yet with a wide coma this faint.
- 2016 miss: the region is 22" x 4" formal, the real error may be larger, or the source was fainter. Not explained.

**What was fixed before looking and what was not.** The spread-light idea came after the misses of February and March 2019. The 5" profile, the orbit, the controls and the pass rule for 23 May 2018 were written before those frames were opened. The 3" profile was chosen after 23 May 2018, the wider star masks after March 2021. Thirteen nights outside the fit were tried under rule 9 and one passed, at the lowest p this test can give; chance alone would do that in about 4% of such sets. The equal amplitude speaks for it.

## Known-object checks
- JPL by position, asteroids and comets, 0.4 deg, seven dates from April 2017 to December 2026: nothing near with this motion.
- JPL (4,099 comets) and MPC comet files (990 and 4,681 orbits): none with similar plane and q. Largest q in the MPC files is 14.1 au.
- MPCORB: 165 orbits with i above 100 deg, only 2021 UL19 within 8 deg in plane (q 1.9 au). Worker D's supplement: only 2021 UL19 and A/2025 O4, both different.
- 69,319 distant orbits near the Sector 11 place: none. Six incomplete orbits cross it; all are forward, so they are excluded by the direction.
- MPC isolated tracklets +-60 days of May 2019, with the Sector 11 orbits: 206,855 observations, none within 300".
- Planets: Jupiter 46 deg away, the others farther, so no moon.

## Not checked
DECam 13 July 2018 (unopened); isolated tracklets in 2018 and 2021; Pan-STARRS1 2010 to 2014 (region 11' to 33'); SkyMapper 2017 and 2018 (listed, not opened; the 24 June 2019 image is too shallow at g 21.45); SkyBoT; embargoed lists; MPEC texts; bright-star ghosts beyond the fact that one orbit fits two different CCDs and ground images. The TESS amplitude assumes solar colours. Independent review: requested by the lead, not read.

Picture: `s11peak.png`. Rules with times and results: `s11peak_rules.txt`.
