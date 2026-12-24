# Do the early and late sightings of A14 and A11 belong to the same object?

Written 24 December 2026. Work on branch `link-1`, push there only. **You send nothing to anyone.**

## The question
Our reported positions of A14 lie in two groups, December 2009 and December 2018. The last check (`mpc-final/RESULT.md` on branch `mpc-final`) and `TOOLS.md` on branch `tools-1` show that the 2009 group could lie minutes of arc elsewhere along one line and one orbit would still fit. A11 has the same weakness between its single image of 13 August 2014 and the nights of October and November 2018. For both the link rests on TESS and on added-up images, which are not in the report files (`assistant/report/mpc-final/TMOA14.psv`, `TMOA11.psv` on `main`).

## The work
1. **Rules first.** Push `link/RULES.md` before you open an image: what counts as a detection, what counts as a proven link, and the limits. Do not change them later without saying so.
2. **Predict** both objects for every year from the orbit that uses all evidence, TESS included, with the error ellipse. Say which evidence goes in.
3. **Search** public archives you can reach for single exposures that close the gaps: A14 in 2010 to 2017 and after 2018, A11 in any year except 2014 and 2018. CADC (MegaCam, and the pointing search SSOIS) and the Legacy Surveys usually answer cloud machines; NOIRLab's archive usually does not. Also Pan-STARRS warps, ZTF single exposures, SDSS, Catalina and Mt Lemmon, ESO and others. List what exists but cannot be reached.
4. **Measure** each candidate by the rules of `mpc/RULES.md` (branch `mpc-1`): Gaia DR3 with proper motion, UTC middle of the exposure, S/N 5 or more in one image, nothing at the same place on two other nights, a known asteroid in the same image as a check of time and place.
5. **Chance.** How many unrelated sources that vanish on other nights would fall into the ellipse? Count them in control areas beside it.
6. **The main test.** By how much can each group of nights be moved, with one orbit still fitting, without and with the new positions? Do the same with the TESS positions at honest errors, so that it is clear how much of the link TESS alone carries.
7. A reviewer on the Fable model sees data and code, not your conclusion, and tries to break the link.

Another AI system (GPT) works on the same question. Do not look for its result; if both find the same image, we want two separate measurements.

## Output on `link-1`
`link/RESULT.md`: verdict first, one line each for A14 and A11: **link shown by single images alone**, **link shown only with TESS**, or **link not shown**. Then: would you report the object now, yes or no, and with which sentence of doubt. Then the table of all exposures looked at, with S/N or limit. New positions also in `link/positions.json` in the layout of `tasks/mpc-report.md`.
Push A14 as soon as it is done. Everything by **00:15 UTC on 25 December 2026**. If time runs short, say what is missing.

No astronomer has checked this work; say so. Plain words. No personal data, no local paths. Contact nobody, publish nothing.
