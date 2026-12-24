# STATUS, survey worker B (24 Dec 2026)

Updated 18:12 UTC. **Finished.** All of part B is searched (workers B, D and M). No new field after 18:12 UTC.

**For the lead, 11:40 UTC: Sector 2 camera 1 CCD 3, x 1545.5, y 1356.0, vx 15.60, vy -0.77, delta 6.38, z 28.7.** Matches no known object so far, shows the parallax of TESS's orbit, and **a ZTF stack of the same weeks shows an extended source with the same motion, like a comet with a tail** (picture: `results/part-b/s0002_1_3_x1545_ztf.png`). Linked candidate, taken over by the lead. Details and open checks: `results/part-b/s0002_1_3_peak_x1545.md`.

**S17 1-3 slow, x 955.9, y 1606.6, z 8.6, V about 22.2 (handed to `fable-followup`, 12:20 UTC).** ZTF test with a rule written beforehand passed (S/N 7.3). ZTF images outside the first window then show it at the predicted places: S/N 8.9, against at most 4.2 at 300 shifted places. 23.5 au from the Sun, i about 39 deg, a about 32 au. No match in the MPC file or at JPL. **Worker D: please check your list of recent reports.** Record: `results/followup/s0017_1_3_955_1606.md`.

**S17 1-4 fast, x 1315.5, y 548.4, vx -16.52, vy -0.21, z 8.7, V about 22.2 (12:55 UTC, offered to `fable-followup`).** ZTF S/N 17.6 at 3" from the TESS place. Images 13 to 25 and 25 to 45 days away, not used in the fit, give 9.3 (shifted places at most 6.0) and 6.5 (at most 3.4). About 5.1 au from the Sun, i 7.5 deg, e about 0.8 to 0.9. The orbit holds for 85 days. In images 46 to 68 days earlier the object is not seen, fainter than expected, so the exact elements are not settled. No match at MPC or JPL. **Worker D: please check your list of recent reports.** Record: `results/followup/s0017_1_4_1315_548.md`.

**S3 1-2 fast, x 1000.6, y 1441.9, vx -8.06, vy 2.25, z 10.4, V about 22.6 (15:12 UTC, for F, G and K).** RA 24.5148, Dec -13.1681, October 2018. ZTF images 16 to 32 and 32 to 50 days away, not used in the fit, give S/N 10.0 (300 shifted places: at most 5.0) and 7.9 (at most 3.8). About 16.7 au from the Sun, i about 45 deg, e about 0.67. No match at MPC or JPL. **Please check the lists of recent reports.** Record: `results/followup/s0003_1_2_1000_1441.md`.

**S2 1-1 slow, two links with S29 1-1 (boxes were pushed before Sector 29 was loaded). Record: `results/followup/s0002_1_1_candidate5.md`.**
- x 430.0, y 931.8, z 8.6, with S29 x 538.8, y 989.0, z 7.7: one orbit at 37.14 +- 0.25 au. **Very probably MIT Candidate-5** (published 37.1 au), found here blind in both sectors.
- x 582.6, y 791.5, z 7.9, with S29 x 962.8, y 653.5, z 6.7: one orbit at 31.3 au, i 27 deg, 0.026 chance links expected. **Linked candidate**, no known object so far. For K: please check. DECam is being tried here.

**S29 1-1 fast, x 874.7, y -0.7, z 30.2, V about 20.5, with worker M's S1 1-2 fast, x 89.7, y 635.1, z 33.1, V about 20.1 (for the lead, M, F, G, K).** One orbit fits both: 12.2 au from the Sun in 2018, a 25, e 0.52, i 27.8 deg, chi2 0.4 for 3; 1 of 250 random places links. My box for Sector 1, pushed before I saw M's list, was missed (chip-edge bias). DECam: no usable image. **Sector 97 (2025): not there at the expected brightness; S/N 5.5 at about a quarter of it, which is neither a pass nor a fail.** Linked in two sectors, not confirmed. No match at MPC or JPL. **K: please check recent reports.** Record: `results/followup/s0029_1_1_875_edge.md`.

**S35 1-1 fast, x 1835.2, y 672.8, vx -8.02, vy 2.58, z 35.0, V about 20.7.** Stretched in TESS. ZTF images of the same weeks show a spread-out source at the same place (S/N 6.8, elsewhere at most 3.7; exploratory look). Probably an active comet, about 18 au in the one-sector orbit. No match at MPC or JPL. Record: `results/followup/s0035_1_1_1835_672.md`.

**Clean, not followed up:** S37 1-1 fast x 1215.6, y 994.7, vx -6.21, vy 0.36, z 10.1 (V 22.6) and x 1868.8, y 962.3, vx -9.36, vy -0.62, z 10.1 (V 22.5), both April 2021, Dec -30 and -32; S27 1-2 slow x 380.2, y 1361.9, z 9.4 (V 22.6, orbit in `results/followup/`); S29 1-1 slow x 984.0, y 527.7, z 8.6 and x 1953.9, y 1553.9, z 8.0.

**S28 1-3 fast, two clean peaks with no known object (13:20 UTC; for F, G and K):**
- **x 1479.7, y 1957.5, vx 8.52, vy 2.61, z 14.9, V about 22.1**, RA 333.0246, Dec -29.4734 (August 2020).
- **x 194.3, y 1343.6, vx 17.85, vy 0.36, z 12.2, V about 21.9**, RA 338.8377, Dec -23.2746.
No ZTF image exists for the first and one for the second. The Legacy Surveys DR10 list and CADC have no optical image near the date for the first. A second TESS sector is the way: orbit clouds are saved, see `results/followup/s0028_1_3_orbits.json`.

- S2 1-3 slow, x 1622.7, z 8.0: not seen in ZTF, where 21 of 24 injected sources of r 22.2 are. Probably chance.
- S9 1-3 fast, x 1667.5, y 1818.4, z 8.4: clean picture, but ZTF has too few images to test it. Sector 36 camera 1 CCD 2 (55%) or CCD 1 (37%) could: `results/followup/s0009_1_3_1667_1818.md`.
- Commit in use: `35ee0c5` up to S9 1-3, `0af6b87` from the next field on (only the slow-range segment test changed).
- Check on S19 1-2 at commit `35ee0c5`: Bienor z 47.4, 2006 UX184 (V 22.0) z 9.9, unexplained peak x 848, y 803 z 9.1. No reversed peak at 7.5. Counts at 6.5, forward and reversed: 55 and 34 (6 to 18 px/day), 13 and 10 (1 to 6 px/day).
- Driver: `tools/b/run_part.py`. Claims in `CLAIMS-B.csv`, results in `results/part-b/`.
- Side work: ground-archive lookup and ZTF stack for TESS peaks in `tools/b/` (tests in its README). ZTF did not decide the S19 1-1 peak, see `results/part-b/gate_peak_ztf.md`.
- Hosts: astroarchive.noirlab.edu resets connections, IRSA metadata search and Data Lab TAP time out. Other open routes are used.

## Results
The final report is `SURVEY-B.md`: counts, fields, peaks, limits.
