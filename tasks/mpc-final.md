# Last check before nine objects are reported

Written 24 December 2026, before any of these fits was run. The owner has allowed the lead assistant to send every object that passes to the Minor Planet Center and then to SkyDex. **You send nothing to anyone.** Work on branch `mpc-final`, push there only.

## Input
`assistant/report/mpc-final/TMOA02.psv`, `05`, `11`, `13`, `14`, `19`, `24`, `27`, `32` on `main`: only positions that two separate measurements accept (`assistant/reviews-by-gpt/cloud-mpc-comparison.md`).
**TMOA11 and TMOA32 may still get more positions.** Start with the other seven. Then wait for the file `assistant/report/mpc-final/READY` on `main` (look every 2 minutes, until 23:20 UTC at the latest), fetch again and use the files as they are then. If one of the seven has changed by then, repeat it.

## For every object
1. **Fit one orbit** to the positions of the file alone, with the errors of the file, by two programs that share no code: `tools/splits.py` (branch `tools-1`; add station U90 = 248.400110, .849450, .526507) and one public program that works on your machine (look at branch `bench-1` for which ones already run: ASSIST/layup, Find_Orb, OpenOrb). No TESS, no sums of images.
2. **Leave-out tests** with `splits.py`.
3. **Range of orbits:** which orbits within 3 sigma are left, and is one of them unbound or inside 5 au?
4. Read the notes `mpc/<object>.md` (branches `mpc-1`, `mpc-2`, `mpc-3`) and Astra's reports (`assistant/reviews-by-gpt/cloud-mpc-*.md`). Say in one line each what the doubts are, and whether anything in them speaks against reporting.
5. **File check:** every line of the file against the `.json` of the session that measured it: time is the UTC middle (header start + half the exposure), place, error, band, station. No date in the future, no line twice.

## Pass
All of these, fixed now:
- both programs fit all positions: chance of chi-square at least 0.001, no position off by more than 3.5 sigma in either axis;
- the two programs put the object within 0.1 arcsec of each other at every reported time;
- `splits.py` does not flag the object;
- every orbit within 3 sigma is farther than 5 au from the Sun at the time of the positions;
- at least 5 positions on at least 4 nights in at least 2 years (or a year apart);
- no known object, and no isolated tracklet of others, was matched in the checks of today;
- no error in the file check.

An object that misses one of these **fails**; say which one and why. Do not change a rule. Do not drop a position to make an object pass. A doubt that is not in the list goes in the notes and does not make an object fail, but say it clearly if you would not report the object yourself.

## Output, on branch `mpc-final`
- `mpc-final/RESULT.md`: first the table object, PASS or FAIL, positions, nights, rms, chance, largest residual in sigma, largest difference between the two programs, main doubt in plain words. Then details.
- `mpc-final/orbits.json`: for each object, from `splits.py`: heliocentric, J2000 ecliptic a, e, i, node, peri, M, epoch (JD TDB), q, distance from the Sun at the epoch, 1-sigma errors of a, e, i, q, rms per axis, chi-square, degrees of freedom; the same elements from the second program; H and band if the file has magnitudes (G 0.15); the predicted place on 1 February 2027 with its error.
- Push after each object. Final push with RESULT.md complete by **23:35 UTC**.

No one has checked this work who is an astronomer; say so. Plain words. No personal data, no local paths. Contact nobody, publish nothing.
