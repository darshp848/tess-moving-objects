# P4 (A36): careful places, more nights

**First version, 25 December 2026, 06:30 UTC. The review and the check against known objects are still running.**
AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**Answer so far: the places are good and the arc is 24 years long. All rules that can be tested now are passed. "Ready for a last check" waits for the known-object check.**
- **Places.** Two programs that share no code measured the images again, the second one blind. They agree to 0.01 arcsec in all six images of the old list that can be measured, also in the two where the older programs differed by 0.2 arcsec.
- **More nights.** P4 is in images of 3 September 2000 (Sloan survey, SDSS), 11 September 2001 (Canada-France-Hawaii Telescope), 19 September 2001 (Sloan) and 11 August 2016 (Dark Energy Camera). Each place was written and pushed before the image was opened. The misses were 0.1, 0.9, 0.1 and 0.1 arcsec.
- **Count: 13 positions on 9 nights, three telescopes, 2000 to 2024.** Needed were 5 on 4 nights.
- **Known?** In no list read so far. But a team (Cheng, Li and Yang) searched the archive of the DECaLS survey, which holds most of the images of 2015 to 2017, for distant objects. They may have it (`known/KNOWN.md`).
- **The older count stays in the record:** of six images that the two programs of `survey-p` share, four agreed and two did not. The new measurement replaces it, as the task says.

## Positions that count
Place of the second program, larger error of the two, in arcsec. "Minus orbit": east and north.

<!--POSITIONS-->

## Orbit
From these positions alone: no TESS, no sums of images. Heliocentric, ecliptic J2000. Errors are 1 sigma and formal.

<!--ORBIT-->

## Rules
From `tasks/mpc-final.md` and `tasks/mpc-final-2.md`, unchanged.

<!--RULES-->

<!--GROUPS-->

<!--NIGHTS-->

## Doubts
1. **Twice my first program did not do what the written rule says, and I saw it only after the numbers** (`JOB1.md`). Run exactly as it was, it rejects 29 October 2015 (axis ratio) and 25 July 2017 r (light of a neighbour 3.4 arcsec away). Both pass the rule as written, the first barely. **Without both, 11 positions on 8 nights are left and all rules still pass** (chance 0.42, largest possible shift of a group 1.6 arcsec).
2. **11 September 2001, B image:** the source is there in both programs and moved by 0.16 arcsec in 198 seconds, as P4 should. But my program finds it 1.6 mag brighter than expected in B, over the limit of 1.0, so it does not count. The zero point in B was rough. A better one from Pan-STARRS stars, made afterwards (`code/bzero.py`), gives B 22.4 +- 0.3, 0.8 mag brighter than expected. The image stays out.
3. **21 August 2017** lies 0.23 arcsec off the orbit in both programs (1.9 sigma). The seeing was poor.
4. **Chance in the Sloan frames:** the second program accepted a source in 2 control regions there. These regions are 25 arcsec wide, and P4's search region is 1.5 arcsec wide. In my program at most 1 of 1,000 moved regions held a passing source. The Sloan g frame of 2000 and the i frame of 2001 lie 0.27 and 0.28 arcsec off the orbit (2.0 and 1.8 sigma or less). They count, because both programs accept them.
5. **Not independent:** both programs use the same pixels and the same star catalogue, and Claude models wrote both.
6. **TESS Sector 56 did not pass** in `survey-p`. It was not tried again. TESS and Mt Lemmon are not in this fit.

## Measured, but not counted

<!--LEFT-->

## Images looked for
`pred/step1.md` and `pred/step2.md` list what was found, what holds P4 and what was not opened. No public image from 2002 to 2014 that could show P4 at S/N 5 was found: CFHT MegaCam of 2008 misses it by 63 arcsec, and the Sloan frame of 2008 has it at the edge. Pan-STARRS would give S/N 2 to 3.5 per image.
