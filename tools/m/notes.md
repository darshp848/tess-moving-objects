- Pipeline commit: `0af6b87` in its own worktree, nothing in `search/` changed. Fields: part B, from the middle of the free ones outwards (`tools/m/order.json`, written before any field was loaded). Free fields that the linking desk names go first, also when they are in part C.
- **Known-object check on Sector 19 camera 1 CCD 2 passed (12:55 UTC).** All counts, depths and all 113 passing peaks of z 6.5 and up are the same as in the lead's `results/part-gates/s0019_1_2.json` and `_slow.json`, to the last digit. Bienor z 47.4, 2006 UX184 z 9.9, the unexplained peak at (848, 803) z 9.1, no reversed peak at 7.5.
- Peaks are only listed here. Known-object checks: session K. Follow-up: F, G and the lead.

## Peaks worth a look
| Field | x, y | z | What |
|---|---|---|---|
| **S8 1-1 fast** | 1863.2, 1172.3 | 8.1 | **Unmatched, clean picture**: point-like (0.92), all segments positive, steady growth. 15.4 px/day, V about 22.6. RA 139.1531 Dec -8.8099 at BTJD 1529.709, -11.6 and +4.4 arcsec/h. No catalogued asteroid crosses the path (test of `review/reversed`, 3 px). In reach of ZTF. One sector: a peak, for session G |
| S27 1-4 slow | 819.6, 1979.6 | 12.5 | Inside the box the linking desk wrote before the field was loaded, for S13 1-3 (869, 1928). That object is **probably Candidate-1 of Han et al. 2026** (`NOTE-FOR-G.md` on `fable-followup-2`): not our find. Point-like, steady growth |
| S27 1-4 slow | 740.1, 1969.5 | 10.6 | On the ground orbit of the second S13 1-3 object, says session P. That object **is TNO-9 of Han et al. 2026**: a recovery |
| S27 1-4 fast | 80.4, 1173.7 | 13.7 | **Probably a streak along the detector columns, not an object**: `results/part-b/s0027_1_4_x80_y1174.md` |
| S27 1-4 fast | 262.3, 326.7 | 8.3 | Smeared star residue: drop |
| S27 1-4 fast | 386.0, 51.5 | 7.8 | 15.7 px/day, z below 8.5: the asteroid-crossing warning in `ALERT-FABLE.md` applies |
| S27 1-4 fast | 1897.5, 1285.1 | 7.6 | At the threshold, uneven segments: probably chance |
| S17 1-2 fast | 422.8, 1614.7 | 7.6 | An asteroid trail crosses the path in part 5 and gives most of the S/N; crossing test: 2.8 of the 7.6 from three known asteroids. Drop |

- **S28 1-4 against the boxes of the linking desk (z of 6.5 and up).** S1 1-4 slow (308, 1154) z 8.7, all allowed orbits on this CCD: **nothing in the box**, which counts against that peak. S1 1-4 slow (950, 1504) z 8.9: one peak in the box, (950, 1470), z 6.7, 4.42 px/day (0.2 below the box's speeds); the joint orbit decides. S1 1-4 fast (1123, 1221): two peaks of z 6.8 and 7.2 in a large box, as chance gives.
- S28 1-4: the first try stopped on a dropped connection to JPL Horizons; the second resumed from the saved steps.
