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

## Again with the 2015 to 2025 orbit, 25 December 2026, 04:26 to 04:31 UTC (follow-up desk)
Same program (`desk/orbit_check.py`), now with all 17 ground places of `P4r3/ground_all.json`, DECam 2015, 2017 and 2024 among them. Its own fit: a 41.619 +- 0.005 au, e 0.0812, i 31.042, node 321.812, q 38.240, r 44.183 (from the Earth's centre, JD 2460548.5). 95% error of the place: 2.2 arcsec in 2010, 0.5 in 2015, 0.3 from 2016 to 2020.

**Answer unchanged: nothing in these lists is P4, on this date.** Nobody finding it in a list does not mean that nobody has seen it.
- **MPC orbit file, all 1.6 million by place, seven dates 2018 to 2026:** nearest 2.5 arcmin, asteroids at 2 to 3 au. Beyond the main belt nothing within 1.5 deg. By plane and size: 2026 DT92, over 136 deg away on the sky.
- **OrbitSift and Giorgi, 42,057 positions at their own dates:** nearest 0.56 deg (GCT0068 = NSC0286, tilt 19).
- **3,193 reported orbits (SkyDex, Giorgi and others):** nearest plane HSC1382 = 2015 OJ204, 0.6 deg, but a 45.1 and 4.9 deg away in September 2024.
- **1,995,591 isolated tracklets, 2010 to 2026:** nearest 104 arcsec, and it moves differently by 612 arcsec a day.
- **JPL service, 18 September 2024:** nothing within 0.1 deg. The second date was not asked: the program was stopped to free memory.
- **Not repeated:** the 117,792 positions in the SkyDex tables and the texts; they were checked at 04:04 to 04:16 UTC with the 2023 to 2025 orbit.

## At the six DECam nights, with the final orbit, 25 December 2026, 04:51 to JPLTIME UTC (known-object desk)
This answers correction 5 of the review. Orbit: `P4r3/orbit.json` (a 41.615, e 0.0813, i 31.044). Code: `desk/exposure_check.py`. AI program; no astronomer has checked it.

**Verdict: no catalogued asteroid or comet lies within 30 arcsec of P4 at any of the seven DECam exposures, whatever its brightness, and no list below holds this orbit, on this date.** It does not mean that nobody has seen the object.

| Exposure, UTC | JPL service from Cerro Tololo (W84), asteroids and comets, box +-180 arcsec | MPC orbits and JPL comets, own n-body run: nearest | Nearest beyond a 5.5 au |
|---|---|---|---|
| 2015-10-29 00:53:18 | nothing | 2019 JM104, 188 arcsec | 82 arcmin |
| 2017-07-21 05:42:20 | nothing | 2021 GJ150, 303 | 56 arcmin |
| 2017-07-21 05:44:38 | nothing | 2021 GJ150, 303 | 56 arcmin |
| 2017-07-25 06:49:34 | nothing | (499352) 2009 WB261, 455 | 58 arcmin |
| 2017-08-21 04:20:01 | (164091) 2003 WY134, V 19.7, 150 arcsec | the same, 150 | 58 arcmin |
| 2017-08-22 04:01:55 (place from the second program) | JPL22 | 2025 MS435, 226 | 56 arcmin |
| 2024-08-26 06:28:56 | nothing | (738713) 2016 YL18, 342 | 115 arcmin |

The one object JPL returns agrees with our own run to 1 arcsec, so both work.

- **MPC orbit file** of 24 December 2026, 12:48 UTC (still the newest at 04:51): 1.6 million orbits, and 3,574 JPL comets.
- **SkyDex** as of 25 December 04:42 UTC, places: 1,334 tables, 118,828 positions at their own dates. Nearest distant object 0.56 deg (GCT0068). Tables over 30 MB were left out.
- **3,193 reported orbits** (SkyDex, Giorgi and others): nothing within 1.5 au in size and 3.7 deg in plane. The nearest plane is still 2015 OJ204, 0.6 deg, another object (see above).
- The tracklets, OrbitSift and Giorgi positions were compared with nearly the same orbit at 04:26 (section above) and not again.

**Not covered:** objects whose listed orbit is so poor that they are far from their computed place; lists held back by other teams; MPEC texts; tracklets before 2010; Han et al. by position, because they print none.
