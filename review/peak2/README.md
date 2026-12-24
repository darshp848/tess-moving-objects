# Peak 2 (S19 camera 1 CCD 2, x 848, y 803): independent review (session R, subagent)

24 December 2026, 14:24 to about 16:30 UTC. Private. Nothing was sent or submitted to anyone; no account or login.
Own code, copied from `review/peak4/` (not edited there). Rules with times: `rules.txt`. Downloads: `/home/user/work-r/peak2/`.

## Answer first

- **My own ZTF stack could not be made.** From about 14:30 UTC the IRSA image service (`irsa.ipac.caltech.edu/ibe/data`) answered every cutout request with a timeout or a reset; the search service still worked. I have the image list (1,260 g and r images on the track, 2,417 for the same sky a year apart) and not one cutout. So test 1 and test 2 of the task (seasons one by one, frozen-orbit prediction, same sky a year apart, depth check on a known object in ZTF) are **not done**. ZTF_STATUS_LINE
- What I could test without ZTF pixels all supports the object:
  - **Unlinked MPC observations.** My own scan of the Isolated Tracklet File (fetched 14:27 UTC, 8.7 million observations from 2002 on): exactly seven observations lie within 30" of the methods session's ZTF orbit, all within 1.0", on two nights from two telescopes (G37 on 2025-12-21, V00 on 2026-01-17). The next nearest is 306" away. Chance of one within 3": 0.0003. These are single-image positions a year after the last image used in that orbit.
  - **The TESS-only orbit predicts them too.** The three-sector TESS orbit (no ground data, last sector December 2023) puts the object 10" from the G37 and V00 positions two years later.
  - **Pan-STARRS1, 2010 to 2014** (rule written first): S/N 5.8 at the exact place of the frozen ZTF orbit, 6.0 within the allowed 4"; 240 displaced controls with the same freedom reach 5.4. Pass, by a small margin.
  - **TESS geometry** with my own code: the orbits pass 0.5 to 0.8 pixel from the three TESS places.
  - **Asteroid crossings:** dose 0.04, 0.00 and 0.02 in the three sectors: nothing.
  - **JPL by position:** nothing within 2' on four dates.
- **Other observers have measured this object** (December 2025, January 2026). It must not be called new or ours.

Verdict at the end.

## 0. Where the orbits come from

| Orbit | Source | Used for |
|---|---|---|
| Three-sector TESS orbit | `origin/methods:METHODS.md`, entry 13:05 UTC: barycentric state at JD 2458828.38626, printed to 7 digits. Copied to `orbit_tess3.json`. Elements from my code: a 27.62, e 0.358, i 31.51, q 17.73. The posterior itself (`/home/user/runs/p2/joint.pkl`) is not on this machine, so I have one orbit and their printed error sizes, not the cloud | TESS geometry, prediction of the MPC observations |
| ZTF orbit of the methods session | `origin/methods:results/followup/peak2_years.json`, key `all` (454 ZTF images to December 2024). Copied to `orbit_theirs.json`. My elements from the state: a 27.5625, e 0.35682, i 31.5121, node 300.1527, peri 189.975: the same as theirs | everything else |

The two differ by 7" in 2019 and 11" in 2026 (`tess3_vs_ztf.json`), inside the error sizes the methods session printed for the TESS orbit (5" x 5" in 2019, 37" x 25" in 2025).

## 1 and 2. ZTF seasons and frozen-orbit prediction: not done

- Rule: `rules.txt`, 14:25 UTC, before any pixel (early-only fit before 2021-04-01, frozen; each later season alone; 200+ shifted tracks; same sky a year apart).
- List (`getlist.py`): 591 images before 2021-04-01 and 669 after; 1,243 and 1,174 for the same sky one year earlier and later.
- Cutouts: none. 14:30 to 14:52: resets after 12.5 s and read timeouts on every request, also for whole files and PSF files. Two single requests came back at 14:36 and never again. A watcher (`/home/user/work-r/peak2/watch.sh`) tried every 90 s. ZTF_WATCH_LINE
- My first downloader wrote "no difference image" for requests that had only timed out. I found that at 14:52, deleted those files and changed the code (`dl.py`: a timeout is no longer recorded as a missing image). No result was made from them.
- **So the ZTF evidence for peak 2 is what the methods session reports, unchecked by me:** one orbit, 271 images fitted (S/N 25.9), 183 later images predicted at S/N 13.3 with 200 shifted places at most 3.5 (p 0.005); and the three 32-day windows (5.65 fails at p 0.012; 9.2 and 6.9 pass at 0.006 with controls at 8.2 and 6.9).
- What I can say from reading their code (`methods/peak2_years.py`, `search/followup.py`): the fit starts from the joint posterior of all three TESS sectors, as for peak 4. Sectors 59 and 73 are from December 2022 and December 2023, after the split day 426 (February 2021). So the "predicted" images were predicted by an orbit that had a TESS prior from later years. For peak 4 I showed that this did not matter (my fit without TESS passed more strongly). For peak 2 I could not show it.
- Expected S/N, had the images come: with r 22.09 and the depth of the peak 4 fields, about the same as peak 4 (r 22.25): roughly 20 to 25 for 550 held-out images, 8 to 14 per season. Peak 4 is my depth check for the code (S/N 26.0 held out); a catalogued Centaur was not run.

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

## Mistakes found

1. `search/chance.py` line 29 (used for `results/part-epoch2/chance_peak2_s0073.json`): the expected number of chance links is scaled with the mean of the forward and reversed peak counts (19) instead of the forward count (26). 0.087 should be 0.12. It does not change any conclusion.
2. `STATUS.md` line 12 on `origin/lead` (13:22): "one orbit must predict other ZTF seasons" is listed as still to do, and the ZTF evidence is given as two December windows. The methods session had already run the prediction test (13:50, `METHODS.md`) and found the MPC observations (13:51). The status is behind, and it should carry the warning that others have observed the object.
3. `methods/peak2_years.py` (lines 27-30) with `search/followup.py` `ztf_years_test`: the "predicted" ZTF images (after February 2021) come from a fit whose start and prior are the joint posterior of Sectors 19, 73 (December 2023) and 59 (December 2022). Same flaw as for peak 4 (`zorb.py` lines 8-10): the prediction is partly an interpolation. Not shown to matter, and for peak 2 I could not test it.
4. `METHODS.md`, 13:50: "By the rule used for peak 4 this is confirmed from the ground" rests on stacks only. By the repository's rule that word needs two nights that passed a rule written first. The MPC observations (two nights, two telescopes) are what can carry it; see the verdict.
5. Mine: `dl.py` recorded timeouts as "no difference image" (found 14:52, fixed, files deleted). The copied Pan-STARRS code keeps the file tag "peak4" in `/home/user/work-r/peak2/`; the result files here are renamed.

## What was not checked

- **All ZTF pixels** (tests 1 and 2 of the task): seasons, frozen-orbit prediction, same sky a year apart, per-night sums, depth check on a catalogued object. Reason: the IRSA image service did not answer.
- TESS pixels: no cube on the machine. z 9.1, 9.0 and 8.3 are not reproduced, only the geometry. The S59 forced test was not redone.
- The posterior of the three-sector orbit (one printed orbit only).
- MPC orbit file by position, SkyBoT, MPEC texts, GCT / SkyDex / Giorgi files (methods session's work).
- Whether the G37 and V00 tracklets belong to a known programme; whether newer MPC pages list the object.
- Pan-STARRS: time scale of MJD-OBS, flux scale (all three objects come out at 0.6 to 0.7 of the expected S/N), y band, 61 of 85 warps where the place is masked, off the chip or on a star.
- The segment at -4 in Sector 59 against the crossing of (53233).

VERDICT_SECTION
