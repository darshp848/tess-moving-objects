# P4: review that tried to break it

25 December 2026, 04:16 to 04:50 UTC. AI reviewer session (Fable); no astronomer has checked this. Nothing was sent to anyone. Scripts and numbers: `P4review/`.
**Verdict: holds with limits. P4 is a linked candidate: one moving source in single DECam images of five nights (2015, 2017 three times, 2024) on one orbit with the TESS track. I could not break it. Not called new or unknown.**
**Not fully independent:** I used the first program's star-shape and orbit routines; downloads, places, fits and tests are mine.

## Round 3 (the lead's main point)
- **Places before images: yes.** `P4r3/places.json` reached origin at 04:12:27 UTC (a8cce0fd); the first image file of that round was written at 04:14. `places_b.json` reached origin at 04:21:38; its image was fetched at 04:21:55 or later.
- **The common 4 arcsec miss in 2017 is credible:** 4.1 arcsec along the long axis (0.3 sigma of the formal ellipse 30 x 3.9), 2.1 across (1.3 sigma).
- **One orbit through the DECam places alone** (five places, no TESS, no Mt Lemmon): chi-square 1.7 for 4 free numbers, largest residual 0.18 arcsec; a 41.609 au, e 0.0812, tilt 31.044 deg. Each 2017 place left out is predicted to 0.3 arcsec; leaving out 2015 or 2024 leaves too short an arc to test (misses 16 and 180 arcsec).
- **TESS:** its three places lie 6.4, 4.6 and 7.1 arcsec from this orbit (a third of a pixel; allowed 8).
- **Mt Lemmon** at this orbit's exact places: 15 of 15 usable nights positive, weighted sum S/N 14.6 (random scatter 0.97). A consistency test only: the 2017 places were found with the chain orbit.
- **Own downloads, raw single images, nothing subtracted:** S/N at the orbit's place 5.5 (2015 z), 14.4, 12.7, 9.5 (2017 r), 8.4 (2024 i). Not in the fit: 11 August 2016 z gives 4.1 (weak, in line with its depth).
- **No fixed source:** at the five sky places, 20 raw DECam images of other dates show S/N -2.0 to 1.2; in 18 of them a fixed source as bright as the hit would give 4.5 to 27. No Pan-STARRS source within 6 arcsec and no Gaia star within 11 arcsec of 13 places. Legacy Surveys catalogue: server error 500.
- **Known asteroids:** JPL identification service, true site and time, box +-0.05 deg, 13 places (DECam 2024 and 21 July 2017, 11 Mt Lemmon): none nearer than 96 arcsec. The other 2017 dates and 2015: not done by me.

## The weak chain (rounds 1 and 2)
- **False starts:** the identical chain on 120 shifted skies: 9 joins in 1,420 night tests (0.6%), no chain with two joins; the real place has 8 of 11. The per-night test is fair (same-size regions, same map); the formal 3 in 10^16 is of the right order **for round 2 alone**.
- **Round 1 is the weak link:** its sum test was designed after the spot was seen: about 1 in 1,000, times perhaps ten tries, so about 1 in 100.
- "16 of 16 positive, S/N 14.5" in `leave_one_out.txt` is biased: every place was first picked as a local maximum.

## Brightness
DECam r and i 22.2 to 22.6 (Gaia G scale); 2015 z 22.9 to 23.4 between programs. Mt Lemmon 22.2 to 22.3, raised by perhaps 0.2 mag through peak picking. TESS 22.2 to 22.8. No contradiction.

## Words
Justified: **linked candidate**. "Seen again" by `tasks/open.md` step 5 needs the chance counted on shifted copies; round 3 has a density estimate,. Not justified: "real distant object" without its doubts, "new", "unknown".

## Corrections
1. SIGNALS, round 3 heading: "linked candidate", with the limits in the same line.
2. Round 3 rule 6 says "before mid 2015"; the step-b image is of 29 October 2015. Say so.
3. Drop the leave-one-out sum as evidence; quote the DECam-only orbit.
4. Say that TESS Sector 56 did not pass (second program: S/N 2.3).
5. Redo the known-object check with the 2015 to 2025 orbit; finish JPL for 2015 and 2017.

**Not checked:** cosmic rays and chip defects beyond the star-shape cut; motion inside a night; lists held back by other teams.
