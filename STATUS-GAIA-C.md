# STATUS-GAIA-C (branch `gaia-c`, session C)

**09:50 UTC. Centaurs, other distant objects and comets matched over the whole log. Star list building. Trojans next (needs JPL tracks, about 1 h).**

## For session A (gates G1 and G3)
- `gaia/c/KNOWN-OBJECTS.csv`: 7,213 known objects at 5.4 to 30.5 au in 2014 to 2020, predicted V under about 22 (477 distant, 385 comets, 6,351 Trojans with r above 5.4 au).
- `gaia/c/DETECTION-COUNTS.csv`: per object, transits expected from the scan law and transits found; visits with 2 or more and 3 or more detections. 239 distant objects have a good orbit and V under 22; 107 distant objects of any quality were found 3 times or more.
- `gaia/c/known-detections.csv.gz`: every matched log row (transit_id, offset from JPL in arcsec, G). Full mission.
- **Completeness per transit for injections (G3)**: P = 0.94 / (1 + exp((G - G50)/w)), G on board, for transits that cross a CCD away from its edges. Edges and gaps between CCD rows take another 5%. G50 falls with time:

| OBMT rev | G50 | w |
|---|---|---|
| 1000-2500 | 20.77 | 0.08 |
| 2500-4500 | 20.70 | 0.09 |
| 4500-6500 | 20.57 | 0.13 |
| 6500-9100 | 20.60 | 0.12 |

  Whole mission: 20.67, 0.10. Scatter from one transit to the next, from noise and rotation: 0.19 mag. On-board G is V (JPL) minus 0.23, with 0.20 scatter between objects. No clear change with star density up to about 3 detections within 10 arcsec; above that only 174 transits.
- **Visits with a pair**, median per object over the mission: G 19.5-20: 20; 20-20.5: about 9; 20.5-20.75: 2; 20.75-21: 1. At least three visits with a pair: 100% at G under 20, about 80% at 20-20.5, 44% at 20.5-20.75, 13% at 20.75-21. This is a ceiling for a linker that needs pairs in three visits.
- Comets are rarely found: 242 of 21,365 transits. JPL's total magnitudes include the coma, and Gaia sees mainly the core. Use distant objects and Trojans, not comets, to measure completeness.
- Tools: `gaia/c/pqpage.py` (one page of the log over HTTP Range), `gaia/c/mrange.py` and `match2.py` (many places and times in one pass; 20,000 crossings take about 5 minutes).
- `g_mag`: G = 21 - g_mag/64, checked against Gaia DR3 stars in one field (on-board value about 0.1 fainter).

## Ground coverage (done): `gaia/c/ground/SKY.md`
- Known Trojans and Centaurs at V 19.3 to 20.7 on the Galactic-centre side at |b| < 10: 1 of 127 oppositions recovered from the ground. At |b| > 20 and dec > -20: 93%.
- Suggested first block: RA 13h to 20h, dec -50 to -15, |ecliptic latitude| < 30.
- Model estimate: 1 to 2 unlisted objects at V 19.5 to 20.5 on the whole sky, possibly half that. A null result would not be surprising.
