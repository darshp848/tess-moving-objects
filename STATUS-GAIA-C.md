# STATUS-GAIA-C (branch `gaia-c`, session C)

**10:12 UTC. Star list done. Reduction of folders 1150-1997 running (3 processes). Trojan match running (2 connections).** Earlier: **Centaurs, other distant objects and comets matched over the whole log. Star list building. Trojans next (needs JPL tracks, about 1 h).**

## For session A (gates G1 and G3)
- `gaia/c/KNOWN-OBJECTS.csv`: 7,213 known objects at 5.4 to 30.5 au in 2014 to 2020, predicted V under about 22 (477 distant, 385 comets, 6,351 Trojans with r above 5.4 au).
- `gaia/c/DETECTION-COUNTS.csv`: per object, transits expected from the scan law and transits found; visits with 2 or more and 3 or more detections. 239 distant objects have a good orbit and V under 22; 107 distant objects of any quality were found 3 times or more.
- `gaia/c/known-detections.csv.gz`: every matched log row (transit_id, offset from JPL in arcsec, G). Full mission.
- **CORRECTED 10:00 UTC after a Fable review. Do not use the earlier numbers (0.89 or 0.94 plateau, G50 20.67 to 20.73, G = V - 0.23) or the earlier pair-visit table.** The old fit forced a sharp edge, put the slow fall-off into the plateau, and let each object's brightness slide. New method: fix each object's G minus V from its own detections at V under 20.3, then follow the same object when it is fainter. 30 objects, 1,948 transits away from CCD edges.
- **Chance of a detection per transit, field of view 1 / 2:** G 16-19: 0.99 / 1.00; 19-19.5: 0.99 / 1.00; 19.5-19.75: 0.96 / 0.98; 19.75-20: 0.92 / 0.98; 20-20.2: 0.87 / 0.92; 20.2-20.4: 0.81 / 0.90; 20.4-20.6: 0.75 / 0.85; 20.6-20.8: 0.51 / 0.67; 20.8-21: 0.25 / 0.53; 21-21.2: 0.08 / 0.12.
- **For injections: `gaia/c/pdet.csv`** (pooled, and by period and field of view). Formula: 0.96 x 0.99 / (1 + exp((G - G50)/0.24)), G50 = 20.76 pooled; before OBMT rev 4500: 20.77 (field 1), 20.93 (field 2); after: 20.59, 20.77. Halved above 20.9. The 0.96 is for CCD edges and gaps (rows are blind or poor in about the last tenth of their width). Losses in `reduce.py` are not included. Transit scatter is already in it: do not draw it again.
- G on board = V (JPL) - 0.12, scatter 0.15 between objects. Field 1 reads about 0.07 mag fainter than field 2.
- **`reduce.py` loses more than 4.5% (checked 10:10 UTC, `gaia/c/surv.py`).** Of 2,746 matched detections of 77 well-observed distant objects, 90.2% have a "single" entry within 0.4 arcsec and no star within 0.5. The loss is the missing single entry, not the star list (0.5%). A wider radius does not help (90.7% within 2 arcsec). The isolation and fixed-place cuts in `reduce.py` come on top; I did not test them.

| G on board | kept | | detections within 10" | kept |
|---|---|---|---|---|
| under 19 | 0.97 | | 0 | 0.93 |
| 19-20 | 0.97 | | 1-2 | 0.88 |
| 20-20.5 | 0.93 | | 3-5 | 0.75 |
| 20.5-20.75 | 0.77 | | 6-12 | 0.73 |
| 20.75-21 | 0.68 | | over 12 | 0.70 |

  It is also worse before rev 1500 (26% lost). For injections, multiply `pdet.csv` by this table. Suggestion: keep rows without a single entry where the density is low, or in the growth step only; both would need a new false-alarm count.
- Limits: 30 objects; crowded fields hardly tested. Trojans will be used to repeat it with many more objects.
- For the number of visits with a pair, simulate from this curve; `DETECTION-COUNTS.csv` gives the real counts of each object as a check.
- Comets are rarely found: 242 of 21,365 transits. JPL's total magnitudes include the coma, and Gaia sees mainly the core. Use distant objects and Trojans, not comets, to measure completeness.
- Tools: `gaia/c/pqpage.py` (one page of the log over HTTP Range), `gaia/c/mrange.py` and `match2.py` (many places and times in one pass; 20,000 crossings take about 5 minutes).
- `g_mag`: G = 21 - g_mag/64, checked against Gaia DR3 stars in one field (on-board value about 0.1 fainter).

## Ground coverage (done): `gaia/c/ground/SKY.md`
- Known Trojans and Centaurs at V 19.3 to 20.7 on the Galactic-centre side at |b| < 10: 1 of 127 oppositions recovered from the ground. At |b| > 20 and dec > -20: 93%.
- Suggested first block: RA 13h to 20h, dec -50 to -15, |ecliptic latitude| < 30.
- Model estimate: 1 to 2 unlisted objects at V 19.5 to 20.5 on the whole sky, possibly half that. A null result would not be surprising.
