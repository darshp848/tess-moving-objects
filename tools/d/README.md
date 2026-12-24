# Known-object check (worker D)

`known.py DATADIR tracks.json out.json` lists every known object that could cause a TESS track. Input format and result classes are in the header of `known.py`. About 1 to 3 s per track.

## Sources, downloaded 24 December 2026
- Minor Planet Center `MPCORB.DAT` of 23 December 2026: 1,603,515 orbits, 367,249 of them with an orbit reference from MPEC 2026-V to 2026-Y. `DAILY.DAT` and `Distant.txt` add nothing to it.
- JPL comets: 3,574 with an epoch within 60 years of 2021.
- `supp.json`, 3,117 orbits reported recently, many without a designation: SkyDex (with the GCT list), Giorgi (Zenodo 25157200), DTN0001, DTN0002, P9c0002, and 24 objects that JPL lists and the MPC file lacks. For 688 of them the place along the orbit was not published, so the whole orbit is compared with the track.
- MPC isolated tracklets, July 2018 to October 2021: 500,825 tracklets.
- Moons of the outer planets, from JPL Horizons, when a track is within 6 deg of the planet.
- SkyBoT (IMCCE) as an outside comparison. The service was down or dropping connections in most tries.

## Method
Each orbit is integrated from its own epoch with the Sun, eight planets and the Moon (DE440s), and saved every 32 days from July 2018 to December 2026. Positions are astrometric, seen from TESS (JPL Horizons, hourly). Distant objects with poor orbits are also shifted along their orbit as far as three times their quoted uncertainty allows.

## Tests
| Test | Result |
|---|---|
| Position against JPL Horizons, good orbits, dates 2018 to 2021 | median error about 0.1", largest 1.4" (near-Earth asteroid) |
| Tracks from JPL positions, class MATCH expected | 76 random Centaurs, TNOs, Trojans, main-belt and near-Earth asteroids: 74 MATCH, 2 WEAK (both with poor orbits, U = 9). Bienor found too |
| Poor orbits (U 6 to 9 or none) | 15 random: 10 MATCH, 1 NEAR, 3 WEAK, 1 missed. The WEAK limit was then widened from 15 to 60 px for the poorest. In a later run of up to 50 poor orbits, stopped by a time limit before it gave a total, 1 miss was printed (2026 EN129) |
| TESS TNO-5 from published positions, Sectors 19 and 60 | 2026 XZ5, within 1.3 px |
| P9c0002, DTN0002 (two dates each), DTN0001, position only | each orbit passes within 2.4 px |
| 100 random empty tracks, 6 to 18 px/day, with the final limits | WEAK 6, CROSS 5, MATCH 0, NEAR 0, REPORTED 0, tracklets 0 |

So MATCH, NEAR and REPORTED mean something on a fast track. WEAK happens by chance for about 6% of tracks: read `shift_deg`, `U` and V before believing it. CROSS is only a warning that light from a bright asteroid may be involved.

## Not covered
- Reported objects with no published orbit, embargoed lists, and TESS TNO-1, 3, 4, 6 and 8 to 11 and the eight MIT candidates, which have no position in the MPC file that we could tie to them.
- Close approaches to planets between epochs are integrated with a fixed step of one day at best.
- The catalog magnitudes can be wrong by 0.3 mag or more.
- SkyBoT: one comparison only (0.3 deg around RA 61.0, Dec 43.4, 11 December 2019). All three objects it lists are found, and one fainter one. Positions differ by 5 to 80 arcsec, more for nearer objects. Ours agree with JPL from the TESS position, so the difference probably lies in the TESS position SkyBoT uses. This was not looked into further.

## Rebuild (about 4 minutes)
`build.py`, `tess_ephem.py`, `itf_build.py`, then `supplement.py DATADIR SKYDEX_CLONE`. Downloads needed in DATADIR: `mpc/` (MPCORB.DAT.gz, DAILY.DAT, Distant.txt, itf.txt.gz), `jpl/` (de440s.bsp, comets.json), `supp/` (Table_S1_catalogue.csv).
