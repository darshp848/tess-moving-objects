# Literature notes

Searched on 24 December 2026, 07:43 to about 08:00 UTC, by the literature agent.
Tags: **[F]** read in full text, or the relevant sections of it. **[A]** abstract or record page only. **[S]** search snippet or another paper's description only. **[C]** computed here from public catalogs.

## 1. Has anyone already run a blind TESS stack at 6 to 18 pixels per day?

**Yes, in a limited form. The claim in the first `BRIEF.md` was false as worded; it was corrected on 24 December, 17:01 UTC.**

**Nguyen, Woods, Ruprecht & Birge 2024 (AJ 167, 113, doi 10.3847/1538-3881/ad20e0) [F, all but part of the algorithm section]** ran a blind stack whose velocity grid contains our range.
- Data: Sector 5, camera 1, CCD 4. First 512 frames (10.7 days), one CCD (Sect. 4).
- Grid: 0 to 1 pixel per frame along the ecliptic and -1 to +1 across it, step 1/128 pixel per frame. At 48 frames per day this is 0 to 48 pixels per day in steps of 0.375. Our 6 to 18 pixels per day is 0.125 to 0.375 pixel per frame, so it is inside the grid.
- Stack length: 128 frames (64 h), with a detection needed in two or more consecutive blocks.
- Star removal: the background subtraction of Woods et al. 2021.
- Depth: over 40% complete to V = 21, for all known asteroids together. No figure for slow objects.
- Result: 2,145 tracks, 1,997 matched to known asteroids (a = 2.1 to 4.0 au), 148 unmatched and not followed up. Matched objects moved +0.4 to +1 pixel per frame along the ecliptic (19 to 48 pixels per day). **No detection in our range is reported.** Their footnote 10 says that slow objects are removed by the star subtraction (the printed limit, 0.02 arcsec/s, looks like a misprint). So inside the velocity grid does not mean detectable.
- Discussion item 7: the same pipeline, with 512-frame stacks and a smaller velocity range, recovered known TNOs and Centaurs, "early results". No fields, rates, completeness or candidates are given. We found no later paper with them.

**Powell et al. 2026 (arXiv 2605.12391, AJ, doi 10.3847/1538-3881/ae6cfc) [F, key sections]** is not a stack. It ran on the same images with no preset speed limit; whether it can detect objects this slow is not shown. A neural network with no set speed limit was run on Sectors 1 to 26 in 64-frame (32 h) blocks. 50% detection is at V = 20.6 to 21.1 for 40% to 10% pixel precision (Table 3). It gives no separate result for slow objects.

### What can still be said
> "We found no published blind TESS stack that uses a whole sector at 6 to 18 pixels per day, reports completeness as a function of speed in that range, or reports candidates there. Nguyen et al. (2024) included these speeds in a 64-hour stack of one CCD and reported no detections in the range. Searched 24 December 2026."

Do not write "first" or "never searched". Two gaps weaken even this sentence:
- Yu (Zenodo 25060485) keeps all files closed, so its speed range is unknown.
- Stasiulis (DTN0001 to DTN0003) has not released the search code or its speed range.

### Other TESS searches checked against the range
Approximate conversion: 1 pixel/day = 0.875"/h, so 6 to 18 pixels/day = 5.3 to 15.8"/h.

| Search | Speed or distance searched | Overlap with 6-18 px/day | Read |
|---|---|---|---|
| Han et al. 2026 | 1-6 px/day | edge only | F |
| Rice & Laughlin 2020 | 70-800 au; 4 to 47 px in Sector 18, up to 58 in Sector 19 | none | F, parts |
| Ganapathi 2022 (2209.09848) | about 5-80 px in 27 days (up to 3 px/day) | none | F, parts |
| Walton, Zenodo 25174859 | 0.15-1 and 1-6 px/day | edge only | F |
| Sharma, Zenodo 25508279 | distance shells 29-100 au | none or edge | F, TESS sections |
| Wilson, SkyDex, 17 Dec 2026 | 35-110 au | none | F |
| "P9c0002", SkyDex, 10 Dec 2026 | not stated; object at 32 au | unknown | F |
| Stasiulis DTN0001-0003 | not stated; objects at 28-43 au | unknown | F |
| Yu, Zenodo 25060485 (v3: 25108751) | files restricted | unknown | A |
| Garcia, Zenodo 25567714 | known object only (2026 ED138) | none | A |
| Zhang, Luo & Chen 2025 (AJ 170, 187) | start grid 0.6-1.0 px/frame, about 29 px/day and faster | outside | F |
| Woods et al. 2021 (PASP 133, 014503) | single frames, no stack; 90% complete at V = 19 | too shallow | S, excerpts |
| Pal et al. 2018, 2020 (TSSYS-DR1) | known objects, V up to about 19 | not blind | A |
| Alexandersen, Holman & Payne 2026 | method; injections from 6.6 to 500 au | no search done | F |
| GitHub: gastonheinz/tess-tno-shift-stack | about 35-250 au | none | README |
| GitHub: oklo/tess-trans-neptune-recoveries | known objects | not blind | README |

Payne, Holman & Pal 2019 (1911.03676) [F] called a Centaur search with d of about 10 au or more "computationally feasible" and gave a cost, but did not run it. NASA proposal G03172 (Payne) planned an all-sky survey [S]; we found no result paper.

Kepler and K2: one web search found no blind stack for Centaurs. K2 papers follow known objects (for example 2002.11388, ten Centaurs) [S].

## 2. Facts that should change the plan

1. **Two gate objects now have public orbits, so exact tracks are available from JPL Horizons.** [C]
   - **TESS TNO-5 = 2026 XZ5.** Horizons (from TESS, `500@-95`) agrees with the Stasiulis positions to about 13" in Sector 19 and 4" in Sector 60. Speed in Sector 19: 3.80"/h, about 4.3 px/day. JPL V = 21.46.
   - **TESS TNO-2 = 2010 WD81** (very likely). JPL a 63.2, e 0.452, i 16.38, H 3.62; Han a 62.65, e 0.451, i 16.40, H 3.6. First observation 2010-11-17, the same night as Han's first Pan-STARRS1 date. Speed in Sector 19: 2.07"/h, about 2.4 px/day.
   - **TESS TNO-7 = 2025 LK15** (likely, from orbit and H only). MPEC 2026-Y42.
   - Use these tracks only after the blind run, to score it.

2. **Undiscovered Centaurs of V < 21.5 are probably few, so a null result is the likely outcome.** See Section 5. Rough estimate: 0 to 50 on the whole sky, or 0 to 0.35 per CCD-sector before completeness.

3. **The Milky Way and the far north may not be the best places for Centaurs.** In mid-2019 the known Centaurs brighter than V = 21.5 show no deficit there (Section 5). A Centaur at 15 au moves about 6 degrees per year along its orbit, so it leaves the plane within a few years and other surveys can catch it. The Milky Way argument holds for TNOs at 40 au and beyond. It is weaker for Centaurs. Crowded fields also cost depth.

4. **Subtract a Gaia star model; a median template alone is about 0.65 mag shallower.** Walton's injections in one crowded Sector 19 field gave V50 = 20.68 with the donut template and principal components, and 21.33 with a Gaia model and principal components. Gaia model plus donut gave 21.28, so no gain. This was at 1 to 6 px/day; test it again at our speeds.

5. **MIT did miss an object in a field and speed range it searched.** P9c0002 (32 au, V about 22) was found by another search in Sectors 20 and 47, camera 1 CCD 1, at S/N 9.8 and 9.6. That is the same CCD and the same sectors as TESS TNO-3. DTN0002 is a weaker example: it lies at ecliptic latitude about -35 deg in camera 2, probably outside most MIT fields (our inference; no field list is published).

6. **Include TESS's own motion.** Rice & Laughlin (Sect. 4.1): the spacecraft orbit shifts an object by more than 1 pixel inside 32 au. This grows as 1/distance, so it is roughly 2 to 5 pixels at 7 to 15 au.

## 3. The papers named in the brief

### Han et al. 2026, "Eleven TNOs and Eight Candidates" (arXiv 2611.18452) [F]
**Coverage.** 572 CCD fields in 95 sectors, 2018 July 25 to 2026 November 6. CCDs with at least one fifth of their area within 30 deg of the ecliptic, plus 76 fields farther out from the 18 sectors searched first (between 56 and 88, all CCDs of cameras 1 and 2). **No list of fields is published**, only the map in Figure 3a. No positions and no speeds are given for any object.

**Method (Sect. 2).**
- TICA images. TGLC model of all Gaia DR3 stars, fitted to 3 h averages. Fitting each frame instead changes the noise by only 0.3%.
- Donut median, 1.5 to 3 days before and after. A source keeps 90% of its flux at 1 px/day and over 99% above 1.5.
- Spatial high-pass filter, column median, inverse-variance weights.
- About 11,500 velocities: 1 to 6 px/day, within 30 deg of the parallactic direction, step 0.04 px/day, with orbital curvature. Gaussian matched filter, sigma 0.8 pixel.
- 5 x 10^10 trials per field; 90 s per CCD-sector on an H200 GPU.

**Thresholds.** Field S/N of 7 or more. Six segments must agree (chi2 per degree of freedom below 2.5) and 60% of the S/N must remain without the strongest segment. For linking: local S/N of 5.5 or more, and one member above 6.5. Local S/N is typically 0.84 of the field value.

**False alarms.** 3,610 reversed-track detections against 4,064 unmatched forward ones. Their words: no S/N limit makes a one-sector detection reliable. Three linked objects with every local S/N above 8 were rejected by ZTF. Known culprits: 61 repeats at one detector row, crosstalk copies of Uranus and Neptune, and main-belt asteroids near their stationary points.

**Completeness.** 110 of 113 appearances recovered at V < 20.5. 50% at V = 21.57 with local S/N of 7.95 or more. This is before quality cuts, which 79% pass. Linking works for 79% of pairs. No injections were done. 314 known objects recovered, **20 of them Centaurs**.

**Noise [C, from Table 2].** Flux errors are 0.04 to 0.08 e/s per sector for most objects. V = 21.2 corresponds to about 0.8 e/s.

New TNOs (Tables 1 and 2). "S/N" is on the fitted orbit.

| TNO | a | e | i | q | r (au) | V | H | Sector / camera-CCD / S/N |
|---|---|---|---|---|---|---|---|---|
| 1 | 58.62 | 0.365 | 21.93 | 37.25 | 37.6 | 21.7 | 5.9 | 7/1-1/12.2, 34/1-1/9.1, 61/1-1/8.9, 88/1-1/7.7, 99/1-4/4.2 (predicted) |
| 2 | 62.65 | 0.451 | 16.40 | 34.39 | 56.9 | 21.1 | 3.6 | 19/1-4/10.3, 59/1-4/10.6, 73/1-3/9.5 |
| 3 | 53.99 | 0.311 | 27.13 | 37.20 | 39.7 | 22.1 | 6.1 | 20/1-1/8.7, 47/1-1/9.5 |
| 4 | 41.47 | 0.018 | 22.71 | 40.71 | 42.2 | 21.6 | 5.4 | 1/1-2/7.4, 28/1-1/8.7, 68/1-2/10.2, 95/1-2/12.8 |
| 5 | 46.11 | 0.317 | 24.30 | 31.50 | 31.6 | 21.2 | 6.2 | 19/1-1/13.9, 60/1-2/11.8, 73/1-1/11.1 |
| 6 | 46.40 | 0.165 | 26.31 | 38.74 | 42.5 | 22.0 | 5.7 | 17/1-3/6.6, 42/3-4/7.0, 43/1-2/6.4, 57/1-4/8.3, 70/3-1/8.2 |
| 7 | 43.70 | 0.114 | 22.74 | 38.72 | 40.5 | 20.8 | 4.7 | 13/1-1/7.8, 67/1-1/16.2, 105/1-4/15.4 |
| 8 | 43.94 | 0.099 | 25.90 | 39.58 | 42.2 | 21.6 | 5.4 | 7/1-4/7.7, 88/1-4/8.5 |
| 9 | 39.22 | 0.239 | 16.70 | 29.83 | 31.2 | 21.7 | 6.7 | 67/1-3/8.4, 94/1-3/8.5 |
| 10 | 55.25 | 0.303 | 27.23 | 38.49 | 46.6 | 22.0 | 5.3 | 8/1-1/6.7, 89/1-1/9.5, 100/1-4/8.3 |
| 11 | 39.01 | 0.364 | 21.64 | 24.81 | 25.0 | 22.1 | 8.0 | 69/1-1/8.2, 96/1-2/8.5, 107/1-3/7.5 |

Candidates without ground confirmation (Tables 1 and 3). S/N is local. Their a and e are poorly known.

| Candidate | i | r (au) | V | H | Sector / camera-CCD / S/N |
|---|---|---|---|---|---|
| 1 | 18.6 | 34.6 | 21.9 | 6.4 | 94/1-3/9.7, 105/1-3/8.5 |
| 2 | 29.1 | 30.4 | 21.9 | 7.0 | 94/1-2/9.5, 95/1-1/7.2, 105/1-2/8.8 |
| 3 | 21.2 | 26.6 | 21.9 | 7.6 | 67/1-2/7.6, 95/1-1/9.2, 105/1-2/9.4 |
| 4 | 37.2 | 38.3 | 22.0 | 6.1 | 67/1-2/7.5, 95/1-4/9.1 |
| **5** | 24.0 | 36.9 | 22.2 | 6.5 | **2/1-1/7.9** (2018 Aug 23-Sep 17), **29/1-1/7.8** (2020 Aug 26-Sep 17) |
| **6** | 12.1 | 52.1 | 21.8 | 4.6 | **6/1-3/7.7** (2018 Dec 17-2019 Jan 6), **45/2-4/6.6** (2021 Nov 8-Dec 2) |
| 7 | 15.5 | 31.3 | 21.8 | 6.8 | 94/1-3/7.0, 105/1-3/7.6 |
| 8 | 23.6 | 41.0 | 22.1 | 5.9 | 95/1-1/7.5, 105/1-2/7.2 |

Candidate-5 flux: 0.33 and 0.34 e/s. Candidate-6 flux: 0.53 and 0.43 e/s. Both are fainter than MIT's 50% point, so failing to see them in our data would not disprove them.

They also link a Neptune Trojan candidate (a 30.03, i 20.3, L4) that matches GCT0044, now 2026 WM7.

### Han et al. 2026, precovery of 2026 ED138 (arXiv 2610.40106; RNAAS) [F]
Known-track stack in Sectors 12, 39, 66, 93, 104: 9.9, 5.1, 14.6, 20.0, 20.7 sigma at T about 19.0, with 7 to 21 Gaia stars per pixel. The star model plus running median leaves 0.5 to 1.7% of the original scatter, 1.5 to 2.7 times less than the median alone. V - T = 0.65.

### Koblischke, Anthropic post, 8 December 2026 [F, through a page summary]
Independent find of TESS TNO-2, starting from a December 2019 field, then 2022 and 2023, ZTF, Pan-STARRS1 and Subaru. Up to 25,000 trial paths per patch. No sector, coordinate, depth or threshold is given. Quoted size 700 to 900 km. This is the "Koblischke dwarf planet": the same object as TNO-2, not another one.

### Rice & Laughlin 2020 (arXiv 2010.13791; PSJ 1, 81) [F, parts]
Sectors 18 and 19, Galactic plane. 70 to 800 au. x shifts of 4 to 47 px and y shifts of -8 to +8 px per sector. Star removal by a polynomial per pixel or by principal components, with the brightest pixels masked. Reliable for V < 21 at 150 au or less. 17 candidates. Follow-up of two with a 4.2 m telescope found neither (de la Fuente Marcos et al. 2022, MNRAS 513, L78) [A].

### Alexandersen, Holman & Payne 2026 (PSJ 7, 192) [F]
A method paper with no blind search. Sector 5, camera 1, CCD 4.
- Donut template: median of d frames on each side, skipping h frames next to the target frame. Tested h = 40, 60, 80, 100, 160 and d = 10, 20, 40, 120 (30 min frames).
- For faster objects use a small h (40 frames = 20 h) and d up to 40. For slower ones use a larger h.
- 2003 UZ413 (43 au) stacked: S/N 6.2 with a plain median, 18.1 with h40 d10, 10.2 with h160 d40. Sedna: 6.7, 13.4, 14.8.
- About 6 pixels radius holds 99% of the light, so an object must move about 12 pixels to clear its own light fully. At 6 px/day that is 2 days; at 18 px/day it is 16 h.

### Yu, Zenodo 25060485 [A]
Ecliptic latitude 41 to 54 deg. 364 detections (202 unique), all called artefacts, unconfirmed or untestable. Null. Files restricted in every version, so speeds, sectors, depth and method were not seen.

### Walton, Zenodo 25174859, version of 14 December [F]
- 78 blind tiles of 0.70 x 0.47 deg in Sectors 3 (22), 4 (19), 42 (23), 45 (14), ecliptic latitude 0 to -7 deg, plus 55 follow-up tiles. About 43 sq deg.
- Speeds 0.15 to 1 and 1 to 6 px/day, 3 h bins. Threshold S/N 7.
- V50 = 21.33 in one Sector 19 field; not measured per tile.
- 132 candidates, none confirmed. Reversed tracks gave as many detections as forward ones (1,639 against 1,396 in the 1 to 6 px/day range).
- Bright completeness stops at 75 to 83% in the Galactic plane, because stars and masks cover the rest.
- `catalog/searched_tiles.csv` and `candidates.csv` hold positions. MIT licence for the code.

### Sharma, Zenodo 25508279 [F, TESS sections]
- 48 clean fields in Sectors 1 to 22, 222 sq deg, latitudes 7 to 54 deg. Field centres are in `bundle/census_canonical_data.json`.
- **The next values (shells, 96.7%, 77.2%) are not on the record's page** (check of 24 December, 17:05 UTC); they were read in the record's files, and the exact place was not written down. Do not quote them further.
- Seven shells from 29 to 100 au. Even frames only. Five-day rolling median, background surface, 8-mode principal components.
- S/N 6 or more plus split-half and shape tests, then a check on the unused odd frames.
- Injections before detrending: 96.7% at T = 20.0 (V about 20.6), 77.2% at T = 20.5 (V about 21.1). Only 6 to 8 injections per field.
- 18 known objects recovered, no new ones. 18 of 18 noise peaks failed the odd-frame test; 11 of 11 real objects passed.

**Useful idea:** hold back part of the frames as an independent check on each candidate.

### Stasiulis, Zenodo 25064068, 25084997, 25420941 [F]
Each sector is split in two halves and a source must appear in both. Speed range, depth and star removal are not described; the search code is not public.

| Object | a | e | i | H | TESS sectors (S/N per half) |
|---|---|---|---|---|---|
| DTN0001 (found first by Gao in Gaia DR4) | 42.46 | 0.028 | 41.55 | 4.2 | 11, 65, 100, 101 (3.4 to 8.7) |
| DTN0002 | 49.60 | 0.423 | 33.95 | 6.5 | 7/2-3 (6.7, 4.9), 34/2-3 (7.5, 11.4), 61/2-3 (9.4, none), 89/2-4 (13.7, 12.2) |
| DTN0003 = TNO-5 | 44.7 | 0.301 | 24.32 | 6.2 | 19, 60, 73 (5.8 to 12.0) |

TESS positions of TNO-5 (degrees, good to about 15"):

| UTC | Sector | RA | Dec | S/N |
|---|---|---|---|---|
| 2019-12-04 12:43 | 19 | 90.08452 | +47.22917 | 10.8 |
| 2019-12-17 13:18 | 19 | 89.59235 | +47.25409 | 11.5 |
| 2022-12-29 23:18 | 60 | 99.37295 | +45.84628 | 12.0 |
| 2023-01-14 09:21 | 60 | 98.79628 | +45.82309 | 10.8 |
| 2023-12-19 00:48 | 73 | 103.05551 | +45.16044 | 5.8 |
| 2023-12-30 22:14 | 73 | 102.62024 | +45.18816 | 12.0 |

## 4. Objects announced since November 2026, for the known-object check

**Check at least JPL/MPC, then the SkyDex board (skydex.org, GitHub `macrogrants/skydex`), then the Zenodo lists below.** Many recent finds have no designation and will not appear in JPL, MPC or SkyBoT. Most entries are single-author reports without peer review.

### With a designation
| Object | a | e | i | H | Note |
|---|---|---|---|---|---|
| 2026 ED138 | 42.9 | 0.142 | 24.5 | 2.9-3.2 | Rubin; MPEC 2026-U85 (October) |
| 2010 WD81 | 63.2 | 0.452 | 16.4 | 3.6 | very likely TESS TNO-2 |
| 2026 XZ5 | 46.6 | 0.323 | 24.3 | 6.4 | TESS TNO-5 |
| 2025 LK15 | 43.5 | 0.113 | 22.8 | 4.6 | likely TESS TNO-7; MPEC 2026-Y42, 18 Dec |
| 2026 XE3 | 45.0 | 0.233 | 25.6 | 6.3 | no match to Han's list |
| 2026 WM7 | 52.4* | 0.53* | 16.5* | 7.3 | = GCT0044, Neptune Trojan; *8-day orbit, the true a is 30.0 and i 20.3 |
| 2026 XB1 | 28.5* | 0.10* | 17.9* | 6.3 | = GCT0204; *2-day orbit |
| 2026 XP12 | 27.9 | 0.10 | 59.0 | 8.3 | 9-day orbit |

Source: JPL SBDB query, 24 Dec 2026. JPL also lists as Centaurs, all on short arcs and with q < 5.2 au: 2026 WR3, WW3, WY9, VC19, VF8, A/2026 X4, A/2026 X6. An orbit match of TNO-1, 3, 4, 6, 8, 9, 10, 11, DTN0001 and DTN0002 against JPL gave no convincing match. DTN0001 and DTN0002 were still waiting for designations on their pages.

### Without a designation, bright enough or close enough to matter here
| Object | a | e | i | q | node | peri | H | Position / note |
|---|---|---|---|---|---|---|---|---|
| **GCT0392** | 19.83 | 0.327 | 20.75 | 13.35 | 44.98 | 82.19 | 8.7 | Centaur, observed 2020-2025. V about 19.8 if seen at perihelion |
| **GCT0583** | 23.60 | 0.421 | 17.89 | 13.67 | 51.37 | 294.74 | 8.4 | Centaur, 2010-2021. V about 19.6 at perihelion |
| GCT0163 | 28.70 | 0.304 | 27.33 | 19.99 | 65.27 | 88.45 | 7.8 | V about 20.7 at perihelion |
| GCT0095 | 24.71 | 0.421 | 16.03 | 14.32 | 135.81 | 29.88 | 9.5 | V about 20.9 at perihelion |
| GCT0374 | 97.94 | 0.802 | 32.36 | 19.37 | 72.52 | 60.74 | 8.4 | V about 21.2 at perihelion |
| GCT0088 | 24.16 | 0.489 | 29.19 | 12.36 | 44.38 | 294.62 | 10.7 | V about 21.4 at perihelion |
| GCT0514 | 54.63 | 0.825 | 63.99 | 9.55 | 26.36 | 31.51 | 11.8 | perihelion November 2029 |
| P9c0002 | 39.85 | 0.226 | 29.01 | 30.8 | 2.10 | 61.62 | 7.2 | TESS S20: RA 127.0033, Dec +47.4983 at JD 2458855.712. TESS S47: 131.9366, +45.5372 at JD 2459593.404 |
| DTN0001 / Gao / Waikar | 42.01 (bary) | 0.04 | 41.56 | 40.3 | 343.2 | - | 4.2 | 2019-02-19: RA 218.9952, Dec -58.0731. 2026-12-10: 234.669, -61.471 |
| DTN0002 | 49.60 | 0.423 | 33.95 | 28.63 | 227.17 | 287.21 | 6.5 | 2019-01-24: 123.1377, -15.8290. 2021-01-22: 128.6649, -17.6278. 2025-02-26: 139.2429, -20.5422 |
| NVSC182 | 64 | - | 25.7 | 24 | 237.0 | - | 7.9 | 26.3 au; September 2018: 350.4919, +20.9535 |

V at perihelion is [C]: H plus distance terms at opposition, no phase term. The real V at a TESS epoch can be much fainter. GCT0392 and GCT0583 are worth predicting for each field. Their catalog entry shows no MPC designation, so a JPL check would miss them. The catalog is one author's and has not been checked by us.

Fainter Centaurs, not reachable by us except by chance: DJA26U01 (i 43.5), WHOLE-ITF-CEN01 (a 10.13, H 12.5), MC-CEN04 (a 9.95), DTN0006 (H 11.8), ELS25A (retrograde), CAP25A (r 22.8), GCT0517, GCT0520. Two more by Ajmera (Zenodo 25187231) are embargoed, so they cannot be checked.

### Lists to load for cross-checks
- **GCT, G. Cerati:** 509 objects, orbits only. SkyDex repo, `findings/code/gct-archive-407-tnos/catalog.csv`. Method paper arXiv 2611.14330 (not read).
- **SkyDex isolated-tracklet links:** `findings/code/sky-hunt-itf-links-2026-12/catalog.csv`, 7 or more Centaurs with epochs.
- **F. Giorgi:** Zenodo 25157200, `Table_S1_catalogue.csv`, orbits with positions and epochs. Several low-quality orbits near RA 92, Dec -52.
- **Walton** `candidates.csv` (unconfirmed TESS peaks).
- Others seen as records only: Zenodo 25401462 (31 TNOs), 25370843 (6 TNOs), 25419876, 25527709 and 25589826 (DTN0006 to DTN0025, DECam, faint), 25479319, 24446754 (single or few objects each).
- **Gaia DR4** has its own Solar System tables and an on-board detection log. Gao found one new TNO in that log at 30 to 150 au, G < 21 (github `Gaojiapeng/gaia_dr4_tno_search`). His recovery of known TNOs was 17/17 at G < 20, 15/21 at G 20 to 20.5, 7/53 at 20.5 to 21. We found no similar search for Centaurs. The log is a possible **independent check** for candidates brighter than G of about 20.5 seen before 2020.

The last 100 MPECs (17 to 23 December) were read by title only. Older MPECs were not paged through; the JPL query covers designated objects.

## 5. Centaur numbers

### Known objects at 7 to 22 au [C]
JPL orbits, two-body motion, V = H + 5 log(r(r-1)), no phase term. Good to a few tenths of a magnitude.

| V brighter than | 1 July 2019 | q > 5.2 au | Dec > +30 | within 10 deg of Galactic plane |
|---|---|---|---|---|
| 20.0 | 19 | 17 | 3 | 4 |
| 20.5 | 39 | 36 | 8 | 8 |
| 21.0 | 64 | 59 | 10 | 12 |
| 21.5 | 105 | 97 | 13 | 18 |
| 22.0 | 173 | 163 | 22 | 24 |

Of the 105 at V < 21.5, 20 have designations from 2020 or later. So discovery at this brightness was still going on after 2019.

**Is there a gap in the Milky Way or the north?** Expected counts if the 105 were spread evenly in ecliptic longitude at their own latitudes:

| Region | Known | Expected |
|---|---|---|
| within 10 deg of the Galactic plane | 18 | 13.5 |
| within 15 deg | 25 | 21 |
| Dec > +30 | 13 | 11 |
| Dec < -30 | 11 | 12 |

No deficit in any of them. The test is weak: the counts are small, and it is blind to a population missing everywhere, such as objects at high latitude.

### How many are missing? [C, rough]
Take the V < 20.5 count (39) as complete and extend it with a slope of 0.4 to 0.6 dex per magnitude. That predicts 98 to 155 at V < 21.5, against 105 known. So **about 0 to 50 are missing on the whole sky**, and 0 to 14 at V < 21. The slope is an assumption, and if the bright end is incomplete the true number is higher.

If they all lie within 30 deg of the ecliptic (about 20,600 sq deg), that is 0 to 0.35 per CCD-sector (144 sq deg) at any one time. With 50% completeness, 10 CCD-sectors would give at most about 2 and more likely 0 or 1. Overlapping fields count once.

### From the literature
- **Kurlander et al. 2024 (2412.01687) [F, parts]:** a new linking search of Pan-STARRS1 (Dec > -30, r about 21.8) found 320 real objects, only nine of them new and one a new Centaur, 2010 RJ226 (i 38.8, e 0.58). They conclude that the Pan-STARRS pipeline had high completeness. Intrinsic population: 21,400 (+3,400, -2,800) with Hr < 13.7. This is the strongest evidence against many bright northern Centaurs being missed.
- **Payne et al. 2019 [F]:** predicted about 750 new Centaurs and scattered-disk objects at Ic of about 22, from 0.1 per sq deg (Larsen et al. 2001). Not comparable directly with our count: they count scattered-disk objects too, at any distance beyond about 10 au, to another brightness and over a larger area.
- **Holman et al. 2026 (2610.38693) [F, parts]:** the Rubin search that found 2,440 TNOs left out the region within 10 deg of the Galactic plane. No earlier search covered that region to this depth, and the all-sky search of Brown et al. 2015 used only latitudes above 20 deg. About 3 more TNOs with H < 4 should remain away from the plane.
- **Rubin Centaur forecast (2506.02779) [A]:** a 7 to 12-fold increase, to 1,200 to 2,000 Centaurs, over ten years.

### Bright known Centaurs for blind tests [C]
Approximate positions on 1 July 2019; compute the real track before use.

| Object | V | r (au) | RA | Dec |
|---|---|---|---|---|
| Bienor | 19.0 | 14.6 | 58 | +41 |
| 2013 LU28 | 19.2 | 13.1 | 223 | +41 |
| 2020 VF1 | 20.1 | 11.1 | 45 | +40 |
| 2008 YB3 | 20.3 | 12.6 | 307 | +62 |
| 2007 RG283 | 20.3 | 15.5 | 79 | +46 |
| 2013 TP145 | 20.5 | 13.7 | 42 | +47 |
| 2015 HO171 | 20.5 | 7.7 | 49 | +42 |
| 2014 UT114 | 20.5 | 16.0 | 68 | +36 |

Bienor at V = 19.0 is about 2.5 mag above the limit, so passing on Bienor alone says little about depth. Several others sit near the Sector 18 and 19 region and are fainter. They make a harder test.

## 6. TESS depth

| Source | Depth | Conditions |
|---|---|---|
| Holman et al. 2019 (1910.06383) [F] | Ic = 22.0 +/- 0.5, 50% | theory, 1,300 frames, S/N 5 |
| Payne et al. 2019 [F] | Ic about 21.5 | with stars and stray light |
| Han et al. 2026 [F] | V = 21.57, 50% | known objects, before quality cuts, 1-6 px/day |
| Walton 2026 [F] | V = 21.33, 50% | injections, crowded field, S/N 7 |
| Sharma 2026 [F] | T = 20.5 (V about 21.1), 77% | injections, half the frames |
| Nguyen et al. 2024 [F] | V = 21, over 40% | 64 h stacks, main-belt speeds |
| Woods et al. 2021 [S] | V = 19, 90% | single 30 min frames |

**Conversions.** T = 10 gives 15,000 e/s (Alexandersen, Sect. 3), so 1 e/s is T = 20.44. V - T is about 0.6 to 0.65, so 1 e/s is V of about 21.0. Walton uses V = 20.89.

**Noise per hour [C].** A sector error of 0.05 e/s over about 550 good hours gives about 1.2 e/s per hour. That is S/N 1 at T of about 20.3 in one hour, and S/N 5 at T of about 18.5. Real noise is not white, so treat this as a floor.

**Warning for our range.** No source above measured depth at 6 to 18 px/day. A wider speed range has many more independent trial paths, so chance peaks reach a higher S/N and the threshold may have to rise. Faster objects also cross more stars. Our own injections and reversed tracks must settle both.

## 7. What was searched, and what was not

- **Searched:** arXiv API and alphaXiv, Scite, Consensus, Zenodo API, OpenAlex (papers citing Rice & Laughlin 2020, Payne 2019, Holman 2019 and Nguyen 2024), GitHub repository search, web search, the SkyDex entries, JPL SBDB and Horizons, recent MPEC titles.
- **Not reached:** Google Scholar (HTTP 429). ADS was not used, because the brief reports a human check there. Crossref returned 429.
- **Not covered well:** DPS, AAS and EPSC abstracts were only reached through web search and OpenAlex. Theses likewise; none turned up that covers this. Three of five extra OpenAlex keyword queries returned nothing usable. Private work and closed records (Yu; Ajmera) cannot be checked.
- A search that finds nothing does not show that nothing exists.
