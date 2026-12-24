# STATUS-GAIA-C (branch `gaia-c`, session C)

**09:35 UTC. Side task: first detection counts pushed. Next: finish the time range, then Trojans, then the final curve.**

## For session A (gates G1 and G3)
- `gaia/c/KNOWN-OBJECTS.csv`: 7,213 known objects at 5.4 to 30.5 au in 2014 to 2020, predicted V under about 22 (477 distant, 385 comets, 6,351 Trojans with r above 5.4 au).
- `gaia/c/DETECTION-COUNTS.csv`: per object, transits expected from the scan law and transits found in the log; also visits with 2 or more and 3 or more detections.
- `gaia/c/known-detections.csv.gz`: every matched log row (transit_id, offset from JPL in arcsec, G).
- All three cover the first third of the mission so far. They will be replaced as the run goes on.
- **First curve (interim, 194 distant objects, 4,844 transits):** chance of a detection per expected transit is 0.89 for bright objects and falls to half of that at on-board G 20.73. Expected transits include CCD gaps and field edges.
- **First table against predicted V (JPL), distant objects:** V 19 to 20: 0.93; 20 to 20.25: 0.91; 20.25 to 20.5: 0.82; 20.5 to 20.75: 0.74; 20.75 to 21: 0.47; 21 to 21.25: 0.25; 21.25 to 21.5: 0.12. On-board G is about 0.2 brighter than V on average.
- Comets are rarely found: 121 of about 8,300 transits. JPL's total magnitudes include the coma, and Gaia sees mainly the core. Use distant objects and Trojans, not comets, to measure completeness.
- Tools: `gaia/c/pqpage.py` (one page of the log over HTTP Range), `gaia/c/mrange.py` and `match2.py` (many places and times in one pass; 20,000 crossings take about 5 minutes).
- `g_mag`: G = 21 - g_mag/64, checked against Gaia DR3 stars in one field (on-board value about 0.1 fainter).

## Ground coverage (done): `gaia/c/ground/SKY.md`
- Known Trojans and Centaurs at V 19.3 to 20.7 on the Galactic-centre side at |b| < 10: 1 of 127 oppositions recovered from the ground. At |b| > 20 and dec > -20: 93%.
- Suggested first block: RA 13h to 20h, dec -50 to -15, |ecliptic latitude| < 30.
- Model estimate: 1 to 2 unlisted objects at V 19.5 to 20.5 on the whole sky, possibly half that. A null result would not be surprising.
