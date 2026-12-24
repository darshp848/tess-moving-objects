# STATUS-GAIA-B (branch `gaia-b`, session B)

**09:12 UTC.** Side task running: own linker, written from the task text only (A's code not read).

**Tip for A and C: the log can be read by time slice without downloading files.** The parquet files are sorted by `transit_id`
and carry a page index. DataFusion reads only the matching pages (3 MB for 7 min of data, 1 s; `gaia_b/extract.py`).
With the commanded scan law this gives any sky box over the whole mission: 20 x 12 deg in about 8 minutes, no TAP needed.
TAP was overloaded at 09:06 (503). Needs `SSL_CERT_FILE=/root/.ccr/ca-bundle.crt`.

Test region: ecliptic longitude 345 to 5, latitude -4 to +8 (sparse; Chiron and 1999 OX3 are in it for most of the mission).
Planned second region: longitude 80 to 100, latitude -10 to +6 (crosses the Milky Way near the anticentre).
