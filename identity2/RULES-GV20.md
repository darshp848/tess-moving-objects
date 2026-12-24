# L10 = 2026 GV20 in ZTF: rule, before any image list or pixel

Written 16:32 UTC, 24 December 2026. Part 1 found that the link L10 (S7 1-3 slow (1811, 807) with S34 1-4 slow (121, 762), both z under 7.5) and 2026 GV20 (Rubin, 8 positions in 7 days of April 2026) fit one orbit. The arc is short and the TESS peaks are weak, so the match is tested where neither data set has been: ZTF around both sectors. Orbit cloud: the joint fit.
```
2026 GV20 chi2 11.7 True {'a': 47.453, 'e': 0.328, 'i': 10.484, 'node': 196.515, 'q': 31.889, 'r': 31.935}
  JD 2458458.9 RA 122.3284 Dec +9.5069 1 sigma 3.9 x 3.2"
  JD 2458503.9 RA 121.3283 Dec +9.6263 1 sigma 4.0 x 3.2"
  JD 2458548.9 RA 120.3342 Dec +9.9405 1 sigma 5.0 x 3.1"
  JD 2459196.4 RA 126.8993 Dec +8.6906 1 sigma 4.8 x 2.4"
  JD 2459241.4 RA 125.8833 Dec +8.8587 1 sigma 4.0 x 2.3"
  JD 2459286.4 RA 124.9256 Dec +9.2056 1 sigma 4.0 x 2.3"
```
Same images, cuts, code and pass lines as `RULES-A13.md`: difference images in g, r, i within 45 days of each mid-sector. The season with more images after the cuts is fitted first (pass: S/N 7 or more, fewer than 10 of 2,000 shifted searches as good), the orbit frozen, the other season predicted (S/N 5 or more, fewer than 10 of 2,000). Rubin gives r 22.55 in April 2026; near opposition about 22.4. If the expected S/N at r 22.5 in a season is under 5, a miss there is "no decision".
Both pass: the match is "confirmed in ZTF sums". One pass: "supported". A miss in a season with expected S/N of 8 or more at r 22.5: the match is withdrawn to "not decided".

## Result, 16:39 UTC (`results/GV20_test_21.json`)
- Season around S34 (121 images) fitted first: S/N 14.4, 0 of 2,000 shifted searches as good (best 5.8): passes. r 22.24, g 22.86.
- Season around S7 (34 images), predicted with the frozen orbit: S/N 7.6, 1 of 2,000 as good (best 8.2): passes.
- **Both pass: the match L10 = 2026 GV20 is confirmed in ZTF sums.** a 47.44, e 0.328, i 10.49, q 31.89 au. The MPC orbit from 7 days (a 39.2, e 0.10, i 16.4) is far off, which is why forward checks missed it by 5 deg.
