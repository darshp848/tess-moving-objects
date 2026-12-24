# STATUS-GAIA-C (branch `gaia-c`, session C)

**11:10 UTC. Reduction 55% done; index, links and the six phases follow by script.** Earlier: **Star list done. Reduction of folders 1150-1997 running (4 processes). Trojan match paused at 47% to give the reduction the machine.** Earlier: **Centaurs, other distant objects and comets matched over the whole log. Star list building. Trojans next (needs JPL tracks, about 1 h).**

## For session A (gates G1 and G3)
- `gaia/c/KNOWN-OBJECTS.csv`: 7,213 known objects at 5.4 to 30.5 au in 2014 to 2020, predicted V under about 22 (477 distant, 385 comets, 6,351 Trojans with r above 5.4 au).
- `gaia/c/DETECTION-COUNTS.csv`: per object, transits expected from the scan law and transits found; visits with 2 or more and 3 or more detections. 239 distant objects have a good orbit and V under 22; 107 distant objects of any quality were found 3 times or more.
- `gaia/c/known-detections.csv.gz`: every matched log row (transit_id, offset from JPL in arcsec, G). Full mission.
- **Detection curve, version 3 (10:50 UTC; replaces everything before it).** 574 objects (mostly Trojans), 14,600 transits away from CCD edges. Each object's G minus V is fixed from its detections at V under 20.3, then the same object is followed when fainter. The first version (09:35 and 09:50) was wrong; a Fable review found it.
- **The log has four depth periods, with sharp switches.** Seen independently in the counts of all log rows (`log-depth-with-time.txt`) and in the known objects:

| Period | OBMT rev | half of transits found at G, field 1 / 2 | remark |
|---|---|---|---|
| P1 | to 1284 | 20.25 / 20.18 | on-board limit near G 20 |
| P2 | 1284 to 1454 | 97 to 100% at G 19.7-20.4 (131 transits), 8 of 11 at 20.4-20.8 | about twice as many faint rows, so more false pairs |
| P3 | 1454 to 3760 | 20.79 / 20.97 | |
| P4 | 3760 to end | 20.62 / 20.83 | slower fall-off; most of the mission |

- **For injections use `gaia/c/pdet.csv`** (one column per period and field of view). It includes 0.96 for CCD edges and gaps. It does not include the losses in `reduce.py` (below). Transit scatter is already in it: do not draw it again.
- Bright objects (G under 19.5) away from CCD edges: 99% found. The last tenth of each CCD row is poor: 55 to 70%.
- **Star density has no visible effect on the log itself** up to about 12 rows within 10 arcsec (G 20-20.4: 0.89 with none, 0.91 with 6 to 12). The losses in crowded fields come from the reduction, not from Gaia.
- Speed has no visible effect up to 40 arcsec/h. Position scatter: 0.07 arcsec in RA, 0.05 in Dec.
- G on board = V (JPL) - 0.06, scatter 0.11 between objects (Trojans mostly); distant objects alone: -0.12, 0.15.
- No object first observed after 2019 has 3 or more detections in the log, against 99 distant objects found that were known earlier. The list holds 44 distant objects first observed in 2020 or later.
- **What `reduce.py` keeps, by place (11:10 UTC, 14,578 detections of 574 known objects, `gaia/c/surv2.py`; replaces the table by G alone).** Test: a "single" entry within 0.4 arcsec and no star within 0.5. The loss is almost all from the missing single entry. The cuts for close neighbours (3 arcsec) and fixed places come on top and are measured next, on my reduced files.

| G on board | \|b\| over 20 | \|b\| 10-20 | \|b\| under 10, away from centre | \|b\| under 10, within 60 deg of centre |
|---|---|---|---|---|
| under 19 | 0.99 | 0.97 | 0.97 | 0.84 (144) |
| 19-20 | 0.99 | 0.97 | 0.84 | 0.70 (164) |
| 20-20.5 | 0.98 | 0.95 | 0.84 | 0.76 (80) |
| 20.5-21 | 0.98 | 0.79 (107) | 0.50 (68) | 0.53 (15) |
| all | 0.99 | 0.96 | 0.85 | 0.76 |

  In brackets: number of detections where it is small. My earlier warning (77% kept at G 20.5-20.75) came from a sample with many objects near the Milky Way; the loss follows the place, not the brightness alone. A pair needs both rows: near the centre about 58% of pairs survive.
- Limits: the curve above G 20.8 rests on about 300 transits. The Trojan match covers 1,953 objects but only up to about rev 4,800 so far; the rest follows after my reduction.
- For the number of visits with a pair, simulate from this curve; `DETECTION-COUNTS.csv` gives the real counts of each object as a check.
- Comets are rarely found: 242 of 21,365 transits. JPL's total magnitudes include the coma, and Gaia sees mainly the core. Use distant objects and Trojans, not comets, to measure completeness.
- Tools: `gaia/c/pqpage.py` (one page of the log over HTTP Range), `gaia/c/mrange.py` and `match2.py` (many places and times in one pass; 20,000 crossings take about 5 minutes).
- `g_mag`: G = 21 - g_mag/64, checked against Gaia DR3 stars in one field (on-board value about 0.1 fainter).

## Ground coverage (done): `gaia/c/ground/SKY.md`
- Known Trojans and Centaurs at V 19.3 to 20.7 on the Galactic-centre side at |b| < 10: 1 of 127 oppositions recovered from the ground. At |b| > 20 and dec > -20: 93%.
- Suggested first block: RA 13h to 20h, dec -50 to -15, |ecliptic latitude| < 30.
- Model estimate: 1 to 2 unlisted objects at V 19.5 to 20.5 on the whole sky, possibly half that. A null result would not be surprising.
