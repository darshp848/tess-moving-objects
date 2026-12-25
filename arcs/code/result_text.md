# More years for A13, A19 and five more objects

Session arcs-1, 25 December 2026. Made by AI sessions. **No astronomer has checked this work.** Nothing was sent to anyone. Rules, pushed before any image was opened, with three dated additions: `RULES.md`. Positions: `positions.json`. All exposures, also those never opened: `EXPOSURES.md`. Review by another AI session: `REVIEW.md`.

## What it means for each object
- **A19: the arc is now almost nine years, March 2012 to January 2021, instead of two.** 15 more positions on 9 nights. All fit the published orbit; its size stays at 264.8 au. No group of nights can now be moved by more than 0.4 arcsec (before: 17). It no longer hangs on its first and last night.
- **A13: no more single image. Its arc stays November 2015 to November 2017.** We found none that can be opened here and shows it at S/N 5. Added up along the old orbit, Pan-STARRS images of 2010 to January 2015 show it at S/N 13, about 1 sigma from the prediction. That supports the orbit, but it is a sum, and one clause of its rule failed. Subaru images of 2020 to 2024 should show it well; they need an account.
- **A32: the arc is now 20 years, April 2005 to April 2025, instead of six.** Two CFHT images of one night in 2005. It moves between them as predicted. Orbit unchanged.
- **A5: one year more, from March 2015.** Two images that session mpc-2 had measured and left out by a stricter rule. Orbit unchanged.
- **A24: one year more, to August 2024.** Two images 2 minutes apart, one of them 2.3 sigma off. Orbit unchanged.
- **A27 and A2: nothing added.** Both were well tied already. Few more images were opened.
- **No published position or orbit turned out wrong.** There is no `ALERT.md`.

## Added positions
Miss: measured minus the prediction from the old positions alone, east and north. "Second": a second program by a session that knew only image names and places rounded to 2 arcsec. All numbers in arcsec. S/N: first / second program.

| Object | Image | Middle (UTC) | RA (deg) | Dec (deg) | Error E, N | Mag | S/N | Miss E, N | Largest error of the prediction | Second minus first E, N |
|---|---|---|---|---|---|---|---|---|---|---|
@POSITIONS@

Doubts for each position are in `positions.json` under "faults". The main ones:
- **A19, 19 February 2014 (286349)** lies 2.7 sigma east. The second program calls it weak. We let it in after the review, because the written rule does. Without it the orbit changes by 0.02 au.
- **A19, 28 March 2012:** the telescope followed another body, so stars and object are trails 30 pixels long. In a third image a dead column crosses the trail; it is left out by the rules. It lies 0.6 arcsec off (3.5 sigma) in the first program.
- **A19, 6 June 2019:** narrow in the second program, normal in the first.
- **A32, 2005:** one night, one chip; 0.2 to 0.4 mag brighter than expected.
- **A5, 2015:** empty on one other night and in a deep stack only.

## Orbits with and without the added positions
Around the Sun, ecliptic J2000, one date for each object. Errors are formal, 1 sigma. "Range": over all orbits within 3 sigma. "Movable": how far the least tied group of nights could lie elsewhere with one orbit still fitting (3 sigma).

| Object | Positions | Number, nights | Arc | chi-square / free | Chance | a (au) | Range of a | e | i (deg) | q (au) | Movable, arcsec |
|---|---|---|---|---|---|---|---|---|---|---|---|
@ORBITS@

- **A19 in other forms:** without 286349 a = 264.80; with the left-out image 1534608p added too, 264.76 (chi-square 52 for 42, chance 0.14); only images with S/N 8 or more in both programs, 264.83 (`work/A19_fits.json`).
- **A32:** the largest number, 2.2, is now the night of 2005 itself, along the path. The other groups are at 0.3 or less.
- The older notes give a = 265.07 for A19. That is the same orbit at another date.
- A19's errors are too large by 1.5 to 2 times, so its real misfit would be larger but still acceptable. We left them.
- TESS was not used. The A19 orbit moved by less than 0.1 arcsec during the TESS sectors of 2019 and 2021, so the older comparison with TESS still holds.

## Where they are on 15 April 2027, 00:00 UTC
From the center of the Earth. Errors: long and short axis, 1 sigma, arcsec.

| Object | RA (deg) | Dec (deg) | Error before | Error now |
|---|---|---|---|---|
@APRIL@

For A13 the two sums ask for a place 4.2 arcsec east and 1.5 south of this one, inside the error.

## The A13 sum
150 single Pan-STARRS images could hold it; the best alone would give S/N 2.5. We moved the orbit along its one uncertain direction and added the light. Rule first, then the images.
- **Highest at +0.9 sigma, S/N 13.4.** Both halves show it: 2009 to 2012 S/N 4.8, 2013 to January 2015 S/N 12.7.
- **One clause failed:** 2 of 300 control tracks are as high. With single bright outliers cut, a step chosen afterwards, the highest control is 3.6.
- **Doubts:** the light is only 0.64 of the expected, just inside the limit, and weaker in the early years.
- **A second hint:** three night sums from Mt Lemmon (2020 to 2024, branch `archive-hunt`) ask for nearly the same small shift, 1.1 sigma. Their own scatter is larger than their stated errors.
- More in `work/A13_notes.md`.

## How sure are we that these are the same objects?
- **Prediction test first:** two known objects, 2002 MS4 and 2008 KV42, at the same dates and errors. Every prediction from 2002 to 2026 agrees with JPL within 1.4 sigma (`work/test_known.txt`).
- **The reviewer** wrote its own orbit fit, used only the old positions, and found the same misses. It could not break A19 or A32. It did not repeat A5, A24 or the A13 sum.
- **Others see A19 too:** the public catalogue NSC DR2 lists detections within 0.15 arcsec of our orbit on 19 February, 4 and 5 March 2014 and 10 March 2015.
- **Chance:** in all images opened for A19 we expect 0.02 to 0.04 unrelated sources near the places. That is above our limit of 0.01, so our rule asks for two nights; there are nine. For A32: under 0.0002 per image, and the source moves.
- **Empty on other nights:** all places. For A19 on 3 April 2013 only one other night is deep enough.
- **Time against known asteroids:** @AST@. A32, 2005: one asteroid gives +7 +- 2 s, which would move A32 by 0.004 arcsec. A5, 2015: three asteroids, -5 +- 4 s. Not checked: 28 March 2012, 19 February 2014, 26 January 2021 and A24; there the header time stands.

## Exists, but cannot be reached from here
Somebody with access could fetch these. Exact lists with places: `EXPOSURES.md`.
- **A13, Subaru HSC (SMOKA, account needed):** HSCE00202256 (3 January 2020), HSCE00233648, 233652, 233656 (23 October 2020), HSCE00254276 (18 February 2021), HSCE00304730 (27 March 2023), HSCE00323036 (9 April 2024). Expected S/N 18 to 36, a rough guess. **This would help most.**
- **A19, NOIRLab archive:** DECam g, 160 s, 1 to 3 March 2014, four each night (c4d_140301_015042, _042158, _063902, _085108; c4d_140302_014401, _035705, _060722, _082521; c4d_140303_012919, _034135, _055256, _083433); i, 19 February 2014 (c4d_140219_062710, _063020, _063329); r, 17 March 2013 (dec059398, dec059410, dec059422).
- **A19, Subaru HSC:** r, 90 s, 17 March 2015 (HSCA023428XX to 023434XX).
- **A5, Subaru HSC:** 5 March 2017, best HSCA10476225 (r2, 360 s) and HSCA10480825 (g, 180 s).
- **A13, Bok g, January and April 2015:** ksb_150108_055612, _060106, _060554, ksb_150119_051543, _051943, ksb_150415_030652, _031652. Expected S/N near 5.

## What is missing
- No image after January 2021 for A19 and none after November 2017 for A13 could be used.
- ZTF, PTF and SDSS were judged by their depth only; IRSA did not answer. Single Mt Lemmon and Catalina images were not opened. Calar Alto, LBT, WIYN and Javalambre were not searched.
- DECam images that are in neither the Legacy Surveys tables (to September 2024) nor the CADC list could not be searched.
- For A24, A27 and A2 many further images inside the known arc were not opened. A24 was not reviewed.
- The check against known objects was not repeated for the added places.
- The Gaia archive of ESA refused us after too many requests (429). We stopped and used the copy at NOIRLab's Data Lab.
- We searched 1.5 arcsec around each place, not the larger ellipse that the rules allow.

## All images opened
S/N: highest within 1.5 arcsec of the place. Limit: magnitude at S/N 5.

| Object | UTC | Telescope | Image | Band | S/N | Limit | Status | Reason |
|---|---|---|---|---|---|---|---|---|
@OPENED@
