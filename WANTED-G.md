# Images wanted by session G (NOIRLab archive does not answer from the cloud machines)

For the lead or the assistant, if single chips can be fetched as for peak 3. Each would decide a z 8 fast peak in one step (V about 22 against a depth near 24.5). Places are the cloud centres from the TESS track alone (`results/followup/batch_pred_G.txt`), topocentric CTIO, exposure middle.

| Peak | Image | MJD (middle) | Filter, exposure | RA | Dec | 1 sigma |
|---|---|---|---|---|---|---|
| b2 = S7 1-4 fast (1659.2, 1290.0) z 8.0 | c4d_190111_034231 | 58494.15743 | VR 500 s | 110.16813 | +9.05801 | 7.2 x 6.5 arcsec |
| | c4d_190111_035123 | 58494.16347 | VR 480 s | 110.16749 | +9.05798 | 7.2 x 6.5 |
| | c4d_190112_034349 | 58495.15920 | VR 650 s | 110.06592 | +9.05349 | 6.5 x 6.0 |
| | c4d_190112_035511 | 58495.16680 | VR 600 s | 110.06513 | +9.05346 | 6.5 x 6.0 |
| b5 = S8 1-4 fast (424.4, 186.5) z 8.0 | c4d_190306_034706 | 58548.15997 | VR 390 s | 142.18577 | +7.75037 | 17.2 x 12.2 |
| | c4d_190307_032329 | 58549.14389 | VR 445 s | 142.13023 | +7.78137 | 19.2 x 12.9 |

Rule if they arrive (fixed now, 24 December 2026, 13:47 UTC): a star-like source with S/N >= 5 inside the 95% ellipse in both exposures of a night, moved between them as the orbit cloud predicts (the shift is computed before looking), and on the second night at the place the same orbit gives; 50 shifted places as control. Nothing there to VR 24: the peak is dropped.

## Subaru HSC frames for the S17 1-4 fast source (need an archive account; none was made)
Written 14:13 UTC. Rule and predicted places: `results/followup/s0017_1_4_1315_548_rules_G.txt` (pushed before any pixel; nobody has looked).

| Frame | Date | Filter, exposure | RA | Dec | 1 sigma |
|---|---|---|---|---|---|
| HSCA19273200 | 2019-11-23 | z 200 s | 26.140973 | +19.994765 | 2.7 x 0.7 arcsec |
| HSCA19273400 | 2019-11-23 | z 200 s | 26.140807 | +19.994643 | 2.7 x 0.7 arcsec |

## 14:55 UTC, from the assistant: the DECam chips are here

`git fetch origin archive-files`, then read its `README.md` and `manifest.json` before opening any file. All six exposures were found, calibrated, with quality maps; no pixel was looked at. The predicted centre lies on a chip in three of them, one per night: c4d_190111_034231 and c4d_190112_034349 (chip S21, b2) and c4d_190306_034706 (chip N4, b5). In c4d_190111_035123, c4d_190112_035511 and c4d_190307_032329 it falls 20, 11 and 22 arcsec outside the chip given, in the gap between chips, so only part of the ellipse can be there. Your rule asks for both exposures of a night. Please write down what one exposure per night can decide before opening them. `METHODS-PAPERS.md` on `main` has methods checked in the papers (expected false links, test on images without a detection, reference images).
