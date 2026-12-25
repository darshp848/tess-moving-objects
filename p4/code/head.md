# P4 (A36): ready for a last check

25 December 2026, session p4-1. AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**Ready for a last check.** P4 passes every rule of `tasks/mpc-final.md` and the group rule. "Ready" is about places, orbit and lists. Whether to report it is the owner's decision.

- **Places: good to about 0.05 to 0.15 arcsec.** Two programs that share no code measured the images again, the second one blind. In the six old images that can be measured they agree to 0.01 arcsec. That includes the two where the older programs differed by about 0.2. The blind program accepted P4 in all six and nothing in ten control regions.
- **More nights: the arc is now 24 years instead of 9.** P4 is in images of 3 September 2000 (Sloan survey, SDSS), 11 September 2001 (Canada-France-Hawaii Telescope), 19 September 2001 (Sloan) and 11 August 2016 (Dark Energy Camera). Each place was pushed before the image was opened. The sources lay 0.1, 0.9, 0.1 and 0.1 arcsec from it.
- **Count: 13 positions on 9 nights, three telescopes.** Needed were 5 on 4. **A more careful set has 11 on 8 nights and passes as well.** It leaves out the two positions the reviewer would drop. I would use that set for a report. (Chosen after the numbers were known; both sets pass.)
- **Known? In no list we could read. But others may have it.** Cheng, Li and Yang searched the archive images of the DECaLS survey for distant objects, and 7 of the 13 positions come from that survey. Six detections of P4 are also rows of a public catalogue, the NOIRLab Source Catalog. At least three groups searched it for moving objects: OrbitSift, Giorgi, and the Asteroid Institute. We do not know what they hold back. Evidence: `known/KNOWN.md`.
- **Review:** a Fable session measured the images with its own code and could not break the claim (`REVIEW.md`). Its places agree within 0.06 arcsec. It keeps the words "linked candidate".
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

## The same rules without doubtful positions

<!--VARIANTS-->

**What carries the group rule are the Sloan positions of S/N 7 to 8.** Without them it passes by a hair (9.05 arcsec, limit 10). Without them and 29 October 2015 it fails (10.7).

## Doubts
1. **Twice my first program did not do what the written rule says, and I saw it only after the numbers** (`JOB1.md`). As it ran, it rejects 29 October 2015 (long shape) and 25 July 2017 r (light of a neighbour 3.4 arcsec away). I count both by the rule as written. The reviewer accepts the second and not the first: long shape, S/N 6 to 7, and a single Pan-STARRS detection within 0.1 arcsec of the place.
2. **Sloan i frame of 19 September 2001:** S/N 5.3 and 5.2 in the two programs, but the reviewer's detection finds nothing there, and its light at the place gives 4.3 to 5.0. The reviewer would leave it out.
3. **B image of 11 September 2001:** the source is there and moved 0.16 arcsec in 198 seconds, as P4 should. My program finds it 1.6 mag brighter than expected, over the limit of 1.0, so it does not count. A better zero point, made afterwards, leaves 0.8 mag. Not explained. The brightness in the g images also differs, by 0.3 mag in my program and 0.6 in the reviewer's.
4. **An asteroid was near in 2001.** (363977) lay 73 arcsec from P4's place and moves 13 times faster. The reviewer finds it in the same two images, 0.1 arcsec from its listed place. So it is not our source, and the camera's clock is right to about 6 seconds.
5. **21 August 2017** lies 0.2 arcsec off the orbit in all three measurements (under 2 sigma). The Sloan g frame of 2000 and i frame of 2001 are off by about 0.3 (2 sigma or less).
6. **Chance in the Sloan frames:** the blind program also accepted a source in two control regions there. These are 25 arcsec in radius, and P4's search region was 1.5. In my program at most 1 of 1,000 moved regions held a passing source.
7. **Time of the Sloan frames:** it is not certain which moment the header means. That is at most 54 seconds, or 0.04 arcsec.
8. **Not independent:** all programs use the same pixels and the same star catalogue, and Claude models wrote all of them.
9. **2024 rests on one image.** TESS Sector 56 did not pass in `survey-p` and was not tried again. TESS and Mt Lemmon are not in this fit.

## Measured, but not counted

<!--LEFT-->

## Images looked for
- `pred/step1.md` and `pred/step2.md` list what was found, what holds P4, and what was not opened.
- Between 2001 and 2015 no usable public image was found that shows P4 at S/N 5. CFHT MegaCam of August 2008 misses it by 63 arcsec. The Sloan frame of October 2008 has it at the very edge. Pan-STARRS would give S/N 2 to 3.5 per image.
- From 2018 on, only the image of 26 August 2024 was found. The NOIRLab archive list did not answer for these years, so newer DECam images may exist.
- **Not searched:** ZTF (too shallow for P4), Subaru beyond the list of the Canadian archive (its archives ask for a login).

## Limits of the known-object check
JPL gave no answer for asteroids of all kinds on 3 September 2000, 11 and 19 September 2001 and 29 October 2015. SkyBoT and our own computation answered for these nights. For 11 September 2001 JPL Horizons gave the place of the one asteroid nearby. The tables of the two Sloan searches for moving objects could not be read. P4 moves too slowly for both. The comparisons used the orbit of 11 positions, which differs from the final one by 0.02 arcsec at most.

## What a last check should do
1. Decide which set to use. I suggest the 11 positions without 29 October 2015 and the Sloan i frame.
2. Let a model of another family measure the images, as planned for A35.
3. If it is ever reported: say that the DECaLS images were searched by others before.

## Files
`positions.json`, `orbits.json`, `variants.json` (the sets above), `left_out.json`, `filecheck.json` (times, places, errors, stations of all 13 lines: no fault), `first*.json` and `second/` (the two programs; keys of the blind lists), `REVIEW.md`, `known/`. `RULES.md` holds the rules, pushed before any image was opened.
