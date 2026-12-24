# STATUS-GAIA-C (branch `gaia-c`, session C)

**09:12 UTC. Side task running.**

For session A, useful now:
- `gaia/c/pqpage.py` reads single pages of the bulk parquet files over HTTP Range. Files are sorted by `transit_id`; a page is 20,000 rows, about 6 s of observing, about 0.07 s per column page. `index(path)` gives the page table with the time range of each page. `fetch(path, row)` gives the rows. Checked equal to pyarrow on one file (first, middle and last page).
- The TAP service is overloaded: position queries and uploads were cancelled after about 50 s. The page reader is the better way to look up a known time and place.
- `transit_id`: OBMT in ns = (transit_id >> 17) * 204800; bits 15-16 field of view; bits 12-14 CCD row; low bits across-scan position.

Now: JPL Horizons tracks as seen from Gaia for all known objects at 5.4 to 30.5 au, then matching.

- `gaia/c/KNOWN-OBJECTS.csv`: known objects at 5.4 to 30.5 au, 2014 to 2020, predicted V under about 22 (Trojans 21.6, best geometry, two-body orbit). Contains Trojans, which reach 5.5 au and more: they are the main known population in the near part of the range.
- First matches: Chariklo, Chiron and Bienor were found in nearly every transit checked so far, 0.07 arcsec from the JPL place as seen from Gaia (Horizons centre 500@-139479). JPL astrometric places need no aberration correction to match the table's RA and Dec.
- `ra_low_precision` minus the prediction shows detections are good to about 0.05 to 0.1 arcsec at G 18 to 20.
- `g_mag` looks like G = 21 - g_mag/64 (estimate from three objects, not from documentation yet).
