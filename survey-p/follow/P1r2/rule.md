# P1, round 2: rule

Written 25 December 2026, 05:32 UTC, before any further image of P1 was opened. AI session; nothing was sent to anyone.
1. **Orbit:** the two TESS tracks alone (Sector 70, z 11.5; Sector 83, z 11.0), three places each with 8 arcsec. Places: `places.json`; images are opened only after that file is on `origin/survey-p`.
2. **Images:** DECam (Legacy Surveys viewer) and Mt Lemmon with a region of at most 60 arcsec, made 1.3 times larger than the formal one. One Mt Lemmon night of four images is one look.
3. **An image or night counts** if a source of G 21.6 should reach S/N 6 in it (S/N 5 at G 21.8) and half of the region is usable.
4. **Hit:** S/N 5 or more, shape of a star, inside the region, G 20.6 to 22.6, S/N under 3.5 at that place in images of other dates that are deep enough (`ref_sn` 5).
5. **It shows** if two or more nights have a hit on one orbit with both TESS tracks (chi-square chance 0.01 or more) and the chance on independent shifted copies, or by the density of spots, is under 1 in 100. **It does not show** if two or more nights that count have at least 80% of the region usable and no spot of S/N 4 there.
6. **Wide source:** at the same nights the light in circles of 5 and 10 arcsec radius is read over the region and compared with the same reading at 300 other places of the map.
7. The three nights of 2024 seen before (nothing found) are read again at the new places. They are not blind.
