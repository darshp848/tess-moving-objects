# P1 in TESS Sector 55, camera 1, CCD 4: rule

Written 25 December 2026, 05:42 UTC, before any pixel of this chip was read. AI session; nothing was sent to anyone. Program: `s55.py`; reader and star subtraction follow `P4second/tess56.py`.
1. **Paths:** orbits that fit the tracks of Sectors 70 and 83 (6 places, 8 arcsec each), 2,000 draws. Paths that agree within 0.4 px at start, middle and end count once. Each is also moved across the band by -1, -0.5, 0, 0.5 and 1 px.
2. **Pixels:** rows 0 to 112, columns 640 to 1510, 10-minute frames without a bad flag, in bins of 3 hours, trimmed means. Bins with fewer than 8 frames are dropped. After star subtraction a bin is dropped if its noise is over 3 times the median bin; the others are weighted by their noise. Pixels noisier than 4 times the median are not used.
3. **Known asteroids** brighter than V 20 (SkyBoT, seen from TESS): pixels within 2 px of them at that time are not used, on all paths.
4. **Statistic:** the highest S/N of all paths in the band (star shape of that place, summed along the path, divided by the scatter).
5. **Displaced bands, at least 100:** the same bundle moved to other rows in steps of 3 px, and the same with the motion turned round and with speeds 0.8 and 1.2 times the true one, both ways. The search is identical, with the same number of paths. A band counts if its paths have at least 60% of the weight of the real ones. Neighbouring bands share some pixels, so they are not fully independent.
6. **Pass:** S/N 5 or more, and under 1 in 100 of the displaced bands as high.
7. **Expected S/N:** the light of S70 and S83 carried to this distance (pipeline V 22.2, 0.37 e/s), with the noise of these rows. It is computed and printed before the band is read. If it is under 5, an empty band proves nothing.
8. If it passes: one orbit for three sectors, and the new region on the DECam image of 26 August 2024.
