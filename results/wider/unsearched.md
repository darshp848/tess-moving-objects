# What has not been searched, and is it worth it? (24 Dec 2026, 16:58 UTC)

**Answer.** Nothing left beats the first pass that is already done (about 0.5 new objects per machine hour). The best remaining sky is the ecliptic strip: Sectors 42-44, camera 1, 11 fields, about 3 machine hours. I expect about 0.3 new per hour there, so about one object, uncertain by a factor of 3. High latitudes, the poles, rates under 1 px/day, close backward orbits and a variability search are not worth it.

Marks: M measured in this survey; C computed from JPL orbits and measured completeness; P from a paper; G guessed.

| Rank | Option | Fields | Hours/field | Real/field (known or not) | Real/hour | **New/hour (range)** | New in all | Noise peaks/field, z>=7.5 |
|---|---|---|---|---|---|---|---|---|
| - | Done: cam 1, S1-23 | 76 M | 0.20 M | 3.1 M | 16 | 0.53 (0.3-0.9) | 8 | 0.64 M |
| 1 | Ecliptic S42-44, cam 1 | 11 | 0.26 M | 4.6 C (4.5 M, 2 fields) | 18 | **0.31 (0.1-0.6)** | 0.9 | 0 in 2 fields M; asteroids extra |
| 2 | Ecliptic, rest of S42-46, cam 1-2 | ~20 G | 0.26 | 4.6 C | 18 | 0.16 (0.03-0.5) G | 1.6 | asteroids: up to 36 M |
| 3 | Ecliptic S91-92, cam 1-2 | 13 | 0.53 | 4.6 C | 9 | 0.15 (0.05-0.3) | 1 | 1.2 G |
| 4 | Cam 1 again, S47-55 | ~28 G | 0.26 | 3.1 | 12 | 0.13 (0.04-0.25) | 0.9 | 0.6 M |
| 5 | S97-98 cam 1, 55 days | 8 | 1.0 G | 5.1 C | 5 | 0.10 (0.04-0.24) | 0.8 | 0.6 G |
| 6 | Latitude 30-42 (cam 2) | 40 | 0.20 | 0.40 C | 2 | 0.09 (0.03-0.5) | 0.7 | 0.6 G |
| 7 | Milky Way fields again, better star model | 14 | 0.20 | +0.4 G | 2 | 0.07 (0-0.2) | 0.2 | 0.6 |
| 8 | Cam 1 again, S56-90 | ~90 G | 0.53 | 3.1 | 6 | 0.06 (0.02-0.12) | 3 | 0.6 |
| 9 | 18-26 px/day, without Trojans | 76 | 0.20 G | 0.2 C | 1 | 0.05 (0.02-0.16) | 0.8 | 0.6 G |
| 10 | Latitude 54-90 (cam 3-4) | 208 | 0.20 | 0.09 C | 0.5 | 0.02 (0.01-0.1) | 1 | 0.6 G |
| 11 | Latitude 42-54 | 52 | 0.20 | 0.08 C | 0.4 | 0.02 (0.005-0.1) | 0.2 | 0.6 G |
| 12 | Backward, over 18 px/day | 76 | 0.15 G | 0.02 C | 0.1 | 0.01 (0-0.04) | 0.1 | 0.4 G |
| 13 | Under 1 px/day | 76 | 0.15 G | 0 C | 0 | under 0.005 G | ~0 | not measured |
| - | Strong variability | - | ~0 | - | - | ~0 | under 0.1 G | - |

Times exclude follow-up.

## How it was calculated
- **Known objects.** 27,659 JPL orbits (a > 4.6 au) moved to three dates, times the measured completeness (V50 22.03 fast; 21.8 and 21.4 slow).
- **Check, 118 fields, predicted / found per field (M).** Latitude 12: fast 1.13 / 1.17, slow 2.45 / 2.91. Latitude 24: 0.58 / 0.60 and 1.30 / 1.55. The offsets (1.03, 1.19) are applied in the table.
- **New objects.** The 76 first-pass fields gave 11 without a match: 4 confirmed, 7 linked (counted as 0.6 to 0.7 each, G). New per known found: 0.055 fast, 0.026 slow, each good to a factor of 2. All rows assume these ratios.
- **Latitude.** Nine of the 11 lie at latitude 12, two at 24. Per known object: 0.057 against 0.024: no sign of a rise with latitude.
- **Repeats.** A second pass should give 0.31 of the first (C). That predicts 1.4 for the 42 repeat fields; I know of one new pair (S28 1-1 with S68 1-2, session M).

## Row by row
- **Ecliptic.** Five of its CCDs were already run here as second epochs (M). Camera 1 (S43 1-2, S46 1-4): normal depth in S46, no reversed peak, 9 known objects found. Camera 4 (S43 4-2, 4-3, S45 4-2, slow range) fails: 1 of 20 known objects brighter than V 22 found, 17 reversed peaks. The catch: S46 1-4 has 38 fast forward peaks at 7.5 and only 2 are known distant objects. It points about 35 deg from opposition, where asteroids slow down, and reversed tracks do not show them. S43 1-2, nearer to opposition, has 7. I took off 20% for this and 48% for overlap and earlier surveys (both G), and half again for row 2.
- **High latitude.** Known objects drop from 1.9 per field at latitude 24 to 0.37 at 36 and 0.07 at 48 (C). Petit et al. 2017 (Sect. 5.1) fit an inclination width of 14.5 deg. That allows 0.27 slow objects per field at 30-42, against 0.14 known, hence the wide range. Murtagh et al. 2025 (Sect. 3.1) expect at least 96% of Rubin's Centaurs within 40 deg.
- **Milky Way.** Already searched within 30 deg of the ecliptic: 14 first-pass fields lie within 15 deg of the plane. Known objects per field there: fast 1.00 against 0.89 elsewhere, slow 1.96 against 2.38 (M).
- **Over 18 px/day.** About 60 known Jupiter Trojans per field, over 300 in the clouds (C). JPL has 11,648 with H < 15, about what Vokrouhlicky et al. 2024 (Table 3) imply. Perhaps 1 to 3 new faint ones per field remain (G). By raw count they would top the table, but they are not the target.
- **Backward.** The present search finds 93% of injected backward orbits (test 7a on `methods`); only those nearer than about 13 au are missed.
- **Under 1 px/day.** Beyond about 160 au. No JPL object moves this slowly. For Planet Nine 78% of the predicted range is excluded; the rest has median V 22.0 (Brown et al. 2024, Sect. 6), below our limit.
- **Variability.** Simulated 1 mag light curves with periods up to 3 days pass the segment tests.

## Who else
Han et al. (572 fields, 95 sectors, 1-6 px/day) cover the slow range of rows 1 to 5 and 8. I know of none for the fast range. Rubin goes about two magnitudes deeper in the south and has 2,440 new TNOs (Holman et al. 2026, 2610.38693).

## Doubts
- A published Centaur count (21,400 with Hr < 13.7; Kurlander et al. 2024, Sect. 4.4) with my guessed orbits gives 4 to 10 times more than are known. The survey does not see them, so I did not use it.
- Fast lists hold about 1.1 more forward peaks per field than known objects and noise explain (M), many probably faint asteroids.
- Not opened: Brown 2001, Nesvorny 2019, Weryk 2016, Bernardinelli 2023.

## Advice
1. If machine time is free, run S42-44 camera 1. The depth in S46 1-4 was normal.
2. First mask asteroids to V 21.5 instead of 19. In the one test (S9 1-3) that cut forward peaks from 40 to 15 at z 6.5, but only from 5 to 4 at z 7.5.
3. Otherwise second epochs and ground checks of the peaks in hand are the better use of time.

Scripts, all in `/tmp/claude-0/-home-user-tess-moving-objects/fd967ac6-ee4d-5cc0-a58e-a58bb4dd9646/scratchpad/pop/`: `anchor.py` (survey counts), `known.py` and `model.py` (known objects, light curves), `rank.py` (table), `later.py` (sector pointings), `centaur_mc.py` (the check that failed).
