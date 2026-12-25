# P4 (and P5) against known objects

25 December 2026, 04:04 to 04:16 UTC. Work of an AI program; no astronomer has checked it. Nothing was sent to anyone.

**Answer: no listed object, reported object or isolated tracklet matches the P4 orbit in the lists below, on this date.** This does not mean that nobody has found it. The whole check assumes that the ground places are right; eleven of the twelve are Mt Lemmon peaks of S/N 3.9 to 5.6, so P4 itself stays a signal with support, not a confirmed object.

## Orbit used
`P4r2/chain.json` gives elements but no state vector, so the orbit was fitted again to its 12 ground places and the three TESS places (12 arcsec each): chi2 11.8 for 30 numbers less 6. Heliocentric, JD 2460571.5: a 41.622 +- 0.017 au, e 0.082, i 31.042, node 321.81, q 38.21, r 44.19. It agrees with the elements given. Barycentric ICRF state (au, au/day): 41.822839, -9.126204, 10.935472, 0.0000168439, 0.0016457042, 0.0018851456. Errors are formal.
95% error of the place: 109 arcsec in 2010, 42 in 2015, 7 in 2020, under 1 in 2024, 4 in 2026.

## Lists and results
| List and date | Compared | Nearest |
|---|---|---|
| MPC orbit file of 24 December 2026 (still the newest on the server at 04:04 UTC), JPL comets | All 1.6 million by place on seven dates, 2018 to 2026 | Main-belt asteroids only, 2.5 arcmin or more away. Beyond a 5.5 au: 2025 RY11, 1.5 deg |
| Same, 9,405 orbits with a over 25 au | Place on 17 dates, 2010 to 2026 | 2025 NW670, 0.4 deg at one date but 13 deg at another, and another plane |
| Same, plane and size (a within 10%) | Direction of the orbit pole | 2026 DT92, 1.3 deg, a 43.6; it is over 136 deg away on the sky |
| 9,304 objects at THEIR dates: MPC objects of one opposition with q over 4 au, OrbitSift, Giorgi | Our orbit at their first, middle and last date | Giorgi NSC0286, 1.0 deg, another orbit (i 19.0). 2002 PK149 3.2 deg |
| OrbitSift v6 (the latest) and Giorgi, 42,057 positions | Place at each date | 0.56 deg (GCT0068 = NSC0286) |
| 3,193 reported orbits: SkyDex of 25 December 03:49 UTC, Giorgi, DTN0001, DTN0002, P9c0002, 24 that only JPL lists | Plane, and place where one is published | Plane: HSC1382 = 2015 OJ204, 0.6 deg. **It is another object**: a 45.0, e 0.13, r 39.6, and 6.6 to 8.1 deg from us at its own dates |
| SkyDex, 1,555 tables with 117,792 positions | Place at each date | No distant object within 0.5 deg |
| SkyDex and OrbitSift text, 1,800 files | Lines with a tilt of 30.9 to 31.2 and a size of 41.3 to 42.0 | Eight lines, none is this orbit |
| MPC isolated tracklets, file of 25 December 03:27 UTC: 1,995,591 from 2010 to 2026 | 30 arcsec, and 120 arcsec with our motion | None at either limit. Nearest: P11zEqQ, 103 arcsec, October 2022, a fast asteroid (motion off by 612 arcsec a day) |
| JPL identification service, geocentre, 18 September 2024 and 15 October 2025 | Box of +-0.1 deg | Nothing. A box of +-0.6 deg returns main-belt asteroids, so the service works |
| Han et al. (arXiv 2611.18452), 19 objects, elements only | a, e, i, q, and sector, camera, CCD | Nearest tilt: Candidate-2, 29.1, but r 30.4 against 44.2. Next TNO-10, 27.2. None is listed in S83 or S56 |
| Our own signals: orbits of 24 of A1 to A32, and C56 | Place in September 2024 | A24, 34 deg |
| Group C of `OBJECTS.csv` | Same sector | No entry in S83 or S56, the only sectors that hold P4 |

**Controls.** The tracklets that session Q tied to A6 and A7 lie 25, 1 and 1 arcsec from those orbits, with the right motion. 14 shifted copies of the P4 path gave one tracklet within 30 arcsec and none with our motion.

## P5 (loose cloud, one sector)
Reverse test with the TESS track alone: 456 bound orbits against the 9,304 objects. Four came near. 2007 RP314 (chi2 6.4) and 2007 RO314 (8.5) can be joined to the track, but each was seen for two days only, and at V 24.1 and 23.8 they are fainter than the peak (22.3 to 22.8). Such short arcs fit by chance, so this is no identification. No tracklet and no published position lies on the track.

## Not covered
- Embargoed lists, MPEC texts, and objects published without orbit or position.
- Rubin objects only as far as the MPC, SkyDex or the papers list them.
- Han et al. print no positions, node or perihelion direction.
- Isolated tracklets before 2010 and single positions. Observations of known objects that were wrongly identified.
- A12, A20, A22, A23, A25, A30, A31 and A32: no orbit here.
- Image archives were not searched.

Code: `survey-p/desk/orbit_check.py`, `survey-p/desk/itf_all.py`.
