# Test of the camera chain on known objects and empty places (session open-1)

Started 00:30 UTC, 25 December 2026. Program: `open/code/decam.py`, `linkdec.py`, `verdict.py`. The start is the track of the blind TESS peak of the survey, not the catalog place. Distances are from JPL Horizons, seen from Cerro Tololo, asked only after the search.

| Known object | TESS peak | Images (days from mid-sector) | Passing source nearest to JPL | S/N |
|---|---|---|---|---|
| (763666) 2012 HX87, V 22.4 | S38 1-4 slow | -59.5 g, -59.5 g, -58.5 i, -19.6 i | 0.15, 0.14, missed (74), 0.06 arcsec | 13.7, 15.2, -, 7.7 |
| (523738) 2014 SH349, V 21.9 | S71 2-4 slow | -6.2 z, +4.8 i, +35.8 i, +35.8 i | 0.26, 0.07, 0.12, 0.08 arcsec | 11.6, 6.7, 22.4, 20.0 |

Both are seen on at least two nights, and one orbit through TESS and any two nights fits.
A third, 2025 NE203 (S67 1-4), had one source 4.3 arcsec from JPL, not found again in an image two hours later: not counted as found. Its catalog place is poorly known.
**Empty places:** the clouds of three known objects moved 40 times each by 0.5 to 10 arcmin in the same images: 0 of 120 gave two nights that fit.

**Changes while testing.** The orbit fit first left the bound orbits (wall added). Images of other searched nights now serve as the comparison, same band preferred (00:42 UTC): in the crowded field of C7 faint red stars passed because the comparison image was shallow. C7 is searched again for that reason.
