# Independent review of the added positions of TMOA19, TMOA32, TMOA24

Made by an AI program (Claude). No astronomer has checked this. Nothing was sent to anyone.
Own orbit program: N-body with the Sun and eight planets from DE440s, own light time, no code of the reviewed session.
**Leave-night-out and the group rule were done only in the linear form (from the Jacobian of the joint fit). The real refits after a 10 arcsec shift were not done by me.**

| object | file sha256 (16) | file check | fit old | fit old + added | added vs old orbit (limit 3.5) | leave one night out, linear (largest, in combined errors) | largest linear 3 sigma group shift (limit 10 arcsec) | verdict |
|---|---|---|---|---|---|---|---|---|
| TMOA19 | c8b8d4b9c61afda8 | no error | 8 pos, chi2 10.8 / 10, chance 0.37, largest 1.79 sigma | 14 pos, 11 nights, 8 groups, chi2 13.5 / 22, chance 0.92, largest 1.82 | largest 0.51 | 1.93 (2019-01-28, old) | 0.57 arcsec (2014-03-05) | PASS on all rules I checked |
| TMOA32 | 1370031e328463ad | no error | 14 pos, chi2 10.0 / 22, chance 0.99, largest 1.81 | 16 pos, 12 nights, 7 groups, chi2 10.9 / 26, chance 1.00, largest 1.70 | largest 0.25 | 1.88 (2019-02-24, old) | 2.20 arcsec (2005-04-15, the added night) | PASS on all rules I checked |
| TMOA24 | 693f677273c9de49 | no error | 28 pos, chi2 40.7 / 50, chance 0.82, largest 1.43 | 30 pos, 18 nights, 8 groups, chi2 46.5 / 54, chance 0.76, largest 2.06 (added 1320908, east) | largest 2.24 (1320908, east) | 2.41 (2023-07-31, old); added night 2.24 | 0.23 arcsec | PASS on all rules I checked |

Not checked by me: second program within 0.1 arcsec, the flags of splits.py, the range of orbits (5 au), known objects, the real 10 arcsec refits. The least linear rise of chi-square for a 10 arcsec shift is 186 (TMOA32, 2005 night); all others are over 2700.

Elements (heliocentric ecliptic J2000), old + added:
- TMOA19, epoch JD 2458480.0 TDB: a 264.53 au, e 0.9241, i 108.220, node 350.129, peri 260.705, M 359.019, q 20.091 au. Old alone: a 264.51, the rest the same to the digits shown.
- TMOA32, epoch JD 2459687.0 TDB: a 52.913 au, e 0.6265, i 24.662, node 268.948, peri 317.112, M 355.786, q 19.761 au. Old alone: a 52.913.
- TMOA24, epoch JD 2458027.0 TDB: a 22.166 au, e 0.3303, i 30.136, node 7.886, peri 16.972, M 314.054, q 14.845 au. Old alone: the same to the digits shown.

Added positions against the orbit of the old ones alone (miss east, north in arcsec; error of the prediction; in combined errors):
- TMOA19 2013-04-03: -0.11, -0.15; 0.54, 0.70; -0.20, -0.21
- TMOA19 2014-03-05: -0.16, -0.06; 0.45, 0.51; -0.34, -0.12
- TMOA19 2015-03-10 (420184): -0.03, -0.07; 0.30, 0.35; -0.11, -0.19
- TMOA19 2015-03-10 (420185): -0.01, -0.18; 0.30, 0.35; -0.03, -0.51
- TMOA19 2019-06-06: 0.01, 0.06; 0.09, 0.07; 0.11, 0.46
- TMOA19 2021-01-26: -0.02, -0.02; 0.09, 0.11; -0.22, -0.15
- TMOA32 2005-04-15 (789146): 0.16, -0.03; 0.62, 0.39; 0.25, -0.08
- TMOA32 2005-04-15 (789147): 0.14, -0.07; 0.62, 0.39; 0.23, -0.18
- TMOA24 2024-08-24 (1320908): 0.23, 0.09; 0.03, 0.04; 2.24, 0.96
- TMOA24 2024-08-24 (1320909): 0.05, 0.03; 0.03, 0.04; 0.48, 0.27

## File check (all 10 added lines, against both records)
- Every line: second-2 label "seen", S/N 7.2 to 17.6; the two places differ by at most 0.051 arcsec and 0.25 combined errors; times agree within 0.1 s.
- Place is that of second-2 to all 7 digits. Error is the larger of the two in every line. Station, exposure time, program as in the record. Magnitude is that of arcs-1.
- No line twice. None within 60 s or at the place of a position sent before.
- Comments are true: TMOA19 8 sent before, 5 nights 2013 to 2021; TMOA32 14 sent before, 1 night 2005; TMOA24 28 sent before, 1 night 2024.
- Left out, rightly: 1534610p of 2012 (seen, but 0.177 arcsec apart in RA, over 0.15); DECam 414278 of 2015-02-25 (counts by the numbers, but second-2 says by the strict reading of its rule 4 it is "not seen": a stack source of S/N 7.2 lies within 1 arcsec, so it may be a fixed source). All other places of arcs-1 are "not seen", "not usable" or "not measured" in second-2.
- Doubts named by a session on lines that are in the file:
  - TMOA19 DECam 862902 (2019-06-06): arcs-1 says narrow and long in its second program, "a cosmic ray on top is possible"; second-2 says a fixed star lies 3 arcsec away and may pull the place. Neither says the source is something else, so by the letter it counts. It fits the old orbit to 0.06 arcsec with a prediction error of 0.09 arcsec.
  - TMOA32 789146: second-2 changed its sharp-pixel test after seeing the first number, and says so.
  - TMOA19 193623: only one other night is deep enough in arcs-1.
  - TMOA24: seeing 1.6 arcsec; arcs-1 found 1320908 2.3 sigma east of the orbit.

## Code read (part2.py, shift10.py), not run
- part2.py takes "counts" from compare.json (not given to me). It does not test the doubt clause, S/N or label itself, and it does not test the comment lines. My own recount agrees for all 10 lines.
- part2.py: the result of rule 3 is printed and stored but is not added to the list of errors. A reader of only "errors" would miss a failure.
- shift10.py: a refit that does not converge leaves a high chi-square and so counts as a pass. Three starts reduce this. The control at the linear limit (rise near 9) is stored but not enforced. A refit that crashes fails the object, which is the safe side.
- No sign error or wrong column found by reading.

## Station constants
The constants given to me differ from those in splits.py: W84 0.865097, -0.500984 against 0.865572, -0.499793 (about 3 km and 8 km); T14 longitude 204.530444 against 204.531090. The effect at 20 au is under 0.001 arcsec.

## Would I send?
- TMOA19: yes. Main doubt: four of the five added nights have one position or one pair at S/N 5 to 9, and 862902 has a shape doubt.
- TMOA32: yes. Main doubt: both added positions are from one night in 2005, 14 years before the rest; they rest on one CFHT night.
- TMOA24: yes. Main doubt: the two added positions, two minutes apart, differ by 0.18 arcsec east; 1320908 lies 2.2 combined errors east of the old orbit, in 1.6 arcsec seeing with a fixed source 4 to 5 arcsec away. Within the limit, and they add little to an orbit that is already tight.
