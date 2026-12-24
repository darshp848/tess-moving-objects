# ZTF screen of unresolved single-sector peaks (session F)

State 19:13 UTC, final, 24 December 2026. Rule: `ztf_screen_rules_F.txt` (pushed 15:38:25 UTC, before any image). Code `code_F/fz.py` in screen mode, driver `code_F/screen_drive.py`. Logs and numbers: `s_screen/`.
Method: fit orbits to ZTF difference images within 13 days of the TESS date, then test each later shell of time on its own images at the predicted places against 300 shifted places.

| Peak | ZTF images in the first 13 days, depth (5 sigma, r) | What came out | Verdict by the rule |
|---|---|---|---|
| S34 1-3 slow (1133, 642), z 8.5 | 59, 22.9 | Four later shells and two other seasons pass (S/N 6.1 to 14.0) | seen, confirmed in ZTF; it is **2026 GZ20** (`s0034_1_3_1133_642.md`) |
| S21 1-3 slow (868, 426), z 11.2 | 102, 23.1 | First fit S/N 7.0. Shell 13-25: 11 images, skipped. Shell 25-45: 28 images, S/N 3.1, highest shifted place 4.5, depth 22.5 | not seen; the failed shell is 0.1 mag too shallow to count: **no decision** |
| S6 1-2 slow (1123, 1111), z 8.2 | 15, 21.9 | Shell 25-45: 30 images, S/N 4.0, highest shifted place 4.9, depth 22.2 | not seen; too shallow: **no decision** |
| S4 1-3 slow (1870, 317), z 8.8 | 32, 22.5 | First fit S/N 4.4 (noise level); next shell 3 images | **no decision**: too few images |
| S7 1-3 slow (1666, 1977), z 8.2 | 2, 20.3 | 11 and 14 images in the next shells | **no decision**: too few images |
| S28 1-3 slow (1894, 170), z 10.9 | 3, 20.8 | | **no decision**: too few images |
| S37 1-4 slow (1519, 1331), z 8.4 | 18, 22.0 | IRSA did not answer for the next shell; run stopped by the program | **not run to the end** |
| Control 2021 CK46 (V 22.1, S7 1-4) | 11, 21.6 | 8 and 12 images in the next shells | **could not be run**: too few images |
| S35 1-4 slow (243, 1733), z 7.6 | 72, 22.9 | First fit S/N 3.8 (noise). Shell 13-25: 23 images, S/N 2.8, highest shifted place 5.4, depth 22.6 | **not seen, and deep enough by the rule: counts against the peak** (weak evidence, as the rule says) |
| S37 1-4 slow (1840, 1796), z 7.6 | 13, 21.7 | Shell 13-25: 16 images, S/N 3.6, depth 21.8 | not seen; too shallow: **no decision** |
| S7 1-4 slow (184, 1538), z 7.6 | 6, 21.0 | Shell 13-25: 228 images, S/N 17.7, but shifted places reach 39: a strong fixed residual lies in the area | **no decision** (first fit on 6 images; area spoiled) |
| S3 1-2 fast (1001, 1442), z 10.4 | 25, 21.8 | Shell 13-25: 24 images, S/N 3.6, highest shifted place 4.5, depth 22.6 | not seen; first fit too shallow: **no decision** |
| S6 1-4 fast (960, 1072), z 10.0 | 10, 21.5 | next shell 9 images | **no decision**: too few images |
| S33 1-4 fast (1253, 335), z 9.5 | 62, 22.8 | First fit S/N 5.8; the predicted region for the next shell was too wide for the program (fast peak, wide start errors) | **no decision** |
| S33 1-3 fast (746, 486), z 8.4 | 43, 22.6 | First fit S/N 8.9. Shell 13-25: 17 images, S/N 3.6, highest shifted place 4.5, depth 22.2 | not seen in the test shell; too shallow: **no decision** by this screen. Worker D has since identified the peak as 2026 GW20 with ground support (`s33_1_3_746_486.md` on `survey-d`); the first-fit 8.9 here agrees with a real source but was not a test |
| S30 1-3 fast (565, 1536), z 8.2 | 61, about 22.6 | First fit S/N 5.3 (noise level for the wide fast start). Shell 13-25: 28 images, S/N 3.6, highest shifted place 5.0, depth 21.9 | not seen; too shallow: **no decision** |
| S9 1-3 fast (767, 1801), z 9.1, and (1667, 1818), z 8.4 | 3 and 4, 20.3 and 21.2 | | **no decision**: too few images |
| S36 1-4 fast (792, 792), z 10.9 | 15, 21.8 | IRSA did not answer for the next shell; run stopped by the program | **not run to the end** |

All runs of the list have ended (19:13 UTC).

## What this says
- The screen works where ZTF has about 50 or more images within 13 days of the TESS date: it found the S17 object, the control 2011 LZ28 and 2026 GZ20 there. In January fields at low declination and in southern fields ZTF has too few images near the date, and the screen decides nothing. A deeper start (all images of the season on the TESS orbit cloud at once, as worker E and the lead do) is the better tool there.
- One remark outside the rule, on S21 1-3 (868, 426): the first fit reaches r 23.1 (5 sigma) in 102 images. If the peak were a distant object as bright as its z of 11.2 suggests (about V 21.5), it would stand near S/N 25 to 30 there; the best orbit gives 7.0, and the next usable shell 3.1. The survey's check also lists the bright asteroid (83) Beatrix crossing this track. This counts against the peak, but it is my reading after seeing the numbers, not a test written first.
- The control chosen for the screen could not be run, so in the fields with few images a miss would have meant nothing anyway.
- IRSA answered only part of the requests from 15:39 UTC. One run that used an incomplete list was voided and made again (S34 1-3: 4.84 with the incomplete list, 6.5 with the full one).

## Not checked
The peaks not reached. Any ZTF season of the "no decision" peaks beyond the first weeks. DECam or other archives for these peaks.
