# Known-object check (worker D)

`known.py DATADIR tracks.json out.json` lists every known object that could cause a TESS track. Input format and result classes are in the header of `known.py`. About 1 to 3 s per track.

## Sources, downloaded 24 December 2026
- Minor Planet Center `MPCORB.DAT` of 23 December 2026: 1,603,515 orbits, 367,249 of them with an orbit reference from MPEC 2026-V to 2026-Y. `DAILY.DAT` and `Distant.txt` add nothing to it.
- JPL comets: 3,574 with an epoch within 60 years of 2021.
- Credit for `supp.json.gz`: SkyDex contributors (github.com/macrogrants/skydex, CC BY 4.0), with the GCT list of G. Cerati; F. Giorgi, Zenodo 25157200 (CC BY 4.0); JPL SBDB. Columns were renamed and rows merged; nothing else was changed.
- `supp.json` (a copy is in `supp.json.gz`), 3,117 orbits reported recently, many without a designation: SkyDex (with the GCT list), Giorgi (Zenodo 25157200), DTN0001, DTN0002, P9c0002, and 24 objects that JPL lists and the MPC file lacks. For 688 of them the place along the orbit was not published, so the whole orbit is compared with the track.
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
| 100 random empty tracks, 6 to 18 px/day, with the final limits | CROSS 5, all other classes 0. Before the last change (comets with long arcs held near their orbit, WEAK and REPORTED only to V = 24) there were 6 WEAK |

So MATCH, NEAR and REPORTED mean something on a fast track. For WEAK, read `shift_deg`, `U` and V before believing it. The tests with known objects above were run before that last change, which hides poor orbits fainter than V = 24 on purpose. CROSS is only a warning that light from a bright asteroid may be involved.

## First use
Gate field Sector 19 camera 1 CCD 1, peaks from `results/gates/s0019_1_1_fast.txt`, path rebuilt from the printed numbers:
- z 31.1: MATCH with 2007 RG283, within 0.6 px over the sector.
- z 10.5 (x 1840, y 1507, RA 77.0512, Dec +44.4688 at BTJD 1828.6, 16.7 units of 21"/day toward position angle 265): **no known object, no reported object, no unlinked tracklet, no planet near.** Still one peak in one sector.
- z 7.6 (x 433, y 210): nothing either.

Repeated at 09:35 UTC with the corrected sky positions (lead commit 71595ea): same result for all three.

`field_check.py` does this for a whole field result.

## Not covered
- Reported objects with no published orbit, embargoed lists, and TESS TNO-1, 3, 4, 6 and 8 to 11 and the eight MIT candidates, which have no position in the MPC file that we could tie to them.
- Close approaches to planets between epochs are integrated with a fixed step of one day at best.
- The catalog magnitudes can be wrong by 0.3 mag or more.
- SkyBoT: one comparison only (0.3 deg around RA 61.0, Dec 43.4, 11 December 2019). All three objects it lists are found, and one fainter one. Positions differ by 5 to 80 arcsec, more for nearer objects. Ours agree with JPL from the TESS position, so the difference probably lies in the TESS position SkyBoT uses. This was not looked into further.

## Rebuild (about 4 minutes)
`build.py`, `tess_ephem.py`, `itf_build.py`, then `supplement.py DATADIR SKYDEX_CLONE`. Downloads needed in DATADIR: `mpc/` (MPCORB.DAT.gz, DAILY.DAT, Distant.txt, itf.txt.gz), `jpl/` (de440s.bsp, comets.json), `supp/` (Table_S1_catalogue.csv).

## Second check, for objects that have an orbit: `lastobs.py` (24 December 2026, 15:52 UTC)
`known.py` moves catalog orbits to the TESS date. For a 7-day arc that can be wrong by many degrees and by the shape of the orbit, so the WEAK class misses it. Example: the S33 1-3 peak (746, 486) is 2026 GW20, whose catalog orbit was 16 deg away on the TESS date. `known.py` listed nothing.
`lastobs.py` turns it round: our orbit is moved to the date of the last observation of each of 27,599 objects beyond Jupiter in the MPC file, where even a short arc gives the right place.
- Control: the orbit of the S33 1-3 peak finds 2026 GW20 at 0.000 deg.
- **A1, A2, A3, A4, A5, A6, A7, A8 and A9 of `results/OBJECTS.md`: no match.** Nearest entries are 0.13 to 1.2 deg away at other distances and inclinations (closest: A7 and 2014 OX393, 0.13 deg, i 14.7 against 31.5). States used: `lastobs_states.json`, result: `lastobs_result.json`.
- It needs an orbit good to about a degree at the date compared. It does not cover reported objects outside the MPC file.
