# A matched filter that knows what the cleaner removed (second round)

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 16:31 to 17:07 UTC. Task: `tasks/astra/second-round.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository yet. **The main session has read this but has not rerun it.** No astronomer has checked it.

---

Download stars2.zip — 1.34 MB · Download stars_small.zip — 163 KB · REPORT.md

Both archives are verified and contain no images. All 27 branches were refreshed. Nothing was pushed.

A matched filter for cleaned TESS tracks

Keep the cleaner and test the fixed-template filter on a shortlist. The fixed variant passed the prewritten rule in both real fields. The primary variant, which also models how the source changes the principal components, failed. The fixed filter made little difference in simulation.

Method

I read Soummer et al. (arXiv 1207.4197, Eq. 9), Pueyo (1604.06097, E5 and E13–E15) and Ruffio et al. (1705.05477, Eqs. 1–2, A17 and §3.6). I also checked later forward modelling (2012.05094 §3.1) and moving TESS filters (2209.09848 §3.2).

The baseline sums the unprocessed source template against cleaned pixels. Fixed sends a unit track through the observed weighted splines, principal components, clipped refit and final clipping. Full adds the derivative of the component projector over each affected block. Both use inverse-variance weights. All three use floating-point trial paths, bypassing grid quantization.

I planted 0.45 electrons/s before cleaning in the original 64 simulated sectors and two 256 × 256 real fields. Each real field had 96 paths per speed and mode. I divided the mean paired score increment by the scatter on displaced, unplanted paths, each with its own template. Gain is 2.5 log₁₀ of the S/N ratio to baseline.

Exact-path gains in magnitudes

Cells show fixed / full. S uses three-hour bins and F one-hour bins.

Pixels/day Simulation Sector 19 Sector 23
1 S +0.03/−2.88 +0.60/−1.06 +0.57/−2.17
1.5 S −0.01/−2.87 +0.50/−0.81 +0.27/−2.20
2 S −0.02/−2.64 +0.30/−0.89 +0.21/−2.13
3 S +0.01/−2.43 +0.23/−0.69 +0.10/−2.08
4 S +0.01/−2.45 +0.18/−0.80 +0.18/−1.91
6 S +0.02/−2.25 +0.12/−0.72 +0.08/−1.98
6 F −0.03/−1.64 +0.27/−0.81 +0.23/−2.10
12 F −0.01/−1.39 +0.10/−0.86 +0.03/−2.43

The rule required at least +0.10 mag averaged equally over 1, 1.5, 2 and 3, with the lower 95% bound positive in each real field. Across 4,000 paired bootstraps of sectors or row bands, fixed gained +0.406 [0.233, 0.586] in Sector 19 and +0.286 [0.201, 0.355] in Sector 23. Simulation gave +0.001 [−0.025, 0.028]. Full lost 0.864 and 2.144 mag on real images.

For independent tests with a 0.5-pixel position error or velocity errors of 0.05 and 0.1 pixel/day, fixed gains averaged +0.400, +0.398 and +0.387 in Sector 19 and +0.231, +0.287 and +0.291 in Sector 23. The CSVs give all mismatch results and uncertainties. Five of 4,000 draws had nonpositive full sensitivity at 1 pixel/day with a 0.1 pixel/day error in Sector 23. I retained them as unbounded losses, so the corresponding magnitude SD is undefined.

What the checks showed

All six tests passed. The derivative matched a numerical refit to relative error 1.73 × 10⁻¹⁰ versus 0.224 without component rotation. In an orthogonal fit, projecting the template changes the numerator by only 3.55 × 10⁻¹⁵. Negative wings alone need not add information.

At 1 pixel/day in 16 simulations, full reduced median template error from 49% to 10% at the planted brightness but amplified noise. Baseline/fixed/full S/N was 44.1/49.1/18.0 for 2003 VS2 and 88.8/71.9/0.33 for Makemake. On Makemake’s displaced paths the full score’s scatter from pixels outside the swept footprint was 11.4 versus 1.2 inside.

Survey check

For 2003 UP292, forced S/N rose from 6.78 to 8.45 against 58 displaced controls, above the nominal 7.5 line. The saved Sector 19 slow list has 88 forward peaks at z ≥ 5.5 and none within 8 pixels of the expected midpoint. The shortlist would still miss it.

In lead search/stack.py, rescore refined paths before the binned cube is discarded. Group by block, reuse each fit and test a lower coarse-grid floor. Scoring took 68 ms per track including template construction. With 58 controls per candidate and block setup, the 88 hits would cost about two minutes on four cores under ideal scaling. A broader first stage needs separate timing.

Simulations can be too kind. Plants and filters shared one response model, even in Sector 23. The cause of the larger gains in real images remains uncertain. Two fields cannot establish survey-wide depth. Blind completeness and false alarms remain untested. No astronomer has checked this work.
