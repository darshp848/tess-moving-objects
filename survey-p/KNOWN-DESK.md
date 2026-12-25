# Known-object desk of survey-p

25 December 2026. Work of an AI program; no astronomer has checked it. Nothing was sent to anyone.

## Use
    python survey-p/known_check.py SECTOR CAM CCD        # writes survey-p/known/sSSSS_C_D.csv and .json, prints a summary
    python survey-p/recovery.py SECTOR CAM CCD [...]     # known objects found, by V, fast and slow

Options: `--dir` (other result folder), `--zmin`, `--no-reverse`, `--reverse-all` (below z 8 too), `--random N` (chance rate; slow with the reverse test, about 5 s per track). One core, about 1.3 GB, 15 to 40 s per field. A lock lets only one run at a time. The classes are explained at the top of `known_check.py`. `desk/rebuild.sh DIR` holds the steps that made the data (about 20 minutes, 5 GB; the steps ran one by one here, the script as a whole was not run).

## Sources, fetched 25 December 2026 about 00:16 UTC
| Source | Content |
|---|---|
| MPC orbit file, with DAILY and Distant | 1,603,986 orbits |
| JPL comets | 3,574 with an epoch within 60 years of 2021 |
| MPC isolated tracklets | since 04:05 UTC: 1,221,372 from July 2018 to December 2026. Runs before that had 565,471, to April 2022, so fields of Sectors 52 and later had none |
| Reported orbits (`tools/d/supplement.py`) | 3,165 (3,193 since 04:05 UTC): SkyDex of 24 December 23:59 UTC (25 December 03:49), Giorgi (Zenodo 25157200), 24 that only JPL lists, three from `LITERATURE.md`; 723 without a place along the orbit |
| Published positions | OrbitSift (G. Cerati, arXiv 2611.14330v6) and Giorgi: 2,758 objects, 42,057 positions. One orbit was fitted to each; 41 fits failed or have rms over 1 arcsec |
| Our own signals | orbits of 24 of A1 to A32, and of C56. Open peaks of `results/OBJECTS.csv` on the same chip are named |

## Method
Built on worker D's tool (`tools/d`), session Q's orbit code (`identity-2`) and session K's desk. All objects to V 24.5 near the chip are placed at 27 times in the sector, seen from TESS.
- **Direct:** 3 px at mid-sector and 1.5 px/day for a sound orbit.
- **Reverse, z 8 or more:** all bound orbits that fit the track are carried to the dates of 9,304 objects (published lists, and MPC objects of one opposition with q over 4 au), then one orbit is fitted to both. It counts only for arcs of 5 days or more.
- **CROSS:** the light of all catalogued asteroids that pass over the track is added up. Rule: 0.3 or more of what the peak needs, and 0.3 or more of the signal at those times. **This rule was set after looking at S44 1-1 and S46 1-4**, so their counts are not an independent test. The new fields are.

## Tests
| Test | Result |
|---|---|
| S44 1-1, six peaks over z 12 that the pipeline left unmatched | all six KNOWN: catalogued Jupiter Trojans within 2.4 px |
| S44 1-1, all 130 peaks | 109 known, 1 probably, 15 CROSS, 5 unexplained |
| S46 1-4, all 45 peaks | 8 known (one is our own A6, found from its orbit), 29 CROSS, 8 unexplained |
| S44 1-3, all 10 peaks | 7 known, 2 CROSS, 1 unexplained |
| Reverse test on S44 1-3 z 14.7 | finds 2026 WM7 from its 8-day arc (chi2 0.4), and the same object in OrbitSift |
| Random tracks, 200 per field, no reverse test | known 0 of 600; probably known 1; CROSS 13 (2%); tracklet 1 |
| Random tracks with the reverse test | 1 chance match in 160 (80 on S44 1-1, 80 on S46 1-4; the S46 run used the earlier, narrower CROSS rule) |
| Known objects that the CROSS rule alone would take away | 2 of 109 on S44 1-1 |

An orbit shifted along itself (`leads`) fits by chance on 20 to 80% of random tracks. It is no identification. Reverse fits with one-day arcs are chance too: 2002 XJ91 "fits" two different tracks.

**Known objects found** (sound orbits, over 4.5 au, 20 days on the chip, z 7.5 or more):

| Field | Range | V under 21 | 21 to 21.5 | 21.5 to 22 | 22 to 22.5 |
|---|---|---|---|---|---|
| S44 1-1 | fast | 26 of 28 | 15 of 17 | 19 of 38 | 3 of 27 |
| S44 1-1 | slow | 1 of 1 | none there | 5 of 5 | 4 of 10 |
| S44 1-3 | slow | none there | 3 of 3 | none there | 2 of 3 |
| S46 1-4 | fast | none there | 1 of 1 | 1 of 1 | none there |
| S46 1-4 | slow | none there | 1 of 1 | 1 of 1 | 3 of 6 |

## Peaks asked about
- **S44 1-3 slow z 14.7 (524.8, 1282.4), our C69: known.** It is GCT0044 of G. Cerati (OrbitSift), now 2026 WM7, a Neptune Trojan in that paper. The orbit from the published positions passes within 0.2 px all sector. The credit is theirs. The MPC orbit rests on 8 days and is far off in 2021, so the usual check missed it.
- **S44 1-3 fast z 11.0 (1960.6, 244.5), our C72: unexplained.** 7.0 px/day, V about 21.9, RA 40.078, Dec +16.907 at BTJD 2512.3. No listed object, tracklet, published position or asteroid light; the reverse test gives only a one-day arc. One sector, a peak only.
- **S46 1-4, nine fast peaks of z 8 or more that nothing listed matched:** z 11.4 is our own A6. Six are CROSS (C40, C51, C52, C62, C64, C65). **C39 (z 9.3, 8.6 px/day) is unexplained** and has almost no asteroid light. C45 (z 8.7) is unexplained by the rule, but only just: asteroid light 0.60, signal there 0.29 against a line of 0.30.

## Not covered
- Main-belt and Hilda asteroids with poor orbits are compared at their listed place only; they can be degrees off in 2021. Trojans are covered where q is over 4 au.
- No orbit here for A12, A20, A22 (its published counterpart GCT0085 is in the lists), A23, A25, A30, A31 and A32, nor for open peaks of other chips and sectors except C56. These are not compared.
- Han et al. (arXiv 2611.18452) print no positions, so their objects are not compared. Of S42 to S46 they name S42 3-4 and S43 1-2 (TNO-6) and S45 2-4 (Candidate-6); look there by hand.
- Embargoed lists, MPEC texts, SkyBoT and JPL's own identification service were not used.
- V of peaks that the pipeline did not measure is estimated from z (V 22.6 at z 7.5). The asteroid light depends on it.
- The CROSS rule can hide a real object that asteroids happen to cross, in about 2% of cases. Such peaks stay in the CSV.
- For the three test fields the pointing came from one frame header; for our own fields the run's own `meta.json` is used when it is on disk.

## Update, 25 December 04:15 UTC
S82 1-4, S83 1-3 and S83 1-4 were run again with the longer tracklet file: no class changed and no unexplained peak has a tracklet on its track. For an orbit from ground places, `desk/orbit_check.py CHAIN.json CLOUD.json OUT.json` compares it with every list; first use in `follow/P4known.md`.

## Last fields, checked 25 December 2026, 05:32 UTC
S82 1-3, S44 1-2 and S42 2-2: every peak of 7.5 or more is a known object. S70 1-3: 85 peaks, 60 known, 1 probably known, 20 CROSS, 4 unexplained:

| Peak | z | px/day | RA, Dec at mid-sector | Note |
|---|---|---|---|---|
| fast (706.3, 1273.3) | 11.5 | 10.4 | 343.1765, +0.9858 | no list, tracklet or asteroid light. Linked with P1, see `follow/P1known.md`. The one-sector reverse test covered only 150 of 1,301 screened objects; the two-sector orbit replaces it |
| fast (1569.1, 178.5) | 8.1 | 15.9 | 339.2841, -5.9940 | above 14 px/day, where many peaks are false |
| slow (1771.9, 1937.7) | 8.4 | 2.2 | 349.0812, -3.2152 | next to the peak below; the only reverse fit is a one-day arc, chance |
| slow (1787.5, 1939.8) | 7.9 | 3.2 | 349.1278, -3.2949 | 16 px from the peak above: probably one cause for both |

One sector each, so these are peaks only. The JPL service was not asked for them.
