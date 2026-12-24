# lookup.py: did Gaia see this TESS track?

```
python3 gaia/lookup.py --time 1764.5 --ra 64.5779 --dec 43.3122 --east -3.67 --north 2.51
python3 gaia/lookup.py --csv tracks.csv --out hits.csv     # name,time,ra,dec,east,north (or rate,pa)
```
- Time: JD TDB or BJD-2457000. Motion: arcsec/h, or `--unit pix` (21 arcsec pixels/day).
- Useful options: `--dist`, `--pos-err 15`, `--rate-err 0.1`, `--span 20`, `--mag`, `--observer earth`.
- The example is Bienor (place and rate with errors added): 4 of 4 listed detections, linked, 14.0 +- 0.3 au.
- First run builds about 1 GB in `work/`. Needs branch `gaia-c` (page reader).

**Verdicts.** SEEN: 4 or more detections on one orbit, no control path as good. UNCLEAR: 3, or a rare matching pair; check by hand. NOT SEEN: neither. NO TEST: no crossing with data. ERROR: run again.

**Limits**
- Give the place and motion *at the given time*. A straight line fitted over a whole sector is off by up to 100 arcsec; it lost 5 of 29 listed detections and gave one wrong distance (7 au for 14).
- Gaia is complete only to about G 20 to 20.5. NOT SEEN counts against a peak only if it is brighter than that and had 3 or more crossings with data.
- Scan gaps are common. The log ends in January 2020.
- Star removal uses 8 other transits. In crowded fields faint stars remain, and an object on top of a star is removed.
- SEEN does not mean unknown: check known objects.
