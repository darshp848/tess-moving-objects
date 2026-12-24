# Linking tool (worker C)

Question it answers: can one distant, bound orbit produce these tracks from two (or more) sectors?

## Use
```
pip install numpy scipy numba jplephem astropy
python tools/c/link.py tracks.json          # all pairs from different sectors; --all also prints rejected pairs
```
Input format is at the top of `link.py`: either positions with errors, or one straight line per sector.
Positions are better: the curve inside a sector carries the distance.
From Python: `link.fit([track, track, ...])` (any number), `link.verdict(result)`, and
`link.predict(track, [jd])`, which gives the cloud of positions one track allows at another time.
The first run downloads JPL DE440s and the TESS vectors to `work/linkcache` (about 25 s).

Times must be TDB **at the spacecraft**. FFI and TESSCut times are corrected to the barycentre
(up to 8 min, about 0.1 pixel at 18 pixels per day). Undo that first.

## Method
Six-parameter state vector, moved with the Sun and the four giant planets, seen from TESS's own position
(Horizons, 2 h table), with light time. Many starting distances and radial speeds, then least squares.
The orbit is kept bound. Four conditions make a LINK, written before the wrong-pair test:
fit probability above 0.001, e < 1, distance from the Sun 5 to 150 au.

TESS's own orbit matters: it is up to 0.0025 au from Earth's centre, about 50 arcsec (2.5 pixels) at 10 au.

## Tests, 24 December 2026
**1. Model accuracy (`test_known.py`).** Horizons positions of Chiron, Bienor, Chariklo and Makemake, seen
from TESS in two sectors up to 5 years apart, fit to better than 0.001 arcsec. The orbits agree with JPL.

**2. Real images (`measure_known.py`, `test_chiron.py`).** Chiron (V 18.3) was measured in TESSCut cutouts of
Sectors 42, 43 and 70. The cutouts were placed at its known position; the track inside them was found
without the ephemeris. Measured minus JPL is at most 3 arcsec per axis.

| Tracks | Verdict | chi2 / dof | Sun distance (au) |
|---|---|---|---|
| S42 + S43 | LINK | 0.7 / 9 | 18.95 +- 0.93 |
| S42 + S70 | LINK | 1.0 / 13 | 18.87 +- 0.06 |
| S43 + S70 | LINK | 0.4 / 11 | 18.89 +- 0.08 |
| all three | LINK | 1.1 / 19 | 18.88 +- 0.02 |

JPL: 18.87 au. The first version of the measurement failed to link: one segment crossed the mid-sector gap
and was 17 arcsec off, and errors of 1 arcsec were too small. Segments were then cut to 2.5 days and the
error floor set to 5 arcsec (a quarter pixel). The low chi2 shows that floor is generous for an object this
bright. This is one object, and a bright one. Bienor was not measured: it is well placed only in Sector 19.

**3. Simulated pairs (`test_pairs.py 2000`, output `test_pairs.json`).** Objects at 6.5 to 35 au, e < 0.7. A
wrong pair is a different object inside a 12 x 12 deg field that also holds the first object at that time.

| Gap | Track form | Right pairs linked | Wrong pairs linked |
|---|---|---|---|
| 27 d | 5 positions, 6 arcsec | 200 / 200 | 0 / 2000 |
| 27 d | line, 5 arcsec and 0.7 arcsec/day | 200 / 200 | 0 / 2000 |
| 2 yr | 5 positions | 200 / 200 | 1 / 2000 |
| 2 yr | line | 200 / 200 | 2 / 2000 |
| 5 yr | 5 positions | 199 / 200 | 3 / 2000 |
| 5 yr | line | 199 / 200 | 9 / 2000 |

**What this means.** A link between adjacent sectors is strong evidence. A link across years is not, by
itself: 30 x 30 tracks five years apart give about 1 to 4 chance links. Always report the number of
pairs tried, and ask for a third sector or a ground image.

**4. Prediction (`test_predict.py`).** Input positions at 5 arcsec. From one sector to the next the cloud is
0.03 x 0.01 deg and holds the truth. Over years it is 9 to 36 deg long, too wide to search without a second track.

**5. Errors of pipeline tracks (`measure_errors.py`).** 500 injections (V 20.5 to 22.5) in S19 1-2, commit b485d0f; 387 matched
among those on the CCD at least 70% of the time. Recovered minus true, per axis:

| z | n | position, arcsec: 68%, 95% | rate, arcsec/day: 68%, 95% |
|---|---|---|---|
| 6 to 7.5 | 28 | 4.3, 11.3 | 0.51, 1.61 |
| 7.5 to 9 | 42 | 2.7, 5.8 | 0.38, 0.78 |
| 9 to 12 | 66 | 1.9, 3.6 | 0.29, 0.54 |
| 12 to 20 | 130 | 1.3, 2.9 | 0.19, 0.47 |
| 20 to 60 | 121 | 0.9, 1.9 | 0.12, 0.25 |

Matches further off than 5 px or 0.8 px/day were not counted, so the tails are cut there. Below z 7.5 the tails are
wide: some right pairs will fail the fit. `from_peak.py` uses 5 arcsec and 0.8 arcsec/day below z 7.5, 4 and 0.5 up to 12, 3 and 0.3 above.

**Correction, 10:15 UTC.** Until then `from_peak.py` built the path in the frame of the peak instead of the tile centre
(`NOTE-FOR-C-frame.md`; the note is right). Rate errors came out near 0.55 arcsec/day at every z. Now every converted
path is compared with the ends the search saved, and an error is raised over 0.1 px. All 1466 peaks of S19 1-2 pass.
Against JPL, with the peak off its tile centre by (dx, dy) px:

| Object | dx, dy | position error, arcsec | rate error, arcsec/day |
|---|---|---|---|
| Bienor | 60, -99 | 0.1, -1.0 | 0.00, -0.29 |
| 2006 UX184 | 47, -37 | -2.1, -2.6 | -0.45, -0.41 |

## Limits
- Errors must be honest. Errors that are too small lose right pairs, as the Chiron test showed.
- The simulated errors are Gaussian with no outliers. Real faint tracks will do worse.
- Wrong pairs here are other real-looking orbits. Detector artefacts were not simulated.
- Brightness is not used. Compare magnitudes by hand.
