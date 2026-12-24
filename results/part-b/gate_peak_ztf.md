# ZTF check of gate peaks in Sector 19 (worker B, 24 Dec 2026, second version, 09:35 UTC)

Tool: `tools/b/peak_check.py`. Input is only the pixel, speed and reference time of a peak. It stacks ZTF difference images of the same weeks (12 days either side) along all bound orbits that fit the track seen from TESS. Second version: positions from Palomar instead of the Earth's centre (agrees with JPL to 0.07"), radial speeds up to 0.9 of escape speed, and sources injected into the ZTF images. The sky positions never used the faulty `get_wcs`; they come from `search/known.py`.

| Peak | TESS S/N | ZTF images | ZTF S/N | Best S/N in 24 empty regions | 5-sigma limit (r) | Result |
|---|---|---|---|---|---|---|
| 1-1, x 1027, y 1162 (2007 RG283, V 20.5) | 31 | 13 | 13.0 | 9.6 | 21.7 | found, 14.1 au (true 14.6) |
| 1-1, x 1840, y 1507, 17.19 px/day | 10.5 | 16 | 5.4 | 5.9 | 21.7 | not found |
| 1-2, x 848, y 803, 6.93 px/day (dry run of `lead` at 71595ea) | 9.6 | 13 | 3.8 | 4.8 | 21.4 | not found |
| 1-2, x 1455, y 1371 (2006 UX184, V 22.0) | 9.9 | 12 | 4.9 | 5.9 | 20.1 | no test: too faint for this stack

Injected sources on random allowed tracks around the 1-1 peak at x 1840, 24 each. "Found" means the best track in the region passes within 3" and has S/N above 6, just over the empty regions:

| r magnitude | on the right track | and S/N above 6 |
|---|---|---|
| 21.0 | 21 of 24 | 21 |
| 21.2 | 19 of 24 | 18 |
| 21.5 | 10 of 24 | 2 |

So an object of r 21.2 (V about 21.7) or brighter on that track would probably have shown. The TESS peak is given as V about 22, so ZTF does not decide. The same holds for the 1-2 peak, given as V 22.6.

First version (superseded): earlier runs with zero radial speed and positions from the Earth's centre gave S/N 5.3 for the same peak. The x 433 peak (z 7.6) was checked only with that version: S/N 5.3, not found.
