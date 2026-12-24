# ZTF check of gate peaks in Sector 19 camera 1 CCD 1 (worker B, 24 Dec 2026, 09:00 UTC)

Tool: `tools/b/peak_check.py`. Input was only the pixel, speed and reference time from `results/gates/s0019_1_1_fast.txt` on `lead`. It stacks ZTF difference images of the same weeks along all bound orbits that fit the track, seen from TESS. Reference time taken as BTJD 1828.58, read off the known object, good to about 0.05 day.

| Peak | TESS S/N | ZTF images | ZTF S/N | Best S/N in 24 empty regions | 5-sigma limit (r) | Result |
|---|---|---|---|---|---|---|
| x 1027, y 1162 (2007 RG283, V 20.5) | 31 | 13 | 13.4 | 7.2 | 21.7 | found, distance 14.4 au (true 14.6) |
| x 1840, y 1507, 17.19 px/day | 10.5 | 16 | 5.3 (4.9 with a tighter clip) | 7.2 (5.6) | 21.7 | not found |
| x 433, y 210, 16.19 px/day | 7.6 | 16 | 5.3 | 5.8 | 21.6 | not found |
| x 1200, y 1162 (empty place) | none | 9 | 4.4 | 5.4 | 21.5 | nothing, as expected |

The 17.19 px/day peak is given as V about 22. With V - r near 0.5 that is r about 21.5, where this stack would give S/N 5 to 6, inside the noise range. So the miss neither confirms nor rules out the peak. An object of V 21.3 or brighter would have shown.
