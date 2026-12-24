# Batch screen of eight unclaimed z 8 peaks on public DECam source lists (session G)

24 December 2026, 13:47 UTC. Private. Nothing was sent to anyone. Rules: `batch_rules_G.txt` (written before any source list; one dated change after the control failed). Predicted places: `batch_pred_G.txt`.

**What this is:** a quick screen, not a full follow-up. For each peak: orbit cloud from the TESS track, DECam exposures within 40 days of mid-sector (CADC SSOIS), single-night detections in NSC DR2 inside the 95% ellipse on two nights that fit one bound orbit with the TESS track; the same at 40 shifted places as chance rate.

**Control:** 2018 PR175 (V 21.7 to 21.9; S2 1-3, z 11.0), same code. First run: not found, because the cut on NSC widths removed its real detections (their NSC widths are 1.1 to 4.1 arcsec). After the dated change (no width cut): found, all six nights with NSC detections link (15 pairs); shifted clouds give some pair in 17%. Its true place lay inside every ellipse (chi2 0.0 to 1.4). Second control 2012 RQ22: no DECam exposure in the window.

| Peak | DECam exposures in +-40 d | Result | What it says |
|---|---|---|---|
| b1 S7 1-4 fast (301.0, 25.1) z 8.1 | 5 on 4 nights; 4 in NSC DR2 (g 23.7, r 23.1 on 2018-12-13; z 22.2 and 22.4 on 12-29 and 12-30) | no pair; no single detection at all inside the ellipse on the two z nights; shifted clouds: a pair in 17% | **Counts against it**: two nights deep enough at 21 and 22 days before mid-sector show nothing in the 95% region. Not final: for one control (2022 OU15) the cloud was off by 2 to 3 sigma at 25 to 28 days |
| b2 S7 1-4 fast (1659.2, 1290.0) z 8.0 | 4 VR exposures of 480 to 650 s, 2019-01-11 and 01-12, ellipse 7 arcsec | not in NSC DR2, not in the Legacy viewer | **Not tested.** These four images would decide it (V 22 against a depth near 24.5). See `WANTED-G.md` |
| b3 S7 1-3 fast (1868.2, 338.2) z 8.1 | 6 on 4 nights; 5 in NSC DR2 (r 23.2 to 23.3, g 23.7 to 23.8, z 22.4; 2018-12-12, 13, 15) | no pair on three deep nights; shifted clouds: a pair in 25%. 2019-01-28 i (ellipse 6 arcsec, viewer pixels): no source passes, but a saturated star lies inside the ellipse | **Counts against it**, weakly: the ellipses 36 to 39 days out are 230 x 50 arcsec (1 sigma), and the tight image is spoiled |
| b4 S8 1-4 fast (1531.8, 1059.8) z 8.1 | none | | Not tested |
| b5 S8 1-4 fast (424.4, 186.5) z 8.0 | 2 VR exposures of 390 and 445 s, 2019-03-06 and 03-07, ellipse 17 to 19 arcsec | not in NSC DR2, not in the viewer | **Not tested.** See `WANTED-G.md` |
| b6 S1 1-4 fast (1122.7, 1220.9) z 8.1 | 3 r exposures of about 30 s, 2018-07-12 and 07-14 | not in NSC DR2 | Not tested. The cloud gives 5.5 to 5.8 au and i 10.7 deg at 19 px/day: an ordinary Hilda or Trojan orbit is possible |
| b7 S9 1-3 fast (1667.5, 1818.4) z 8.4 | 3 g exposures on one night (2019-02-14, g 23.7 to 23.9) | no pair possible with one night | Says nothing. Worker B has a ZTF test pending |
| b8 S2 1-3 slow (1622.7, 1511.5) z 8.0 | none | | Not tested (worker B's peak) |

All eight stay "peak". None is confirmed, none is firmly dropped. b1 and b3 have the ground evidence against them stated above.

**Read with session R's alert of 13:33 UTC (`ALERT-FABLE.md` on `fable-review`):** forward peaks at 14 px/day or more with z below about 8.5 are often noise lifted by a crossing main-belt asteroid, and the reversed counts do not measure that. b2 (15.8 px/day), b3 (14.9), b4 (15.9) and b6 (19.0), all z 8.0 to 8.1, are in that class. So the prior that they are real is low, and the missing counterparts of b3 fit that. b1 (9.9 px/day), b5 (11.6), b7 (9.3) and b8 (slow) are outside it.

## SkyDex and GCT orbits for all strong peaks
`skydex_check_G.csv`: 177 forward peaks with z >= 7.5 from all survey branches against 1,551 distinct orbits in the SkyDex repository (clone of 12:54 UTC), place along the orbit left free (`code_G/gct_match.py`, `peaks_vs_skydex.py`). The method finds GCT0088 for the S30 1-3 fast peak (66 and 71 arcsec at both ends of the track; worker C found the same at 13:08) and GCT0204 for S3 1-3 slow. Of the 47 peaks with no match from worker D's tool, none has a SkyDex orbit within 60 and 120 arcsec at the two ends of its track. Loose tolerance: places are compared from Earth's centre and the catalogue gives neither epoch nor centre.

## Not checked
Pixels for b1 (its place is outside the Legacy viewer); the VR images; ZTF for the northern ones (b1 to b5 are at Dec +4 to +15: the field owners' ZTF stacks apply); known-object lists beyond worker D's tool and SkyDex.
