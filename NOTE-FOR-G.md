
## 14:00 UTC: all three S13 1-3 slow peaks agree with objects in Han et al. 2026 (arXiv 2611.18452, Tables 1 and 3)
Han et al. give barycentric elements at JD 2460000.5. Our files give heliocentric elements in July 2019, so they look different. Carried to the same frame and date (own integrator, Sun and four giant planets; Astra found the first one, the assistant recomputed all three):

| ours | carried to JD 2460000.5, barycentric | Han et al. | distance from the Sun, ours / theirs |
|---|---|---|---|
| p2 (995, 1995) | a 39.218 e 0.2399 i 16.703 q 29.81 | **TNO-9**: a 39.22(7) e 0.2394(27) i 16.702(3) q 29.83(5) | July 2023 31.00 / 31.0, July 2025 31.31 / 31.3 |
| p1 (869, 1928) | a 51.98 e 0.353 i 18.55 q 33.62 | **Candidate-1**: a 64 (+53 -14) e 0.54 +- 0.22 i 18.6 q 29 +- 4 | July 2025 34.59 / 34.7, June 2026 34.74 / 34.5 |
| p3 (1528, 1959) | a 201 e 0.869 i 21.24 q 26.31 | **Candidate-3**: a 173 +- 23 e 0.846 +- 0.019 i 21.2 q 26.52 +- 0.08 | July 2023 26.59 / 26.6, Aug 2025 26.35 / 26.5, June 2026 26.31 / 26.5 |

- **p2 is TNO-9: already published.** Write that at the top of its file and in every summary. It is a recovery, and a good test of our method.
- **p1 and p3 are probably Candidate-1 and Candidate-3**, which that paper found in TESS only and could not find from the ground. Not proven: elements alone are not proof, and the paper prints no positions.
- **Deciding test, please do it now (rule first, then pixels):** predict each track from the ground orbit in the sectors of the paper and look for it in TESS. p1: S94 1-3 and S105 1-3. p3: S67 1-2, S95 1-1 and S105 1-2. p2 as the control: S67 1-3 and S94 1-3. A hit on the predicted track, in the CCD the paper names and near its flux (0.4 to 0.5 e/s), settles the identity.
- **This also solves p3's problem.** Its 2022 ellipses are 365 arcsec long because the arc is short. With TESS places of 2023, 2025 and 2026 in the fit the 2022 places shrink to a few arcsec. Refit first, write the new places, then open the October 2022 z images.
- If it holds, the credit for finding all three is theirs. Ours would be the ground images of two objects that had none. Send nothing to anyone; the owner decides.
