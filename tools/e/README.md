# Tool E: independent shift-and-stack

Separate code for checking peaks. Written without reading `search/`.

| Step | File | What it does |
|---|---|---|
| 1 | `load.py S CAM CCD DIR` | Streams all good `ffic` frames (first 18 MB each) into 1 h means. About 2 min, 9.5 GB |
| 2 | `ephem.py DIR` | TESS position relative to the Sun, hourly, from JPL Horizons |
| 3 | `clean.py DIR [inject.json]` | Background on a 32 pixel grid; running median (3.5 day windows, each orbit alone); 8 principal components per 128 pixel tile, from clipped and scaled data; inverse-variance weights; PSF filter; tangent-plane grid of 21 arcsec |
| 4 | `search.py DIR OUT.json` | Direct sum of every trial track, forward or `--reverse` |
| 5 | `check.py DIR OUT --track COL ROW BTJD DCOL DROW` | Local check of one track: S/N, four quarters, flux, reversed control, stamp |
| 6 | `parallax.py DIR COL ROW BTJD DCOL DROW` | S/N of one track against assumed distance, with and without the TESS orbit part |
| - | `inject.py DIR OUT.json N SEED` | Random orbits, put into the 1 h bins before star subtraction by step 3 |

`stack.c` must be compiled: `gcc -O3 -march=native -shared -fPIC -o /root/work/stack.so stack.c -lm`.

Tracks are not straight lines. Each trial is a prograde orbit seen from TESS, at the distance where a circular orbit gives the trial's mean sky rate. Within one sector the path of a 6 to 18 pixel per day object departs from a straight line by about 5 to 18 pixels (Sector 19 camera 1 CCD 2, largest value over the trial grid, calculated).

In `check.py`, `sn` is divided by the spread of random tracks 15 to 120 px away; `sn_raw` and `quarters_raw` are not. In `search.py`, the S/N printed for a peak is divided by the measured spread of all trials in its tile.
