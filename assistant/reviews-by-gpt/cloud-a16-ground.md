# A16 in single images of the Dark Energy Camera

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 17:50 to 18:24 UTC. Task: prompt in the chat. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it and made one small check: the two deciding places lie where the TESS-only orbit of branch `linker` had put the object before (see `FINDINGS.md`). It has not measured the images.

---

Verdict — A16 passes the two-night confirmation rule. Ten individual DECam exposures on eight UTC nights from January 2017 to April 2023 fit one moving object. No exposure qualified as a deep miss. Catalogue identity remains open.

Download A16.zip (4.57 MB, no images) · REPORT.md

Strongest independent evidence
UTC midpoint DECam exposure RA, Dec (ICRS degrees) Magnitude Local S/N
2019-02-14 07:41:53 823219 N28 170.241275, −13.051987 g 22.88 12.28
2023-04-16 06:20:50 1195022 S24 180.013487, −39.350366 r 22.04 16.55

I froze the rule at 17:52 UTC, before scoring. Each source needed S/N ≥5, width 0.6–1.6 times local seeing, brightness within 1.25 mag, position inside the 3σ ellipse padded by 1″ and no stationary peak ≥3σ within one seeing width on at least two usable comparison nights. The largest comparison responses were 1.10 and 1.78. Planting stationary counterparts afterward triggered the veto on 2/3 and 3/3 nights respectively.

I maximized the weaker detection over all different-night pairs consistent with one allowed TESS orbit within 1.5″ or one seeing width, whichever was larger. Direct propagation verified the winning pair with a TESS χ² increase of just 0.36. I tested 1,591 candidate pairs including shifts. All 43 target pairs passed. Across 1,999 shared sky shifts of 40–105″, 273 produced a pair but none reached 12.28. The highest shifted score was 9.77. The plus-one rank was 1/2,000, below the 0.01 threshold. Translations overlap, and this rank covers A16 alone.

A subsequent TESS plus DECam fit gave 0.082″ radial RMS. Omitting each ground night and predicting it gave a maximum error of 1.03″.

TESS and ZTF

After fetching all branches I fitted the S9, S36 and linker S64 lines together with solar and giant-planet gravity, light time and spacecraft parallax. Without a radial prior, χ² = 0.915 for six degrees of freedom. At JD 2458556.5 TDB, heliocentric a = 20.688 au, e = 0.34983 and i = 45.908°. The synthetic stack scored 12.77 versus −0.36 displaced.

Of 125 ZTF entries, quality flags excluded 22 and four downloads had failed. I reused 99 difference images, 93 contributing to the winner. I required z ≥8, rank ≤0.005 and two positive seasons. The central orbit scored 7.89. Maximizing over 65,474 paths within Δχ² ≤22.46 gave 8.90, with positive season scores 4.51 and 7.81. None of 1,999 shifted searches matched it. Including the target and 75 night deletions, I evaluated 9,952,048,000 track scores. Whether I reselected the orbit or held the winner fixed, every deletion retained z ≥8.27 and rank 1/2,000 (required ≥6 and rank ≤0.01). Of 69 contributing nights, 58 were positive. The winner tracks the later joint fit within 0.36″ RMS. Prior pixel reuse prevents independent confirmation from ZTF.

I planted 60 paths at each brightness using the ZTF image PSFs. At H = 10.063, assumed g−r = 0.5 and median predicted r = 22.59, 0/60 passed and localized within two pixels RMS (95% Wilson interval 0–6%). Half a magnitude fainter also gave zero. At 0.5, 1 and 1.5 mag brighter, recoveries were 27/60, 60/60 and 60/60. The test reaches roughly half completeness near r = 22.1 for this brightness history. A miss at forecast brightness would be inconclusive.

Coverage and limits

NOIRLab and Legacy Surveys DR10 yielded overlapping DECam lists. Of 41 candidate visits, six fell off detectors and one lacked a stable PSF. I measured 34, including four u/Y diagnostics. The best fully covered blank recovered 53/60 plants, below the 54/60 required alongside 90% coverage. Three CFHT MegaCam frames from one night yielded two peaks, each with only one clean original comparison. I added a saturation check after seeing anomalously negative control readings. Excluding contaminated patches preserved the winning pair and rank. All 110 Pan-STARRS visits were nominally ≥1.24 mag too shallow and remain untested.

I adapted Han et al. (arXiv:2611.18452 §§2.5, 2.7 and Appendix D) for stacking and shifts and Cerati (arXiv:2611.14330v6 §3.2) for morphology and comparison nights. No astronomer has reviewed these measurements.
