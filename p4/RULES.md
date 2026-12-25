# Rules of session p4-1 (P4, from now on A36)

Written 25 December 2026, 05:45 UTC (machine clock), before this session opened an image or compared a list. **AI programs do all of this. No astronomer has checked it. Nothing is sent to anyone.**
Not blind: I have read the notes, places and orbits of `survey-p`. I know that by the older count four of six images agree and two do not. That count stays in the record. The measurement below replaces it whatever it gives. **There is no third try**, and no setting is changed after a place has been seen.

## Job 1: two new measurements
**Images: seven.** `P4second/result.md` (branch `survey-p`) lists seven DECam images, and 22 August 2017 is one of them; the task counts it apart. 488158-N1 z, 660462-N26 r, 660463-N26 g, 661964-N27 r, 669945-S28 r, 670328-N27 r, 1321786-S11 i. Pixels: Legacy Surveys viewer, calibrated image and mask, as in `three-1`.

**First program:** `tie.py`, `imgs.py`, `final3.py` of `three-1`, copied to `p4/code/`, settings unchanged: plane tie to Gaia DR3 at the date of the image, fixed star width, error from planted copies. It knows the place: it takes the highest peak within 1.0 arcsec (the setting of `final3.py`) of the orbit in `P4r3/orbit.json`. Run by me.

**Second program:** `measure2.py` of `three-1`, second-order tie to Gaia DR3, own detection. Only changes allowed: the region (radius 10 arcsec instead of 4), the file names, more than one region per image. Run by a subagent that gets `p4/second/list.json`: 21 regions of 10 arcsec radius on the seven images. One region per image holds the old place of P4, up to 6 arcsec from the center in a random direction; two are control places with no Pan-STARRS source within 6 arcsec and no Gaia star within 8. It does not know which are which, nor that there are controls at a fixed share, nor any earlier place. The key is kept outside the repository; SHA-256 of the key file: `b9ed68fa0faef31e34d3ed0f6a2f1a7c284b39a8c57a580ab70c74e21822dde0`. It is pushed after both results.
Limits of the blinding: both programs use the same pixels and the same star catalogue, both were written by Claude models, and the older places are in this repository on another branch; the subagent is told not to look there.

**A program accepts a source** if (rules 1 to 8 of `arcs/RULES.md`, branch `arcs-1`):
1. S/N 5 or more;
2. width 0.70 to 1.40 of the stars, axis ratio below 1.6; below S/N 8 the central 95% of planted copies of the same brightness may stand in;
3. nothing (S/N under 3.5 within 1.0 arcsec) at that sky place on two other nights deep enough to show it at S/N 5; if there are fewer, a deep catalogue or stack stands in and is named;
4. no fixed source within 2.0 arcsec brighter than 2.5 mag below it;
5. the fit box is on the chip; nearer than 30 pixels to the edge is named;
6. no flagged pixel within 4 pixels of the center;
7. 15 or more Gaia stars in the tie;
8. time = header start (UTC) plus half the exposure.

**A position counts** if both programs accept a source, their places differ by at most 0.15 arcsec per axis and 3 combined errors, and their times agree within 1 s (rule of `report-4/HOW.md`). If the second program accepts two or more sources in the region, the image counts only if one of them alone agrees with the first program, and this is named as a doubt.
The place and the larger of the two errors are kept as in `report-4/HOW.md`: place of the second program.
Order: this file and the list are pushed, then images are opened. Each program's result is pushed before the two are compared.
**Test of the second program:** number of accepted sources in the 14 control regions. If more than one control region holds one, the second program does not tell P4 from chance, and I say so.

## Job 2: more nights
`arcs/RULES.md`, "A position is accepted only if" 1 to 9, "The arc is called longer only if" a to c, and `three/RULES.md`, "Job 2", unchanged. For each new image the name, the place, the error, the expected S/N and the region stand in `p4/pred/` and are pushed before it is opened.
- Orbit for the predictions: fitted to the positions that count after job 1. If they are fewer than five, the orbit of `P4r3/orbit.json` is used, and this is said.
- Region: 3 sigma with errors doubled, at least 1.5 arcsec.
- Expected magnitude: from the r and i images. Images with expected S/N under 3 are listed, not opened; 3 to 5 only if time is left.
- Nearest dates first, then a new fit, then the next.
- A new position counts for job 4 only if both programs measure it by the rules of job 1. In job 2 the second program is run on the region of the prediction with at least as many controls, by the subagent, if time allows; otherwise by me, and then it is marked "second program not blind".
- Mt Lemmon nights give no position for a report. TESS Sector 56 is not tried again.

## Job 3: known objects, and whose images
As `mpc-final-4/known.md`. Listed objects of all classes within 3 arcmin at every night; a listed body is a match only if its motion or orbit fits too. Isolated tracklets within 3 arcmin of the path, any year, and within 7 days of each night. Controls: Eris or a like object, a numbered asteroid, planted tracklets. For each program: title, purpose, whether its team searched for distant objects. If P4 is a listed object, `ALERT.md` is pushed at once.

## Job 4: count
Pass rules of `tasks/mpc-final.md` (both orbit programs fit, chance at least 0.001, nothing over 3.5 sigma; places within 0.1 arcsec of each other; no flag of `splits.py`; farther than 5 au within 3 sigma; at least 5 positions on 4 nights over a year; no match; no error in the file check) and the group rule of `tasks/mpc-final-2.md` as measured in `mpc-final-4/RULES.md` (groups with no gap over 60 days; each could shift by at most 10 arcsec; a real shift of 10 arcsec raises chi-square by more than 9).
No position is dropped to make it pass. **"Ready for a last check"** only if all of these hold; otherwise "not ready" and what is missing.
