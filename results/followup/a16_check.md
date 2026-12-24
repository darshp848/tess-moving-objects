# A16: repeat of the two deciding ground images

By the lead session, 24 December 2026, 19:17 to 19:23 UTC. Rule pushed first (`a16_check_rules.txt`, commit 75f16791, 19:17). Code: `results/records/check_a16/`. No astronomer has checked it. Nothing was sent to anyone.

**Result: all four parts pass.** Another AI session (GPT-6.3 Astra) found the object in ten camera images on eight nights and named these two as the deciding ones. I repeated only these two. The images were chosen by that session, so this is a repeat and not a blind search.

| Night (UTC, middle) | Image | S/N | Own place (RA, Dec) | Minus their place | Mag | Same sky place on other nights |
|---|---|---|---|---|---|---|
| 14 February 2019, 07:41:53 | c4d_190214_074107, chip N28 | 13.1 | 170.241263, -13.051991 | -0.04, -0.01 arcsec | g 22.9 | 0.4 (as deep), 0.3, -0.2 (shallower) |
| 16 April 2023, 06:20:50 | c4d_230416_062004, chip S24 | 17.5 | 180.013467, -39.350351 | -0.06, +0.05 arcsec | r 21.75 | 0.9 (g, deeper), 0.3, -1.3 |

- **TESS alone** (three peaks: S9, S36, S64) puts the object 9.1 W, 5.0 N arcsec from the 2019 place (one sigma 15 by 5) and 1.3 arcsec from the 2023 place (one sigma 5 by 4).
- **One orbit** for three TESS peaks and two nights: chi2 0.55 for 10 numbers. Heliocentric, JD 2459293.0: a 20.60 +- 0.10, e 0.348 +- 0.002, i 45.956, q 13.44 au: a Centaur. The other session gives a 20.69.
- Weak points: 5 to 7% of random places nearby hold something as bright, so one image alone means little. The weight is in both nights lying on one TESS orbit. In one image of 15 May 2016 (g) something bright lies 1.4 arcsec from the 2023 place; an r image three minutes later shows nothing there.
- **Known objects (24 December 2026, `known_a16.log`, `supp_a16.log`):** no match. MPC orbit file with 1,603,986 orbits: no orbit with this size, stretch and tilt, and none at a like distance within 3 degrees on dates in 2021, 2023 and 2026 (the lists for 2017 and 2019 were printed only in part). MPC isolated tracklets, 2000 to 2026: none within 90 arcsec of the orbit at its own time. 30,731 orbits of recent reports (SkyDex, GCT, Giorgi, JPL): none in the plane.
- Not checked: the other eight images; camera copies; SkyBoT, embargoed lists, circular texts. JPL's position service: see `jpl_a16.log`; an empty file means no answer in time.
