# Which open TESS signals deserve the next hours (first round)

By GPT-6.3 Astra (Codex cloud), 24 December 2026, about 16:10 to 16:30 UTC. Task: `tasks/astra/reliability.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip file it names is not in this repository yet. **The main session has read this but has not rerun it.** No astronomer has checked it.

---

Download reliability.zip · REPORT.md · Follow-up table

All 27 branches cloned successfully. Nine tests passed, and the packaged analysis reproduced its results in a clean directory. Nothing was pushed.

Which TESS signals deserve the next few hours?

Start with C3, then test C11 and C22 together. Both pairs warrant independent checks. Later records identify C14 with 2026 GW20 and C23 with 2026 GR20. I kept both out of training and would spend no time on them.

C3 in S47 fits one orbit with the S20 camera 1 CCD 2 peak (738,732), z 13.07. I get χ² 0.60 for 3 degrees of freedom, heliocentric distance 14.89 au and brightness residual 0.01 mag. Of 1,000 random relocations of the S47 peak, 17 passed the same orbit and consistency cuts. That conditional count omits survey-wide trials. IRSA lists 60 potential ZTF exposures near S20 and 16 near S47. Fit the first season and predict the second. For C11/C22 I reproduced χ² 0.36 for 3 degrees of freedom. All sampled joint orbits in the record cross S64 camera 2 CCD 4.

Follow-up queue

First five jobs in bold. These are single-peak ranks among all 27 with central 90% ranges from 500 whole-field resamples. Pair evidence moves jobs up. Prior misses move them down. S denotes a TESS sector followed by camera and CCD. Weight measures usable data. Spikes indicate dependence on individual bins.

Signal Rank [range] Main evidence One unused check
C3 10 [7–14] High weight, moderate speed ZTF S20/S47
C11 / C22 12 [9–15] / 7 [6–9] High weights, small spikes S64 2-4
C6 4 [4–6] Strong z, edge star S44 2-3
C1 5 [4–8] Strong z, steady S69 2-4
C10 6 [4–13] Steady, noisy surroundings S59 1-1
C15 2 [1–3] Steady, missed S11 S65 1-4
C9 3 [2–3] Steady, missed S39/S65 S103 1-3
C8 8 [6–12] High weight, two misses S93 1-1
C4 9 [6–13] Steady but fast S48 1-3 forced
C5 11 [9–12] High weight, small spikes S63 1-2
C2 13 [8–17] Steady, 17.9 pixels/day S70 2-1
C7 14 [11–17] Good weight, missed S39 S66 2-3
C25 15 [10–17] Small spikes, fast ZTF
C20 16 [13–17] Steady, low z ZTF
C17 18 [17–18] Small spikes, low z ZTF
C27 19 [19–20] Fast, low z DECam VR if accessible
C21 20 [19–20] Fast, asteroid crossing risk S49 1-1
C12 21 [21–23] Uneven, mask rerun only S72 4-1
C13 22 [21–25] Extreme speed, uneven S42 3-1
C18 23 [22–25] Uneven, deep misses ZTF
C16 24 [22–26] Spikes, low weight S47 1-3
C26 25 [24–27] Fast, broad S63 1-3
C19 26 [23–27] Large spike, fast ZTF
C24 27 [21–27] Spikes, tiny weight S64 1-4
C14 17 [14–18] High weight, identified None needed
C23 1 [1–2] Steady, identified None needed
What held up

Too few labels for calibrated probabilities. Across 128 fields I fitted separate slow and fast logistic density ratios to selected A/B versus D labels, supplemented by catalogue recoveries and controls. I held out whole fields and excluded repeat identities. In the 65–75% band, 1/2 slow and 3/3 fast cases were positive. Follow-up was selective. Most rejections used pictures closely related to the predictors.

Held-out labels AUC vs z 90% gain interval Brier vs fitted z
Fast, 8 positive / 27 negative .981 vs .579 +.151 to +.639 .054 vs .190
Slow, 16 / 7 .857 vs .473 −.126 to +.805 .085 vs .243

Only fast passed the ranking rule, with just one positive at ≥14 pixels/day. Slow ranked ground-rejected D34 above 15 of 16 positives. Cross-mode ranks also depend on the label mix.

Synthetic calibration gave 69.4% for 140/200. Both S19 controls matched (z 47.38, 9.93). On 48 public TESS frames the brighter control failed twice (107th, 80th of 289). Revised background removal and weighting on 96 different frames gave first place. No ground pixels or full survey rerun here. No astronomer reviewed this work.

Methods read

All references are arXiv. Efron 0808.0572 equations 2.6–7 supplied local odds. Thompson 1710.06758 §4 and Bryson 1906.03575 §5 motivated checking null comparability. DEEP 2310.03678 §4.1 and OSSOS 1511.02895 §5.1 informed slow reversals and shuffles. Six fast shuffles gave seven forward versus three reverse peaks at z ≥7.5, so fast reversals never trained the model. KBMOD 2109.03296 §3.4 motivated shape features and DES 2109.03758 §2.9 independent nights.
