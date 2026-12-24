# Peak 2 (S19 camera 1 CCD 2, x 848, y 803): independent review (session R, subagent)

24 December 2026, 14:24 to 16:15 UTC. Private. Nothing was sent or submitted to anyone; no account or login.
Own code, copied from `review/peak4/` (not edited there). Rules with times: `rules.txt`. Downloads: `/home/user/work-r/peak2/`.

## Answer first

I tried to break it and could not. The object is real, it is on the claimed orbit, and other observers have single-image positions of it.

- **Own ZTF stack, frozen orbit, nothing fitted.** An orbit that I fitted to ZTF images before 1 July 2023 only (no TESS term, no prior) predicts the later images (2023-24 to 2026-27): **S/N 18.4 at the exact place** in 116 images (expected 17.0); 168 shifted tracks reach 2.6, 300 scrambled stacks 2.5. Each of the four held-out seasons passes on its own (13.5, 6.2, 9.1, 6.3).
- A first, shorter fit (images before April 2021 only) predicts 2021-22 and 2022-23 at the exact place (9.8 and 8.9) and then drifts: by 2025-26 the source is 4.4" from the prediction, inside the fit's own error. By the letter of my rule the exact-place test fails for 2025-26 with that short orbit. I report both.
- **Unlinked MPC observations.** My own scan of the Isolated Tracklet File (8.7 million observations): exactly seven lie within 30" of the orbit, all within 1", on two nights from two telescopes (G37 on 2025-12-21, V00 on 2026-01-17). The next nearest is 306" away. Against my frozen orbit they are displaced by +0.6" to +0.9" east and -0.5" to -0.65" north. The ZTF stack of the held-out images has its maximum at +0.75", -0.5". Single-image positions of other telescopes and my ZTF stack agree to about 0.3", on all four of my orbits.
- **Same sky a year apart:** 519 images taken a year before a date, read at the object's place of that date, give S/N +0.3; 543 taken a year after give -1.0. A fixed source of this brightness would give 36 and 37.
- **Pan-STARRS1, 2010 to 2014** (rule first): S/N 5.8 at the exact place of the frozen orbit; controls reach 3.1 there. Pass, by a small margin in the best-offset statistic.
- **TESS geometry** with my own code: the orbits pass 0.5 to 0.8 pixel from the three TESS places. **Asteroid crossings:** dose 0.04, 0.00, 0.02: nothing. **JPL by position:** nothing within 2' on four dates.
- **Other observers have measured this object** (December 2025, January 2026). It must not be called new or ours.
- For an hour I believed the IRSA image service was down. It was my own mistake (the copied downloader read the peak 4 orbit). Found at 15:22, fixed; nothing was made from the wrong requests. It cost an hour. The first run of the tests used the deepest 350 of 1,260 listed images; a repeat with nearly all images gives the same picture with higher S/N (25.8 held out).

Verdict at the end.

## 0. Where the orbits come from

| Orbit | Source | Used for |
|---|---|---|
| Three-sector TESS orbit | `origin/methods:METHODS.md`, entry 13:05 UTC: barycentric state at JD 2458828.38626, printed to 7 digits. Copied to `orbit_tess3.json`. Elements from my code: a 27.62, e 0.358, i 31.51, q 17.73. The posterior itself (`/home/user/runs/p2/joint.pkl`) is not on this machine, so I have one orbit and their printed error sizes, not the cloud | TESS geometry, prediction of the MPC observations |
| ZTF orbit of the methods session | `origin/methods:results/followup/peak2_years.json`, key `all` (454 ZTF images to December 2024). Copied to `orbit_theirs.json`. My elements from the state: a 27.5625, e 0.35682, i 31.5121, node 300.1527, peri 189.975: the same as theirs | centre of cutouts and of my search box; Pan-STARRS; JPL; MPC scan |
| My own ZTF orbits | `orbit_early.json` (174 images before 2021-04-01) and `orbit_fit2.json` (219 images before 2023-07-01). No TESS term | the held-out tests |

The two differ by 7" in 2019 and 11" in 2026 (`tess3_vs_ztf.json`), inside the error sizes the methods session printed for the TESS orbit (5" x 5" in 2019, 37" x 25" in 2025).

## 1 and 2. ZTF: seasons and frozen-orbit prediction (`getlist.py`, `dl.py`, `fit_early.py`, `extract.py`, `analyse.py`)

Rule: `rules.txt`, 14:25 UTC, before any pixel; changes and their reasons are dated there.

**Images.** IRSA lists 1,260 g and r difference images on the track (591 before April 2021, 669 after). Because of my lost hour they were fetched deepest first (a property of the list, not of the pixels) and the tests use what had arrived: 333 cutouts at 15:38, about 400 at 15:42. Same cuts as for peak 4.

**Depth check.** The same code gave S/N 26.0 held out for peak 4 (r 22.25). A catalogued Centaur of like brightness was **not** run through ZTF; there was no time. The expected S/N below comes from the methods session's r 22.09 and my weights, and the measured values match it.

**First fit: images before 2021-04-01 only (174 images, three seasons).** S/N 21.3 (their orbit on the same images: 21.1). Six-number fit, one million random points in a +-6" box, no TESS term. Elements a 27.560, e 0.3567, i 31.512. Then frozen. Held out: 175 images.

| Set | Images | Expected | A (exact place) | Map maximum | Rigid controls: max of 168 | Scrambled: max of 300 | Formal error of the prediction |
|---|---|---|---|---|---|---|---|
| all held out | 175 | 21.3 | 11.6 | 17.2 at +1.50", -1.25" | 2.5 | 2.8 | |
| 2021-22 | 34 | 9.9 | **9.8** | 10.4 at +0.5", -0.5" | 2.9 | 2.2 | 0.6" |
| 2022-23 | 34 | 9.2 | **8.9** | 11.3 at +0.5", -0.75" | 2.4 | 2.6 | 1.6" |
| 2023-24 | 43 | 11.1 | 4.4 | 14.1 at +1.5", -1.25" | 2.2 | 2.8 | 3.0" |
| 2024-25 | 14 | 5.3 | 0.7 | 7.7 at +2.25", -2.0" | 2.0 | 3.8 | 4.8" |
| 2025-26 | 41 | 9.8 | 0.7 | 13.5 at +3.25", -3.0" | 2.5 | 2.1 | 7.2" |

By the rule: the whole held-out set passes (A above every control, maximum within 3 formal sigma). 2021-22 and 2022-23 pass at the exact place. 2023-24 is "no decision" at the exact place. For 2024-25 and 2025-26 the exact place is empty; **by the letter 2025-26 fails the exact-place test** (A below 3 with 9.8 expected). The source is there at full strength (13.5), displaced along one line by less than one formal sigma: an orbit from 174 images over 2.5 years is not good to a PSF five years on. The MPC positions of December 2025 lie +3.3", -3.1" from this orbit: the same place as the ZTF maximum (+3.25", -3.0").

**Second stage, rule written at 15:43 before the new fit: images before 2023-07-01 (219 images, to December 2022).** S/N 24.8; a 27.5614, e 0.3568, i 31.5121, node 300.1527, peri 189.973 (theirs: 27.5625, 0.35682, 31.5121, 300.1527, 189.975). Frozen. Held out: all later images.

| Set | Images | Expected | A (exact place) | Map maximum | Rigid controls: mean, sd, max of 168 | Scrambled: max of 300 |
|---|---|---|---|---|---|---|
| all held out | 116 | 17.0 | **18.4** | 22.5 at +0.75", -0.50" | -0.14, 0.94, 2.6 | 2.5 |
| g | 51 | 8.5 | 9.4 | +0.5", -0.5" | 2.2 | 3.2 |
| r | 65 | 14.7 | 15.8 | +0.75", -0.25" | 2.0 | 2.5 |
| odd / even | 58 / 58 | 12.4 / 11.6 | 13.5 / 12.5 | | 2.3 / 2.5 | 2.7 / 2.8 |
| 2023-24 | 49 | 11.5 | **13.5** | 14.6 at +0.5", -0.25" | 1.8 | 3.1 |
| 2024-25 | 14 | 5.3 | **6.2** | 7.8 at +0.5", -0.5" | 2.0 | 2.6 |
| 2025-26 | 46 | 10.2 | **9.1** | 13.9 at +1.0", -0.25" | 2.3 | 3.1 |
| 2026-27 | 7 | 4.9 | **6.3** | 8.0 at +1.0", -0.25" | 2.4 | 3.4 |

All pass: A at least 5, above every control, maximum within 1.1". None of these seasons was in my fit, and none of my fits has a TESS term. Without the 5% strongest images: 16.5 (17.5 expected). 77 nights; the strongest carries 4.7% of the signal with 3.6% of the weight. 21 field-chip-quadrants; shares of signal follow shares of weight. Highest single image S/N 3.9; 91% of images positive. Brightness in the held-out set: r 22.01 +- 0.07, g about 22.6 (ZTF zero points; the object is nearer than in their mean epoch). Pictures: `maps_T1_heldout_on_early_orbit.png`, `maps_T2_heldout_after_2023_on_fit2_orbit.png`.

**Confirmation run with all images (a repeat after the first results were seen, same rules; `result_full_*.json`).** At 15:44 the archive became fast and nearly all images arrived: 510 usable before April 2021, 731 before July 2023, 496 after April 2021.

| Fit | Fit S/N | Held out | A (exact place) | Expected | Controls max (168 rigid / 300 scrambled) | Seasons at the exact place |
|---|---|---|---|---|---|---|
| before 2023-07-01, 731 images | 36.1 | 282 images, 2023-24 to 2026-27 | **25.8** (maximum 27.5 at +0.5", -0.25") | 21.8 | 2.2 / 2.7 | 16.7, 10.9, 14.4, 7.9 |
| before 2021-04-01, 510 images | 29.8 | 509 images, 2021-22 to 2026-27 | 15.7 (maximum 20.8 at +1.25", -1.0") | 29.0 | 2.6 / 3.0 | 13.9, 11.4, 5.3, 0.2, 1.3, 2.4 |

The picture is the same as in the first run. The orbit fitted to July 2023 holds to 0.6" for three more years. The orbit fitted to March 2021 holds for two seasons and then runs off along one line: the source is found at 17.1 (2023-24, 2.0" away), 11.8 (2024-25, 3.4"), 16.1 (2025-26, 4.9") and 8.3 (2026-27, 6.6"), each time within about one formal sigma of the prediction (2.1", 3.3", 4.9", 6.8"; `prederr_*.json`). So the exact-place test with the short orbit fails from 2024-25 on, and the reason is the orbit's own error, which the fit states. Brightness from the 282 held-out images: r 21.88 +- 0.05, g 22.6 +- 0.1.

**Motion inside a season** (2023-24 on the second orbit, three blocks): S/N 7.7, 7.7, 7.6 at the exact place; centroids +0.09", -0.45"; +0.61", -0.49"; +0.78", -0.26" (each +-0.2"). A drift of 0.6" +- 0.25" along the track in 90 days, while the object moves 47" to 113" a day: the frozen orbit is slowly running off, as its error predicts.

**Same sky a year apart.** (`samesky.py`, `result_same_sky_other_year.json`; orbit: the all-image fit before July 2023.) Each image taken 365.25 days before a date is read at the object's place of that date: 519 images, **S/N +0.30**, controls scatter 1.06; a source fixed on the sky there would give 36.4. One year after: 543 images, **S/N -1.01**; 37.4 would be expected. No season is above 2.2. Pass. About half of the listed year-shifted images had arrived (deepest first).

**What their numbers look like next to mine.** Their "predicted" S/N 13.3 is the best value within 1.5" (`search/followup.py` line 298) on an orbit that carried a TESS prior from later sectors (line 281). My version has neither and is stronger. Their three 32-day windows (5.65 failing, 9.2 and 6.9 passing with controls at 8.2 and 6.9) are weak tests by themselves, as they say; the frozen-orbit test replaces them.

## 3. The TESS link

**Geometry (`t4_tess.py`, `t3_tess_orbit_*.json`).** Public FFI headers (untrimmed WCS with SIP), TESS from Horizons, time = BTJD - BARYCORR (460 to 485 s here), light time once.

| Sector | Their place (x, y) | TESS-only orbit passes at | ZTF orbit passes at | Speed |
|---|---|---|---|---|
| 19 cam 1 CCD 2 | 848.3, 803.2 (at spacecraft BTJD 1828.620) | 0.52 px (at that time: +0.04, -0.52) | 0.66 px (+0.35, -0.62) | 6.9 px/day |
| 59 cam 1 CCD 1 | 621.7, 2007.0 | 0.58 px, BTJD 2923.6 (mid-sector 2924) | 0.78 px | 7.3 |
| 73 cam 1 CCD 4 | 417.7, 1790.3 | 0.49 px, BTJD 3299.4 (mid-sector 3300) | 0.76 px | 7.3 |

Half a pixel to 0.8 pixel (10" to 16") in all three. That is larger than for peak 4 (0.15 to 0.5 px) and always on the same side in y in Sector 19, but within what a z 8 to 9 peak on a quarter-pixel grid allows. The ZTF orbit, which holds no TESS pixel information beyond its starting prior, passes within 0.8 px of all three TESS places. The TESS pixels were not stacked again by me.

**Chance of the S73 link (`results/part-epoch2/chance_peak2_s0073.json`, `search/chance.py`).** 26 forward and 12 reversed peaks of z >= 6.5 on S73 1-4 were each put at random places 150 times (5,700 trials); 1,299 fell in the box, 93 also had the right speed, 26 linked. So one random peak links with probability 26 / 5,700 = 0.0046.
- The file's `expected_linked` 0.087 multiplies this by 19, the mean of the forward and reversed counts (`chance.py` line 29). The search that was run is the forward one, with 26 peaks: 0.12. That is the chance that some unrelated z >= 6.5 peak links. Small mistake, see below.
- For the peak that did link (z 9.0, the only forward one over 7.5 on the CCD) the fair number is nearer 0.005 per such peak.
- Trials for this object: two CCDs were written down before loading (S73 1-4 with 74% of the allowed orbits, S59 1-1 with 58%; `PROTOCOL.md`, 09:45 UTC). `methods/peak2.py` prints places for 8 sectors but only these two were searched. The link itself was found by `linkall fast 7.0` over 9 peak lists, which also gave one reversed link and one other forward link (both with q of 1 to 2 au); the methods session says its own rule "no reversed link" was not met (`METHODS.md`, test 24). So the two-sector link alone was worth about p 0.1 and proved nothing.
- What made it a track: the forced sum in S59 at a place written down first (z 8.3; 0 of 2,000 random places as high, 95% under 3.1). That step is sound as described; I could not redo it. Note that the blind S59 list also held it at z 7.9 (rejected by the cuts for one segment at -4.1).

## 4. Asteroid crossings (`crossing_p2.py`, `t4_crossing.json`)

The dose of `review/reversed/crossing.py`, computed for my own pixel path of the orbit in each sector (z gained is about 1.3 x dose).

| Sector | Catalogued objects on the CCD | Dose within 1.5 px, unmasked objects | Same at tracks shifted +-100, +-200 px | Within 3 px, masked bright ones included |
|---|---|---|---|---|
| 19 1-2 | 2,110 | 0.036 (2018 FE80, V 20.6, 0.04 day) | 0, 0, 0, 0 | 0.076 |
| 59 1-1 | 1,961 | 0.000 | 0, 0, 0, 0 | 6.96: (53233) 1999 CO117, V 16.4, within 3 px for 0.16 day |
| 73 1-4 | 8,911 | 0.020 (2022 OQ36, V 22.2) | 0.29, 0.12, 0.01, 0.03 | 0.04 |

- Unmasked asteroid light adds z 0.05 or less in every sector. The effect that lifts fast-range peaks elsewhere is absent here, as expected at 6.9 px/day.
- One thing to look at: in Sector 59 a V 16.4 asteroid crosses within 3 px of the track for four hours. The cleaning masks such objects (V < 19, faster than 20 px/day). Leftover from a masked object can go either way; the methods session reports one segment at -4.2 on this track and 7 of 8 segments positive. A single four-hour crossing cannot make seven positive segments. Whether the negative segment is this asteroid was not checked (segment times are not stored).
- No catalogued object stays within 10 px of the track in any sector.

## 5. Known objects

- **JPL small-body identification** (`jpl_ident.py`, `jpl_ident.json`), asked 24 December 2026, 14:35 to 14:42 UTC, site I41, box +-2', asteroids and comets, two-pass, at the ZTF orbit's places for 2019-12-11 06:00, 2022-12-10 08:00, 2025-12-21 11:00 and 2026-12-24 06:00 UTC: **nothing in the box** on any date (2,096 to 2,973 first-pass candidates, 0 after the second pass).
- **MPC Isolated Tracklet File**, my own scan (`itf_scan.py`, `itf_scan_orbit_theirs.json`; file Last-Modified 24 December 2026 13:27 UTC): 8,744,974 observations from 2002 on; 96 within half a degree of the track at their own times; **7 within 30"**, at 0.75" to 0.98" (geocentric cut). With the sites' positions (`itf_check.py`):

| Tracklet | Site | UTC | Observed minus ZTF orbit (E, N) | Observed minus TESS-only orbit |
|---|---|---|---|---|
| LA10352 | G37 | 2025-12-21.451, .486, .520 | -0.52", +0.25"; -0.50", +0.28"; -0.51", +0.27" | -4.8", +8.6" |
| C1M26YP | V00 | 2026-01-17.310 to .327 (4) | -0.82" to -0.54", +0.18" to +0.35" | -6.7" to -6.4", +8.7" to +8.8" |

  Against my own frozen orbits (none used these observations or any image after the date given):

| My orbit | G37, 2025-12-21 | V00, 2026-01-17 | Formal error then | ZTF held-out maximum on the same orbit |
|---|---|---|---|---|
| fit before 2023-07-01, 219 images | +0.92" to +0.94", -0.55" to -0.58" | +0.59" to +0.88", -0.48" to -0.65" | 1.2" | +0.75", -0.50" (2025-26: +1.0", -0.25") |
| fit before 2023-07-01, 731 images | +0.62", -0.46" | +0.29", -0.53" | 0.8" | +0.5", -0.25" (2025-26: +0.75", -0.25") |
| fit before 2021-04-01, 174 images | +3.3", -3.1" | +2.9", -3.2" | 7" | 2025-26: +3.25", -3.0" |
| fit before 2021-04-01, 510 images | +4.1", -3.1" | +3.6", -3.1" | 4.9" | 2025-26: +4.0", -2.75" |

  On every one of my orbits the single-image positions of the two other telescopes fall where the ZTF stack of that season has its maximum, to 0.3". That ties the stacked source to a source seen in single images.

  This reproduces the methods session's table (`METHODS.md`, 13:51). The steady offset of 0.6" says the ZTF orbit has drifted by that much a year after its last image; the motion matches. Their magnitudes (G 21.4 to 21.7) are 0.5 mag brighter than the ZTF r 22.09 scaled to the smaller distance would suggest in r (about 21.9); band and method differ, not followed up.
  **What it means:** two nights of real single-image positions by two other telescopes. Somebody observed this object on purpose or by survey and reported it; it has no designation in the files I could read. Who saw it first cannot be said from these files.
- **Elements against published lists** (`LITERATURE.md` on `origin/methods`): a 27.56, e 0.357, i 31.5, q 17.7, node 300.2. None of Han et al.'s eleven TNOs (a 39 to 63) or eight candidates (r 26.6 to 52 au; the nearest in inclination, Candidate-2, i 29.1, is at 30.4 au in Sectors 94 to 105 where peak 2 is at 17 to 18 au). In the list of objects without designation: GCT0163 (a 28.70, e 0.304, i 27.3, q 19.99) has its node at 65 deg against 300: not the same. P9c0002 (a 39.9) no. I did not load the GCT, SkyDex or Giorgi files myself; the methods session reports no match in 3,117 orbits.
- Not searched by me: MPC orbit file by position, SkyBoT, MPEC texts, NEOCP or other MPC pages, embargoed lists.

## 6. Pan-STARRS1 warps, 2010 to 2014 (`ps1_list.py`, `ps1.py`, `ps1_map.py`; `t6_ps1_peak2.json`, `maps_ps1.png`)

Rule T6 in `rules.txt` (14:40 UTC, before any Pan-STARRS pixel; orbit choice fixed at 14:58). Same code as for peak 4, whose depth check stands: (666184) 2009 YS26, r 22.3, S/N 21 in 34 warps.

- Orbit: `orbit_theirs.json`, frozen (my own ZTF fit does not exist). Freedom: one common rigid offset of at most 4".
- The object was at 23 to 25 au then, so about 0.8 mag fainter than in the ZTF years: r about 22.9 expected.
- 85 warps in g, r, i, z hold the place; 49 regions usable; the place itself is usable in **24 warps on 17 nights** (g 4, r 9, i 4, z 7), September 2010 to December 2014.

| | Value |
|---|---|
| S/N at the exact frozen place | **5.8** (weights predict 8.6 for r 22.9; ratio 0.67; peak 4 gave 0.70 and the known object 0.59) |
| Best within 4" | 6.0 at 0.5" west |
| Map maximum within 6" (0.25" grid) | 6.4 at 0.25" west, 0.25" south; beyond 3" the map has scatter 0.94 and highest 2.2 |
| 240 displaced controls, same freedom, statistic named in the rule | median 2.4, 95th percentile 3.5, highest 5.4: none as high |
| 240 displaced controls, exact place | scatter 1.2, highest 3.1 (4.1 in the plain sum): none as high |
| By filter | g 1.7, r 3.8, i 3.7, z 2.0 |
| Single warps | -1.3 to 3.0; no night above 3.6 |

**Pass by the rule** (best >= 5 and above every control), but the margin for the best-offset statistic is small (6.0 against 5.4; in the plain sum 5.9). At the exact place the margin is clear (5.8 against 3.1). Read plainly: a faint source sits within 0.5" of where the ZTF orbit puts the object 4 to 9 years before its first ZTF image, in a second telescope, at the brightness expected. No single night.

## 7. CFHT images of 2008 and 2009: found, not measured (`cadc_search.py`, `cadc_search.json`, `cfht.py`)

A search of CADC by names and times (28,037 CFHT, Subaru and Gemini planes along the track, 2004 to 2026) finds MegaPrime images whose field holds the object's place:

| Night (UT) | Images | Filter, exposure | Place of the object | Distance from field centre |
|---|---|---|---|---|
| 2008-10-26 | 1038341, 1038342, 1038343 | i, 450 s | 14.0906, +41.8401 | 0.54 deg |
| 2009-09-19 | 1118978, 1118979 | g, 450 s | 19.0293, +43.3708 | 0.52 deg |
| 2009-09-20 | 1119092 to 1119094; 1119102 to 1119104 | g; i, 450 s | 18.9941, +43.3712 | 0.50 deg |
| 2009-09-21 | 1119414, 1119451 | g, i, 45 s | 18.954, +43.371 | 0.43 deg (cutout empty) |
| 2025-01-01 | 3102648 | CaHK, 200 s | 96.1865, +38.5671 | 0.16 deg (narrow filter, too shallow) |

At 25 au the object should be g 23.9, i 22.9; a 450 s image reaches about 25.5 and 24.3. So each image should show it at S/N 15 to 20, on three nights, nine years before the first ZTF image. That would give single-image positions of our own.

**I could not measure them.** Rule T7 was written first (15:12). The cutouts came (the place falls on the corner chip, ccd01). But the processed files carry only a linear WCS referred to the mosaic centre, and at that corner it does not match Gaia by any single shift within 22" (52 Gaia stars, 255 bright peaks, no peak in the offset histogram). My star tie failed. With the raw WCS no repeating source of S/N 5 or more lies within 3" of the place; given the WCS, that says nothing either way. I looked at those pixels, so a later test of them is no longer blind for me; someone else should do it with a proper astrometric solution. `cfht.py` is kept as a failed attempt.

## Mistakes found

1. `search/chance.py` line 29 (used for `results/part-epoch2/chance_peak2_s0073.json`): the expected number of chance links is scaled with the mean of the forward and reversed peak counts (19) instead of the forward count (26). 0.087 should be 0.12. It does not change any conclusion.
2. `STATUS.md` line 12 on `origin/lead` (13:22): "one orbit must predict other ZTF seasons" is listed as still to do, and the ZTF evidence is given as two December windows. The methods session had already run the prediction test (13:50, `METHODS.md`) and found the MPC observations (13:51). The status is behind, and it should carry the warning that others have observed the object.
3. `search/followup.py` line 281 (`YearFit.fit`, "TESS prior, widened about three times") with `methods/peak2_years.py` lines 26-27: the "predicted" ZTF images (after February 2021) come from a fit whose prior is the joint posterior of Sectors 19, 59 (December 2022) and 73 (December 2023). The prediction is partly an interpolation. And `followup.py` line 298: the reported 13.3 is the best value within 1.5", not the value at the predicted place. My test without either passes, so the conclusion stands.
4. `METHODS.md`, 13:50: "By the rule used for peak 4 this is confirmed from the ground" rests on stacks only. By the repository's rule that word needs two nights that passed a rule written first. The MPC observations (two nights, two telescopes) are what can carry it; see the verdict.
5. Mine: `review/peak2/dl.py` line 9 still read the peak 4 orbit by an absolute path, so every cutout was asked for at a place outside the image; I took the server's refusals for an outage and wrote that in `rules.txt` (14:38, 14:53). Found 15:22, corrected there, files deleted, nothing used. The copied Pan-STARRS code keeps the file tag "peak4" in `/home/user/work-r/peak2/`; the result files here are renamed.

## What was not checked

- ZTF: no catalogued object of like brightness was run through the ZTF code (peak 4 stands in); per-night sums were not made (no night can reach 5 at this brightness); half of the year-shifted images; i band; the December 2019 window on its own.
- TESS pixels: no cube on the machine. z 9.1, 9.0 and 8.3 are not reproduced, only the geometry. The S59 forced test was not redone.
- The posterior of the three-sector orbit (one printed orbit only).
- MPC orbit file by position, SkyBoT, MPEC texts, GCT / SkyDex / Giorgi files (methods session's work).
- Whether the G37 and V00 tracklets belong to a known programme; whether newer MPC pages list the object.
- Pan-STARRS: time scale of MJD-OBS, flux scale (all three objects come out at 0.6 to 0.7 of the expected S/N), y band, 61 of 85 warps where the place is masked, off the chip or on a star.
- The segment at -4 in Sector 59 against the crossing of (53233).

## Verdict

In the repository's words: **confirmed from the ground**, with two things that must be said with it.

- Why the word holds: it needs at least two nights that passed a rule written first. There are two nights of **single-image positions**, by two telescopes that are not ours: G37 on 2025-12-21 (three positions) and V00 on 2026-01-17 (four). The methods session found them with its own test (chance 0.0003); my own scan of the file finds the same seven and nothing else within 300". They were in no fit. Against my frozen ZTF orbit (rule at 15:43) they lie 1.0" away where the fit's formal error is 1.2", and at the very place where my held-out ZTF stack has its maximum (0.2" apart). Around them: four held-out ZTF seasons at the exact place on an orbit with no TESS term (13.5, 6.2, 9.1, 6.3), a Pan-STARRS1 stack of 2010 to 2014 at S/N 5.8, and three TESS sectors whose places my geometry reproduces to under a pixel.
- First thing to say with it: **the nights are other people's.** Somebody observed this object and reported it to the MPC. It has no designation in the files read here, but it is not ours to call new. "No designation found; unlinked observations by others exist."
- Second: my weaknesses. I knew the MPC result before I compared it with my orbit, and my rule for that comparison had no number in it. My first, short orbit fails the exact-place test five years out (by its own error). The all-image run is a repeat made after I had seen the first results. The CFHT images of 2009, which could give our own single-image positions, were not measured (see section 7).
- Without the MPC nights the word would be "linked candidate, recovered in stacked images of two telescopes", as for peak 4.

