# Review of the A36 file (TMOA36.psv, 11 positions)

**Verdict: yes, I would report it, after the small changes below.** An AI model (Claude Fable) wrote this review on 25 December 2026. No astronomer has checked it. Nothing was sent to anyone. I saw only the file and the code, no images or lists of known objects.

## My own fit (`code/review/fit.py`)
Own code: Sun and planets from DE440s, light time, station parallax constants.

- All 11 positions: chi-square 13.1, 16 degrees of freedom (chance 0.67). Largest residual 2.05 sigma (Sloan g, 3 Sept 2000).
- At JD TDB 2457956.5, heliocentric ecliptic J2000: a 41.348 ± 0.005 au, e 0.0895, q 37.65 au, i 31.062°, node 321.812°, perihelion argument 253.39°, M 127.27°.
- Distance from the Sun at the positions, within 3 sigma: 42.61 to 44.19 au.
- Each night left out: the rest predicts it within 0.04 to 0.27 arcsec; worst 2.5 sigma (21 Aug 2017). 2024 left out: region 1.5 arcsec, miss 0.05.
- Group rule: each group has 0.1 to 1.5 arcsec of freedom. A 10 arcsec shift raises chi-square by at least 373.
- Sloan frames left out: the single CFHT frame is free by 10.7 arcsec (limit 10); a 10 arcsec shift raises chi-square by only 27.
- DECam nights alone: 3-sigma region at the old places 12 arcsec. The four old positions lie 1.2 to 1.4 arcsec from that orbit, all on one side, 0.4 to 0.8 sigma.

Shift and leave-out tests are linear around the full fit; the DECam-only case was refitted in full and agrees.

## Code: ways to a false PASS
- `shift10.py` with `lm` of `splits.py`: a refit that stops at its iteration limit is not marked, and its chi-square is too high and looks like a pass. No effect here (373 against 9).
- `combine5.py`: "no known object" passes on an empty command-line text, not on a result file.
- `check5.py` shows a true copy of the measurements, not a true measurement.
- `mag5.py`: a failed star query stops the program.

## The file
Comment counts are right (8 nights, 5 single). Stations, apertures, pixel scales, exposure times and the Sloan r-to-g delay (287 s) are sensible. The r magnitudes agree (22.24 to 22.39); H is about 5.9.

Changes:
1. No observers block. Run the Center's validator first.
2. Sloan times: give `rmsTime` (about 60 s); check TAI against UTC (32 s then).
3. "We found it from a signal in TESS": r 22.3 is at or below what TESS stacks reach. Soften it.
4. Magnitude errors of 0.12 to 0.15 do not match S/N 10 to 16; say what they include.

## Main doubts
- The 24-year arc rests on faint Sloan peaks (S/N 7 to 8) and one CFHT frame that confirm each other. Neither stands alone under the 10 arcsec rule.
- The CFHT source (S/N 28 in 80 s) looks brighter than r 22.3 predicts.
- The DECaLS search teams may know it. Not checked by me.
