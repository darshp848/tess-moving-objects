# Star removal on a known path (first round)

By GPT-6.3 Astra (Codex cloud), 24 December 2026, about 16:10 to 16:30 UTC. Task: `tasks/astra/stars.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip file it names is not in this repository yet. **The main session has read this but has not rerun it.** No astronomer has checked it.

---

Download stars.zip — 249 MB · REPORT.md · Comparison chart

Cloned all 27 branches. Completed and verified 1,120 paired measurements. The ZIP includes the code, tests, results, frozen rules, reproduction instructions and calibrated real images. Nothing was pushed.

Star removal on a known TESS path

Keep the current cleaner. On real images at 1 pixel/day, the joint fit recovered 91% of the planted light versus 18% for the current cleaner, but noise rose almost sixfold. Averaged over 1 and 2 pixels/day, the gain was −0.34 mag on real images (95% interval −0.66 to −0.11) and −0.65 mag in simulation (−0.87 to −0.39). Both failed the prewritten +0.10 mag rule.

Method and checks

I read Wang et al. (arXiv 1508.01853 §3.1) and Hattori et al. (2106.15063 §§2.2–2.3, 3.3.2 and 2505.10376 §3.2) on distant predictors and withheld times. A mover can cross predictor pixels, so I excluded every row it traversed when estimating two pointing proxies.

I adapted Foreman-Mackey et al. (1502.04715 §3, A4–A7). I fitted a single brightness for the moving source along its known path. Each pixel gets its own constant and quadratic pointing terms (2209.09848 §3.1, Eq. 1). Projecting both data and template off these terms gives the joint fit. Clipping and noise weights make recovery imperfect. Han et al. (2610.40106 §2 and 2611.18452 §§2.1–2.3) motivated displaced controls and empirical path noise.

All ten tests passed. With overlapping signal and background, the joint solution recovered 2.75 within 2.22 × 10⁻¹⁵. A residual sum gave 1.2465. The baseline matched the lead branch’s block routine exactly in both modes on test arrays. I used floating-point true-path filtering, without grid quantization or overlapping block margins.

Paired injections

I added 0.45 electrons/s before background estimation and cleaning. Throughput is mean planted minus empty path flux divided by input. Noise is the sample SD of empty path flux in electrons/s. S/N divides the mean increment by that SD. Gain is 2.5 log₁₀(joint S/N ÷ lead S/N), ± one SD from 4,000 paired bootstraps of sectors or real row bands.

Table pairs list lead / joint. Lead is the current cleaner. Recovery triples give lead / joint residual / joint fitted percentages. S uses 3-hour bins, 9-day splines and 16 PCs in lead. F uses 1 hour, 2 days and 32 PCs.

64 simulated 27-day sectors

Each 48 × 352 field had 165 stars, variability, a TESS response, jitter, scattered light and Poisson noise. Ideal S/N uses the exact noiseless scene and photon variance.

px/day Recovered % Noise S/N Ideal S/N % of ideal S/N Gain (mag)
1S 17.4/58.6/95.2 0.010/0.082 7.59/5.23 18.73 40.5/27.9 −0.40 ± 0.16
2S 37.0/70.8/96.0 0.015/0.089 11.04/4.84 21.09 52.4/23.0 −0.89 ± 0.16
3S 49.4/78.0/96.7 0.021/0.069 10.53/6.34 18.51 56.9/34.3 −0.55 ± 0.16
4S 57.7/82.3/97.2 0.024/0.089 11.01/4.93 19.90 55.3/24.8 −0.87 ± 0.23
6S 67.6/87.0/97.5 0.024/0.071 12.76/6.19 17.34 73.6/35.7 −0.79 ± 0.12
6F 58.8/88.2/98.0 0.020/0.083 13.19/5.30 18.11 72.9/29.3 −0.99 ± 0.11
12F 75.1/93.4/98.6 0.022/0.102 15.52/4.35 18.53 83.8/23.5 −1.38 ± 0.18

In a follow-up check at 1 and 2 pixels/day, residual sky and sky-estimation errors contributed the most scatter to the joint fit (SD 0.062 and 0.071 electrons/s). The contributions are correlated.

Sector 19, camera 1, CCD 4

Both methods recovered 2003 VS2 against 54 displaced tracks (S/N 43.0 / 26.7). I tested 96 paths per row of the table on the same 256 × 256 pixels across 1,150 exposures. The corrected fast grouping retains all 579 hourly bins. At 12 pixels/day only 469–470 bins intersected the usable area.

px/day Recovered % Noise S/N Gain (mag)
1S 18.0/50.2/91.1 0.049/0.281 1.64/1.46 −0.13 ± 0.26
2S 39.8/68.1/94.5 0.044/0.172 4.08/2.47 −0.55 ± 0.10
3S 51.8/75.5/95.0 0.056/0.166 4.17/2.57 −0.53 ± 0.20
4S 60.0/80.1/95.7 0.056/0.126 4.84/3.40 −0.38 ± 0.10
6S 69.3/85.8/96.7 0.060/0.142 5.16/3.07 −0.57 ± 0.13
6F 51.2/86.7/97.1 0.040/0.135 5.76/3.23 −0.63 ± 0.11
12F 70.8/92.1/97.8 0.059/0.112 5.43/3.94 −0.35 ± 0.20

At 1 pixel/day alone, the real-data interval includes zero gain. Simulations can be too kind. Plants and filters shared a response model. Real backgrounds have no known ideal, and 12 row bands in one field cannot measure field-to-field uncertainty. These are fixed-flux S/N equivalents. Blind completeness, false alarms, path errors and other fields remain untested. No astronomer has checked this work.
