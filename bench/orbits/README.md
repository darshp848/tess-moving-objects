# Orbits: ours against find_orb and layup

24 December 2026. Made by an AI session; no astronomer has checked it. Rules: `BENCH-RULES.md`, part 1 and its later changes.

**Programs.** O1 = `mpc/code/orbit.py` (branch `mpc-1`), O2 = `mpc/code/orb.py` (branch `mpc-3`), both unchanged apart from a table of planet places that makes O1 faster (difference under 0.00001 arcsec). find_orb of Bill Gray, version of 18 November 2026. layup 1.1.0 (Smithsonian), with both of its fitting methods, "cartesian" and "bk_native".

**How the integrators were tested.** JPL's own position and speed of 14 objects on one date, carried by O1 and O2 to every date used here (2013 to July 2027): the largest difference from JPL's places is 0.00001 arcsec (`hzcheck.json`).

## Results
**Same orbits, same misses. No difference shown between ours, layup and find_orb. We keep ours.** A miss is the distance on the sky between the predicted place and JPL's place, in arcsec.

| Test | Arcs | Median miss, O1 | layup | find_orb | Paired ratio, outside over O1 (95% range) |
|---|---|---|---|---|---|
| real positions, left-out nights | 69 | 0.414 | 0.414 | 0.414 | layup 1.000 (1.000 to 1.000), find_orb 1.006 (0.91 to 1.03) |
| JPL places plus known noise, left-out nights | 138 | 0.228 | 0.228 | 0.227 | layup 1.000 (0.99 to 1.01), find_orb 0.998 (0.91 to 1.05) |
| the same, three dates in 2027 | 138 | 6.05 | 6.04 | 5.65 | not worked out |

**Are the stated errors honest?** Share of the true places inside the stated 68% and 95% limits (95% range, drawn object by object):

| Test | O1 = layup | find_orb as it comes | find_orb without its own widening factor |
|---|---|---|---|
| real positions, left-out nights | 65% (55 to 74), 93% (88 to 97) | 90%, 98% | 64%, 93% |
| known noise, left-out nights | 64% (59 to 69), 95% (89 to 99) | 84%, 99% | 61%, 94% |
| known noise, 2027 | 60% (53 to 67), 95% (90 to 99) | 82%, 99% | 58%, 94% |

find_orb multiplies its errors on purpose by a factor that is above 1 for few positions (`orb_func.cpp`, "sigma_squared"). With the factor taken out it gives the same errors as ours. So neither is "wrong"; find_orb is more careful with few positions.
The 60% for 2027 looked a little low for O1 and layup, so O1 got 500 fresh noise draws on arcs M and S (`more.py`, one date, 1 April 2027): **67.8% and 95.0%** inside. The low value was luck. The errors of O1 are honest, **if the errors given for the positions are right**. That is what part 2 tests.

**Our own ten objects.** Checked twice: the positions of branches `mpc-1` to `mpc-3` at 21:56 UTC (`res_nine.json`), and the nine report files on `main` at commit `b5a9b1c5` (`assistant/report/mpc-final/`, not sent when read) together with A1 as sent. The table is for the second set (`res_final9.json`).

| Object | Positions | Misfit (chi-square) of O1, numbers | Orbit size, heliocentric, au | layup minus O1 on 1 April 2027, arcsec | find_orb minus O1, arcsec | the same in combined errors, largest of 5 dates | Error of the place, O1, arcsec | the same, find_orb |
|---|---|---|---|---|---|---|---|---|
| A1 | 11 | 12.84 of 22 | 45.8330 +- 0.0011 | 0.000 | 0.003 (11 used) | 0.08 | 0.124 | 0.146 |
| A2 | 15 | 16.88 of 30 | 33.0662 +- 0.0006 | 0.000 | 0.002 (15 used) | 0.03 | 0.069 | 0.077 |
| A5 | 13 | 14.61 of 26 | 47.5341 +- 0.0014 | 0.000 | 0.004 (13 used) | 0.03 | 0.116 | 0.132 |
| A11 | 7 | 12.71 of 14 | 54.0428 +- 0.22 | 0.007 | 3.740 (7 used) | 0.04 | 145.71 | 222.321 |
| A13 | 10 | 11.1 of 20 | 69.8361 +- 0.034 | 0.000 | 0.022 (10 used) | 0.02 | 5.79 | 6.399 |
| A14 | 21 | 20.53 of 42 | 27.1801 +- 0.021 | 0.008 | 56.7 (21 used) | 0.34 (first set) | 130.206 | 108 (first set) |
| A19 | 8 | 10.83 of 16 | 264.5189 +- 0.24 | 0.000 | 0.459 (8 used) | 0.12 | 3.408 | 4.603 |
| A24 | 28 | 40.68 of 56 | 22.1661 +- 0.00035 | 0.000 | 0.024 (28 used) | 0.13 | 0.13 | 0.149 |
| A27 | 17 | 17.6 of 34 | 66.1617 +- 0.0059 | 0.000 | 0.077 (17 used) | 0.14 | 0.617 | 0.65 |
| A32 | 14 | 10.0 of 28 | 52.9124 +- 0.0026 | 0.000 | 0.005 (14 used) | 0.1 | 0.103 | 0.11 |

Orbit sizes are for the middle of each arc, read from the Sun's place on that date, so they differ a little from those in the reports.
For A14 find_orb gave an error of 7,917 arcsec in this run and 108 in the first run, from the same places (two station codes changed). Its written error table seems to come from an earlier step here, so the row shows the first run. Why, was not found out.

All programs find the same orbit from the same positions. No alarm was needed. This does not test the positions themselves, nor that all of them belong to one body: a wrong link would pass here if it fits.

**A32:** the eight later places (2021 to 2025) lie 1.7 to 1.9 combined errors from the orbit of the first six (2 arcsec in 2022, 22 in 2025). All miss the same way, so this counts as one test, passed. With them the error for 2027 falls from 27 to 0.1 arcsec.

**Before pointing a telescope at A11 or A14** with these files alone: their places for April 2027 are only good to about 146 and 130 arcsec (one sigma). A13 6, A19 3.4, all others under 1.

**A failure of ours:** O2, started by us at 15, 25, 40 and 60 au, ended on a wrong orbit for A14. The misfit shows it at once (chi-square about 600,000 instead of 21). The report for A14 rests on O1, which is right here.

**Starts.** Without help O1 solved all 69 real arcs; layup 56 (first method) and 54 (second); find_orb kept every position in 59, and in the other 10 with its outlier cut switched off. O1 here tries four distances, so this compares ways of starting, not fits.

**What the reviewer changed.** The first run held one exposure twice in three arcs (an old measurement and its repeat). find_orb left such pairs out, ours counted them twice. The arcs were mended and run again; find_orb's two "failures" went away. The reviewer also found the widening factor. Its report, written before the repair: `bench/review/orbits.md`.

## What find_orb and layup need on arcs like ours
- find_orb decides by itself which planets pull on the object. For distant objects it often leaves some or all out. Set `PERTURBERS=7fe` in `environ.dat`. Read the final orbit from `elements.txt`; the state in `covar.json` can be from an earlier step.
- `fo` writes its result files only with `-O folder`.
- find_orb's list of telescopes does not know the new code U90 (Mayall Telescope). It then leaves those positions out without stopping. Three positions of A13 went missing this way until the line was added to `ObsCodes.htm`.
- layup's command line gives every position an error of 1 arcsec. The Python call with `weight_data="supplied"` uses the errors in the file.
- Both sometimes find no first orbit on arcs with few nights. Both then fit well from a rough start.

## Files
`pick.py` chooses the objects, `prep.py` cuts the arcs and asks JPL, `bench_orb.py` runs the programs, `runbc.py` the two tests, `run9.py` our own objects, `ana.py` the numbers. Folder paths are those of this machine. `outside_check.py positions.psv` fits any position file with layup; `--test` takes about 10 to 20 seconds.

## Limits
- The 14 known objects come no closer to the Sun than 30 to 45 au. Nearer objects such as A14 and A24 were not tested against a known answer.
- Three of the 14 were found in a first random pass and put at the head of the list; the rest follow a fixed random order.
- The second layup method was not run on the known-noise test, and O2 only on 17 arcs there.
- In the test on real positions JPL's orbit rests partly on the same positions.
- The stated error of 0.10 arcsec for the known objects is ours; the Minor Planet Center's list gives none.
- Fits of the same object with different arcs are not independent. Ranges for the ratios are drawn object by object; the ranges for the shares treat arcs as independent and are therefore too narrow.
