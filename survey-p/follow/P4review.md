# P4: review that tried to break it

25 December 2026, 04:16 to 04:50 UTC. AI reviewer session (Fable); no astronomer has checked this. Nothing was sent to anyone. Scripts and numbers: `P4review/`.
**Verdict: holds with limits. P4 is a linked candidate: one moving source in single DECam images of five nights (2015, 2017 three times, 2024) on one orbit with the TESS track. I could not break it. It is not called new or unknown, and no person has looked at the images.**
**Not fully independent:** my scripts use the first program's star-shape and orbit routines (`follow_img.py`, its orbit core). Downloads, choice of places, fits and tests are mine.

## Round 3 (asked for by the lead as the main point)
- **Places before images: yes.** `P4r3/places.json` reached origin at 04:12:27 UTC (commit a8cce0fd); the first image file of that round was written at 04:14. `places_b.json` reached origin at 04:21:38; its image was fetched at 04:21:55 or later. Both files are unchanged since.
- **The common 4 arcsec miss in 2017 is credible.** Along the long axis 4.1 arcsec (0.3 sigma of the formal ellipse 30 x 3.9), across 2.1 arcsec (1.3 sigma). The 2015 hit also lies inside the ellipse written at 04:12 from the weak chain alone (8 arcsec along, 2.4 across; formal 58 x 4.9).
- **One orbit through the DECam places alone** (five places, no TESS, no Mt Lemmon): chi-square 1.7 for 4 free numbers, largest residual 0.18 arcsec; a 41.609 au, e 0.0812, tilt 31.044 deg. Each 2017 place left out is predicted to 0.3 arcsec. Leaving out 2015 or 2024 gives misses of 16 and 180 arcsec, but those fits have a one-month arc plus one point and say little.
- **This orbit and the TESS track:** the three TESS places lie 6.4, 4.6 and 7.1 arcsec from it (a third of a pixel; allowed error 8). TESS place and motion agree.
- **This orbit and Mt Lemmon:** read at its exact places, 15 of 15 usable nights are positive, weighted sum S/N 14.6 (random places: scatter 0.97; wrong-sign control -0.9). The DECam places of 2017 were found with the chain orbit, so this is a consistency test, not a fresh one.
- **Own downloads, raw single images, nothing subtracted:** S/N at the orbit's place 5.5 (2015 z), 14.4, 12.7, 9.5 (2017 r), 8.4 (2024 i). Not used in the fit: 11 August 2016 z gives 4.1 (weak, in line with its depth); my cutout of 22 August 2017 did not cover the place (the second program measured S/N 14.3 there).
- **No fixed source:** at the five sky places, 16 raw DECam images of other dates show S/N -2.0 to 1.2 at the exact place, where a fixed source as bright as the hit would give 4 to 27. No Pan-STARRS source within 6 arcsec and no Gaia star within 11 arcsec of the 13 places checked. The Legacy Surveys catalogue answered with server error 500.
- **Known asteroids:** JPL identification service at the true site and time, box of +-0.05 deg, for 13 places (2024 DECam, 11 Mt Lemmon, 21 July 2017): none nearer than 96 arcsec (625839, 17 December 2023). The other 2017 dates and 2015 were not finished by me.

## The weak chain (rounds 1 and 2)
- **False starts:** the identical chain on 120 shifted skies (lattice of 50 arcsec): 9 joins in 1,420 night tests (0.6%), no chain with two joins; the real place has 8 of 11. So the per-night test is fair, and the formal 3 in 10^16 is of the right order **for round 2 alone**.
- **Round 1 is the weak link:** the sum test was designed after the spot was seen (about 1 in 1,000, times perhaps ten tries over the desk's signals and test variants: about 1 in 100). The region test of each night does compare with same-size regions on the same map.
- "16 of 16 positive, S/N 14.5" in `leave_one_out.txt` is biased: every place was first picked as a local maximum.
- No fixed pattern at the shared map offset of the 2023 nights (-22, -13 arcsec): other maps show 0.4 to 3.8 there.

## Brightness
DECam 22.2 to 22.6 in r and i on a Gaia G scale; 2015 z 22.9 (first program), 23.35 (mine), 23.4 (second): scales differ by up to 0.4 mag between programs and bands. Mt Lemmon mean 22.2 to 22.3, raised by perhaps 0.2 mag through peak picking. TESS 22.2 to 22.8. No contradiction.

## Words
- Justified now: **linked candidate**. "Seen again" by `tasks/open.md` step 5 needs the chance counted on shifted copies; round 3 has a density estimate instead, and the 200-copy run was never finished. Say so.
- Not justified: "real distant object" as a heading without its doubts; "new"; "unknown".

## Corrections to make
1. SIGNALS line "It is a real distant object": use "linked candidate" and name the limits in the same line.
2. Round 3 rule 6 says "before mid 2015"; the step-b image is of 29 October 2015 and came from the step-a list. Say so.
3. Drop the leave-one-out sum as evidence; quote the DECam-only orbit.
4. State that the second TESS sector did not pass (second program: S/N 2.3).
5. Redo the known-object check with the 2015 to 2025 orbit, and finish JPL for 2015 and 2017.

## Not checked
Cosmic-ray and chip-defect tests beyond the star-shape cut; motion inside a night; lists held back by other teams.
