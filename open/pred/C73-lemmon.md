# C73 (A34) at Mt Lemmon: written before any pixel was opened

Written 2026-12-25 02:26 UTC. An extra test of a signal that has already passed (RULES.md, "more looks"): reported pass or miss, and it cannot turn a failure into a success.
Orbit from the six DECam places (30 Jan to 7 Feb 2021) and the TESS track. Places seen from Mt Lemmon; errors are 1 sigma along the long and short axis.

| Night | Images | RA | Dec | Error (arcsec) |
|---|---|---|---|---|
| 2020-10-17 09:56:12 | 4 x 30 s | 68.45372 | -0.50320 | 27.09 x 16.29 |
| 2020-11-17 09:07:25 | 4 x 30 s | 66.22361 | -1.72816 | 15.43 x 12.48 |
| 2020-11-25 04:05:11 | 4 x 30 s | 65.42800 | -1.85263 | 12.32 x 11.1 |
| 2020-12-06 08:28:20 | 4 x 30 s | 64.26912 | -1.86142 | 8.99 x 8.23 |
| 2020-12-20 04:53:02 | 4 x 30 s | 62.97773 | -1.58279 | 6.09 x 4.39 |
| 2021-01-12 04:58:58 | 4 x 30 s | 61.69507 | -0.47325 | 1.8 x 0.89 |
| 2021-02-07 02:59:03 | 4 x 30 s | 62.07652 | 1.44733 | 0.12 x 0.12 |

Rule. (1) 7 Feb 2021: flux of the summed night at the predicted place itself (error 0.12 arcsec), no search; pass = S/N 3 or more, with the light of other nights taken away and at most 1 in 100 of 1000 empty places as high. (2) 12 Jan 2021: highest peak of the sum inside the 3-sigma region; pass = no more than 1 in 100 of 1000 empty regions of the same size reach it, and the place fits one orbit with all others. (3) Earlier nights only with the orbit made better by a pass on 12 Jan, nearest night next; else not used. The expected S/N comes from the DECam brightness and the depth of the night; if it is under 3 the night decides nothing.

## Result (02:36 UTC): no pass
| Night | Expected S/N (star of G 22.6) | Found | Empty places as high | Verdict |
|---|---|---|---|---|
| 7 Feb 2021 | 3.3 | 2.3 at the place itself (3.0 at the best point within 0.5 arcsec) | 8 of 1000 | **miss**: the rule asked 3 |
| 12 Jan 2021 | 2.0 | best peak in the region 4.0 | 120 of 1000 | decides nothing: too shallow |

The light on 7 February is 0.40 +- 0.17 where a star of G 22.6 gives 0.58: in line with the object, and also, at 2.3 sigma, not proof of it. Steady light of S/N 4.5 lies at the same place on other nights and was taken away. Earlier nights were not opened, as the rule says. C73 therefore still rests on its three DECam nights. The first run of 12 January ended without a message (probably memory) and was repeated in smaller pieces with the same settings.
