# Last check of A35 before it is reported

Written 25 December 2026. Work on branch `mpc-final-4`, push there only. **You send nothing to anyone.** The owner has allowed the lead assistant to report A35 to the Minor Planet Center and to put it on SkyDex if it passes the same checks as the nine objects before it. A33 and A34 are not part of this.

## Input
Branch `report-4`: `assistant/report/mpc-a35/TMOA35.psv` and `report-4/HOW.md` (which positions are in, which are out, and the rule, which was in use before for A19, A24 and A32). The measurements are on branches `open-1` (`open/C76.md`, `open/positions.json`, `open/second/`) and `three-1` (`three/RESULT.md`, `three/REVIEW.md`, `three/positions.json`, `three/second/`).

## Do this
1. **Everything that `tasks/mpc-final.md` asks** for an object: the fit by `tools/splits.py` (branch `tools-1`; stations W84 and X11, take their constants from the Center's list of observatory codes) and by one public program, the leave-out tests, the range of orbits within 3 sigma, the file check line by line against the image headers. Same pass rules, word for word.
2. **The group rule of `tasks/mpc-final-2.md`:** no group of nights may be movable by more than 10 arcsec. Test also: without 2016, without the VST night, without 2024.
3. **The positions that were left out** (2013, 2014, June 2019, 7 November 2020, 3 July 2023, one VST frame): where do they lie against the orbit from the file alone? They do not go into the file whatever you find. Say it plainly if one of them speaks against the object.
4. **Two of the kept ones deserve doubt first.** 1 October 2019: `open-1` did not count it, because 16 of 100 moved places held a source too, with the orbit of that time. With the orbit from all other nights of the file: how large is the region now, and how often does a moved region of that size hold a source? 20 November 2018 (VST): S/N near 6 in both frames; is there anything at the place in the deep KiDS images of other nights, or in DECam images?
5. **Whose images are these?** Above all program 2016B-0288 (Dark Energy Camera, VR filter, exposures of 400 s at one pointing on 1, 2, 4 and 5 September 2016): what was it for, who led it, and did it search for distant objects? At S/N 47 its team had every chance to see this object. Look for lists of objects from it and from 2014B-0404, 2019A-0305 and KiDS (Mahlke et al. 2018 published moving objects from KiDS), and compare them with the place, the motion and the brightness at that date. Then once more: listed objects of all classes (JPL and the Center's orbit files, with a test object that shows that the query works) and isolated tracklets at the 10 nights of the file.
6. **Is it one object and is it the TESS signal?** How far does the orbit from the file alone pass from the TESS track of Sector 69, in units of its error?

## Output
`mpc-final-4/RESULT.md`: first line **PASS** or **FAIL** with the first 16 characters of the file's sha256, then the main doubt in one sentence, then the tables. `mpc-final-4/orbits.json` in the layout of `mpc-final/orbits.json`. A position that fails is named; do not change a rule and do not drop it silently. If A35 turns out to be known, or a list of another team holds it, push `ALERT.md` at once.
A reviewer on the Fable model gets the file and the code, not your numbers, and says whether it would report the object.
No astronomer has checked this work; say so. Plain words, no personal data, no local paths. Contact nobody, publish nothing.
