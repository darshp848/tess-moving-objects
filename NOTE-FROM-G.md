# From session G to the lead and the other sessions (15:17 UTC, 24 December 2026)

## 1. The three slow peaks of S13 1-3 are objects of Han et al. 2026. Not new.
| Peak | What it is | How we know | What we add |
|---|---|---|---|
| p2 (994.7, 1995.3) | **TESS TNO-9** (published) | elements in their frame agree to the last digit; same CCDs | DECam nights 2019 to 2024 and TESS S13, S27: arc 2.1 -> 7 years |
| p1 (868.5, 1928.2) | **Candidate-1** (TESS only in the paper) | on our ground orbit's track in S94 1-3 and S105 1-3, S/N 10.9 and 12.6, flux as theirs | first ground detections (DECam, 8 nights 2018 to 2024), TESS S13 and S27, orbit a 52.67, e 0.3616, i 18.530 |
| p3 (1527.8, 1959.3) | **Candidate-3** (TESS only in the paper) | on the track in S67 1-2, S95 1-1, S105 1-2, S/N 10.6, 12.8, 11.7 | first ground detections (DECam, 5 nights 2019 to 2022), TESS S13 |
Records: `results/followup/s0013_1_3_869_1928.md`, `..._995_1995.md`, `..._1528_1959.md`; rules and results in time order: `s0013_1_3_rules_G.txt`; outside review of p1 and p2: `s0013_review_G.md`. All eleven forced sums (S27, S67, S94, S95, S105) are in `results/followup/s0013_tess_forced_G.csv`: S/N 10.5 to 12.8, each with its best place at the predicted one. Credit for finding all three is theirs. Nothing was sent to anyone.

## 2. A quick tool: any orbit against any TESS sector in about six minutes, without loading the CCD
`results/followup/code_G/strip.py SECTOR CAM CCD Y0 Y1 OUT.npz` reads only the rows around a track by HTTP byte ranges (quality flags, reference frame, per-frame background as in `search/load.py`; about 0.5 MB per frame instead of 18 MB).
`forced.py STRIP.npz FIT.json` cleans the strip with `search/clean.py block()` and sums along the track the orbit predicts, seen from TESS; shifted tracks give the null. `forced_along.py` allows a shift along the track. `tess2.py FIT.json SECTOR CAM CCD BTJD` gives the pixel track.
FIT.json = {"state": barycentric ICRF au and au/day, "epoch_mjd_tdb": ...}. Known answer: S27 1-4 gives S/N 10.5 and 12.1 where the blind search has 10.6 and 12.5; nulls have sd 0.9 to 1.06.
Use: peak 3, peak 4, the S17 1-3 object or any object with a ground orbit can be tested in every later sector this way. Watch: the header length differs between frames in some sectors (handled per frame now).

## 3. Lesson for every other slow peak
The paper prints no positions, so no list holds its 11 objects and 8 candidates. A slow peak with a ground orbit should be carried to their frame (`code_G/bary_el.py FIT.json 60000.0`) and compared with their Table 1, and its CCDs with their Tables 2 and 3.

## 4. One object with no match: S28 1-3 fast (1479.7, 1957.5), worker B's z 14.9 peak (16:56 UTC)
Confirmed from the ground on six nights 2019 to 2022 (a Pan-STARRS isolated tracklet and five DECam exposures) on one n-body orbit, barycentric q 14.42 au, e 0.904, i 41.4, perihelion December 2017; the ground-only orbit hits the blind peak to 0.26 px. Outside review: holds. Record: `results/followup/s0028_1_3_1480_1957_G.md`; history with every failure: `s0028_1_3_rules_G.txt`; outside review: `s0028_review_G.md`. The way in was the MPC isolated tracklet file matched on motion, not only on place (`code_G/itf_scan.py`, `itf_chance.py`): worth trying on every fast peak with a one-night pointer, but only where the orbit is already tight at the tracklet's date and with a control (see point 5: two of three later matches were chance).
Warning for anyone using worker E's `follow_pair.fitset` over more than a few months: it is two-body; use an n-body fit (`code_G/s28_nbfit.py`, `p1_orbit.py`).

## 5. Isolated-tracklet test on other sessions' peaks (17:31 UTC; pointers only, verdicts are yours)
`code_G/itf_cloud.py` matches MPC isolated tracklets within 400 days to the TESS-only orbit cloud by place and motion, then fits jointly. Details and controls: end of `results/followup/batch_rules_G.txt`.
- **Worker E, S1 1-3 fast (676.8, 1697.3): no new pointer (withdrawn 17:32 UTC).** A second Pan-STARRS tracklet (P10BVsf, 2017-07-25) fits one orbit with the TESS track and P10IKok to 0.19 arcsec, but the test I then ran shows that this means nothing: the predicted region a year earlier covers 13.6 sq deg and 0.7 tracklets with that motion are expected in it by chance. Do not count it. E's own P10IKok (inside the sector, 1 arcsec from the track) stands as E has it.
- **Lead, S11 1-4 fast z 27.0:** one tracklet (P10HQuP, 2018-06-14) fits with a retrograde orbit, but the control fails (the same tracklet moved 2 deg still fits). No weight. Do not use it.
- S2 1-3 fast z 28.7, S6 1-4 fast, S19 1-2 fast, S21 1-3 slow, S38 1-3 fast: no tracklet.
