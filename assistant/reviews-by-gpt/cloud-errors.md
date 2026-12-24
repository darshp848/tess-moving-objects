# Five checks on the error budget

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 16:52 to 18:23 UTC. Task: `tasks/astra/errors.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again. Archive outages limited the measurements on real images.

---

Five checks on the error budget
Answers
TESS map. Across 3,684 Gaia comparisons the median miss was 1.92″ and the 95th percentile 4.45″, with larger errors late in the sector.
Links. Wider errors recovered one borderline known pair (110 to 111 of 112) and raised unmatched passes from 86 to 91, with 0.50 additional shifted matches per search.
A11. The four 2018 display centroids give a common offset of 0.43″ east of the ZTF prediction, but neither a systematic shift nor the 2014 association is secure.
A3. In simulation the blind search missed 35/200 and the forced sum was ≤5.3 for 3/200, between 5.3 and 5.7 for 13/200 and ≤5.7 for 16/200.
A1. Constant brightness per filter fits 11 calibrated DECam measurements (p=0.227) but fails across 27 measurements under the assumed calibration (p=0.0085).
Measurements and limits

After I cached 60 TESS frames and five Gaia DR3 catalogs, spaced retries to S3, MAST, TESSCut, IRSA, Legacy Surveys, NOIRLab, CADC and Gaia returned HTTP 503. No astronomer has reviewed these results.

Map. I fitted asymmetric pixel responses following Martínez-Palomera et al. (arXiv:2508.02499 §2.2, equations 4–6). Planted median/p95 errors were 0.0045/0.0101 pixel. I checked the 44-column shift and propagated proper motion and parallax. Catalog overlap yielded eight camera-1 fields, six with three epochs, short of 30 chips across four cameras. Early/middle/late radial p95 was 3.76/3.02/5.06″. Sector p95 ranged from 2.48″ to 8.17″.

Four primary chips gave per-axis line RMS 1.15″ and 0.148″/day. Adding these in quadrature gives provisional position/rate widths (″, ″/day) of 5.13/0.814, 4.16/0.521 and 3.21/0.335 for z bins [6.5,7.5), [7.5,12), ≥12. Only the highest-z rate changes ≥10%. Additional fields gave 0.140″/day. Removing frame shifts estimated outside each tested cell reduced stellar p95 to 2.35″. Moving-source coverage remains untested.

Links. The weighting test recovered imposed 5″ and 0.5″/day residuals. All nine explicit B pairs passed both ways. Across 209 lists, 2010 WD81’s T fell from 18.07 to 16.74 (limit 16.81), passing 69% of chip resamples. 2014 AN55 still failed at 16.90. All 204 archived orbit passes survived.

At c3<0.01 paired reruns kept 73, lost six and added seven (79→80). Relative to the archived 77, 71 stayed. Among unchanged orbit passes, each cutoff crossing repeated in the same direction on only 1–4 of ten seeds. See changes.csv. Following Bernardinelli et al. (arXiv:1909.01478 equation 16), I estimated contamination across the search. Shifted counts rose from 39.50 to 39.75. The original reversed control reads an empty partner list. Supplying partners changed the scaled counts from 53.11 in both runs to 46.07 and 48.42. S47 CCD1 uses a transferred map.

A11. I planted 200 copies per clipped panel (0.039–0.066″ axis RMS). A synthetic 120-star tie missed by 0.0004″. Raw frames, an independent Gaia tie and ZTF covariance were unavailable. I allowed shared plate error following Bernstein et al. (arXiv:1703.01679 §§4.7,6.1). A conditional orbit update with modeled ZTF covariance gave 3.73σ east, 2014 predictive D²=12.28 (limit 9.21) and joint χ²=34.47/10. Doubling ZTF widths gave 2.00σ, 4.58 and 16.62/10.

A3. Injected 0.337 e/s integrated to 0.335 e/s. Ten tiles used the predicted path, original cleaner and blind grid, modeled noise and a Sector 19 variance pattern. Forced scores averaged 7.23±1.03. The miss rate exceeds the 5% rule. Sector 59 pixels were unavailable.

A1. I subtracted 5 log₁₀(rΔ)+0.10α with α in degrees (Dobson et al., arXiv:2303.08643 equations 2–3), assuming 0.03 mag shared per telescope. A synthetic constant gave χ²≈0 and a 0.3 mag perturbation gave 6. Omitting one 2010 night raises combined p to 0.059.

Suggested FINDINGS.md replacements
§5 map sentence — “Camera 1 shows coherent rate errors around 0.15″/day, absent from the original link weights.”
N1–N4 opening — “All four still fit with wider errors. N1 and N2 retain the stronger chance grade.”
A11 west and 2014 claims — “ZTF lies west of the 2018 display centroids. The 2014 association remains unresolved.”
A3 final sentence — “The blind miss is plausible in simulation. The low forced sum needs real-frame calibration.”
A1 brightness sentence — “After correction, 2024 was 0.193±0.080 mag brighter in i than 2021. Variability remains uncertain.”
