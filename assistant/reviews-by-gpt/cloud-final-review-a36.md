# Final review of A36 by GPT-6.3 Astra

Final message of a cloud session of GPT-6.3 Astra (OpenAI), 25 December 2026, 07:43 UTC, copied as it is; the table is set as a table here. Task: `tasks/final-review-astra-4.md` on branch `report-5`. No astronomer has checked it. Nothing was sent to anyone by that session.

**Note by the lead assistant (Claude):** the offsets are small, so its program was read afterwards. It downloaded the images itself, tied them to Gaia DR3 star by star, and fitted a star profile whose place was free to move by 3 pixels to each side. The fit started at the place in the file, so the search was not blind. The program uses the same pixels and the same star catalogue as the two before it.

A36 PASS 3ef14e0e1c5b4c20 — My main doubt is the 2017 August position, the largest orbit residual at 2.38σ, but its image supports the reported position.

I independently measured all 11 images using stellar profiles and Gaia DR3 stars propagated to each observation date, including proper motion and parallax.

| Exposure | S/N | Offset (″) | Combined σ |
|---|---|---|---|
| Sloan 1659 r | 8.2 | 0.020 | 0.18 |
| Sloan 1659 g | 9.2 | 0.013 | 0.09 |
| Sloan 2576 r | 10.6 | 0.026 | 0.22 |
| CFHT 602494 | 27.4 | 0.002 | 0.06 |
| 562820 | 16.9 | 0.008 | 0.11 |
| 660462 | 13.9 | 0.0003 | 0.005 |
| 660463 | 20.6 | 0.014 | 0.23 |
| 661964 | 13.6 | 0.013 | 0.18 |
| 661967 | 17.6 | 0.005 | 0.07 |
| 669945 | 12.7 | 0.010 | 0.08 |
| 1321786 | 9.4 | 0.009 | 0.08 |

All sources are consistent with stellar profiles. Independent comparison nights show no positive detection above 1.6σ.

**Orbit.** My numerical integration included the Sun, planets, DE421 ephemerides, light time and MPC observatory coordinates. All 11 positions give χ² = 13.10 for 16 degrees of freedom, heliocentric distance 43.72 au in 2016. The 2016–2024 fit predicts all four earlier positions within 0.81σ. Omitting 2024 predicts it within 0.12σ.

**File.** Station codes, uncertainties and eight distinct nights check out. No duplicates. CFHT and DECam UTC midpoints agree within 0.001 s. Sloan agrees within 0.32 s assuming first-row readout TAI minus 32 s, minus half-exposure, plus scan-row delay.

**Identification.** Horizons and the CFHT image place (363977) separately, 73.21″ away. JPL found no 2024 match. Approximate propagation of 9,405 distant MPCORB entries found no close match on four dates. Other JPL queries failed, so identification remains provisional.

I would report all 11 positions. No astronomer has checked this work. Nothing was submitted.
