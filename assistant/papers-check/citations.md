# What our text says about papers, checked against the papers
24 December 2026. One Claude Sonnet session. Read only; code was left to the other agent. Where a row says a fetch summary, a small model summarised the page and I did not read the passage myself.

**Result.** No invented or wrongly numbered paper was found among those opened. The letter's "Papers" list matches. Problems are in our summaries of what some papers say or cover.

## Wrong or misleading, worst first

**1. `main: BRIEF.md` (public), "Why this target".**
- Ours: "We found no published blind TESS stack search at 6 to 18 pixels per day."
- Nguyen et al. 2024 ran a blind stack whose velocity grid includes these speeds (one CCD, Sector 5, 64-hour blocks; Sect. 4). Powell et al. 2026 ran a neural network with no preset speed limit on Sectors 1 to 26. `lead: LITERATURE.md` already says the BRIEF sentence is false as worded; it was not changed.
- Replace with (close to `CLAIMS.md` #9): "We found no published wide-area blind TESS search below the single-image limit that reports how complete it is at 6 to 18 pixels per day. Nguyen et al. 2024 included these speeds on one CCD; Powell et al. 2026 ran a neural network on Sectors 1 to 26."

**2. `main: METHODS-PAPERS.md`, Smith & Sartori 2023 (2310.08631).**
- Ours: "plain subtraction kept slow signals best, fitting many components removed real ones."
- The paper is about light curves of a fixed, variable galaxy nucleus (Pictor A). "Slow" means slow brightness changes, not slow-moving objects. It says its simple hybrid method best keeps long-term trends; that method subtracts the background directly but still fits principal components for instrument effects. Over-fitting is shown with three components (Sect. 3, Fig. 2).
- Replace with: "For light curves of a fixed variable source, subtracting the faint-pixel background directly kept slow brightness changes better than fitting it with principal components. It was not tested on moving objects."

**3. `main: METHODS-PAPERS.md`, Holman et al. 2026 (2610.38693), App. E.**
- Ours: "They found one exposure off by 24.7 s."
- The paper says one header (2023-04-07) is inconsistent: its shutter-open stamp is 24.7 s from DATE-OBS and its dark time does not fit the exposure, so its timing **cannot be checked**. It does not find the exposure time to be wrong. Their asteroid test finds no timing error (bound about 3 s).
- Replace with: "One header was inconsistent (OPENSHUT 24.7 s from DATE-OBS), so that exposure's time could not be checked."

**4. `lead: LITERATURE.md` sect. 1, Nguyen et al. 2024. Left out.**
- Footnote 10 (p. 6) says objects slower than 0.02 arcsec per second would be removed by their star subtraction. As printed that is about 82 pixels a day, which would cover all our range. It also contradicts their own detections at 19 to 48 pixels a day, so it looks like a misprint (my inference). Either way the authors warn that slow objects are lost.
- Add after "No detection in our range is reported": "Their footnote 10 says slow objects are removed by the star subtraction (the printed limit, 0.02 arcsec/s, looks wrong), so inside the velocity grid does not mean detectable."
- The other Nguyen numbers match (512 frames, 0 to 1 and -1 to +1 pixel per frame, step 1/128, 2,145 / 1,997 / 148 tracks, over 40% to V 21, +0.4 to +1 pixel per frame, early trans-Neptunian results).

**5. `lead: LITERATURE.md`, Powell et al. 2026 (2605.12391).**
- Ours: "it also covers the range."
- No preset limit, yes, but it was trained on real, mostly faster asteroids and its completeness is counted per pixel on known asteroids (Table 3). No figure shows it works at 6 to 18 pixels a day. The paper reports trouble with very fast asteroids, which it puts down to the speeds in its training data; slow objects are not discussed. ("Mostly faster" is my inference from the training set being catalogued asteroids.)
- Replace with: "It ran on the same images with no preset speed limit; whether it can detect objects this slow is not shown."

**6. `main: METHODS-PAPERS.md`, Bernardinelli et al. 2020 (1909.01478), Eq. 16.**
- Ours: "Expected false links ... Give this number for every link."
- Eq. 16 is the chance that the **last detection added** to an orbit is a random one, using the 4-sigma error ellipse. It is not the number of false links expected for the whole link or search. The authors apply it as a mild cut and confirm with other tests.
- Replace with: "Chance that the last added detection is unrelated: sum over the images searched of (4-sigma ellipse area) x (density of unrelated detections). This does not measure the whole link."
- The rest (under 6 nights rejected; 52 of 132 six-night links confirmed; sum of non-detections above 2 x root(N)) matches.

**7. `main: assistant/uncertainty/terms-to-think-about.md`, term 16 (light curve, phase).**
- Source given: 1203.0297. That is Tonry et al., the Pan-STARRS1 photometric system. It supports zero points and colour terms, not light curves or phase.
- Replace "Source." with: "Source for zero points and colour terms only: https://arxiv.org/abs/1203.0297. No source here for light curve or phase."
- Term 10: Andrae et al. (1012.3754) is stronger than "shaky": they say reduced chi-square must not be used for nonlinear models. Orbit fits are nonlinear.

**8. `main: METHODS-PAPERS.md`, smaller conditions left out.**
- Jongma (2611.16046): "Every archive position was found on the path of an orbit fitted WITHOUT that image" → add "except on the three discovery nights". "Forced brightness on other dates at each spot: S/N -2.2 to +1.3" → it was at 23 Pan-STARRS1 spots, not at every position.
- Abhijeet et al. (2609.26770): the object is a simulated **Earth satellite** (Molniya orbit), and the 472 failed / 668 open result is for one method (Gauss start plus differential correction). Their other method did recover closed orbits. Add both.
- Hu et al. 2026 (2603.08593): "at least 30 days older" is their single-template mode; the up-to-five, median-of-differences mode is described separately and does not repeat that condition.
- Cerati v6: the paper gives 108 objects held back in one place and counts that add to 110 in another.

**9. `lead: LITERATURE.md`, smaller.**
- Rice & Laughlin: x shifts "4 to 47 px ... per sector" is Sector 18; Sector 19 goes to 58 (Sect. 4.3).
- Payne et al. 2019: "Our count above suggests this is far too high" compares unlike things. Their 750 is Centaurs **and** scattered-disk objects, any distance beyond about 10 au, I_C under 22, over a much larger assumed area; ours is 7 to 22 au, V under 21.5. Say "not comparable directly".

**10. The unsent letter (`group_details.txt`, "Papers").** Nothing false. It leaves out Powell et al. 2026, which searched Sectors 1 to 26 and which the README names. Suggest adding "Powell et al. 2026 (2605.12391)" under "Searches".

## Table
| Paper | Where cited | What we say | What it says | Verdict |
|---|---|---|---|---|
| Han 2026, 2611.18452 (preprint v1) | BRIEF, README, LITERATURE, FINDINGS, letter | 572 fields, 95 sectors, 1-6 px/day, V50 21.57, 11+8, 314 recovered/20 Centaurs, 3,610 vs 4,064, tables | Same (abstract, Sects. 2-3, Tables 1-3). No candidate positions published: correct | right |
| Payne 2019, 1911.03676 | LITERATURE, letter | Predictions; Centaur cost; not run | Same | right, except item 9 |
| Holman 2019, 1910.06383 | LITERATURE, letter | I_C 22.0 +/- 0.5, 50%, S/N 5, theory | Same | right |
| Rice & Laughlin 2020, 2010.13791v4 | BRIEF, README, LITERATURE | 70-800 au, V<21 reliable to 150 au, 17 candidates, TESS motion >1 px inside 32 au | Same (abstract, Sect. 4.1) | right, except x range |
| de la Fuente Marcos 2022, 2204.02230 | LITERATURE, METHODS-PAPERS | 2 of 17 not found, 4.2 m, five nights, r 23 | Same (fetch summary) | right |
| Nguyen 2024, AJ 167 113 | LITERATURE, README, letter, CLAIMS | see item 4 | Sect. 4, 5 read | right but conditions left out |
| Powell 2026, 2605.12391 | README, LITERATURE, METHODS-PAPERS | V50 19.6-21.1, 64 frames, Sectors 1-26 | Table 3 matches | right but item 5 |
| Alexandersen 2026, PSJ ae8a4d | BRIEF, LITERATURE | donut h/d values, 6 and 12 px, T=10 | Same (fetch summary of the journal page); S/N values are in figure titles, not checked | right (S/N not checked) |
| Han 2026 ED138, 2610.40106 | LITERATURE | 0.5-1.7% scatter, 1.5-2.7 times, V-T 0.65 | Same | right |
| Bernstein 2017, 1703.01679 | METHODS-PAPERS, letter | K values, 10-30 mas, Eq. 21, Table 3 | Same, g-i colour (fetch summary) | right |
| Holman 2026, 2610.38693 | METHODS-PAPERS, letter, CORRECTIONS | mid-exposure formula, 1.05 s, 107 mas, 0.05", 87 mas, 184 asteroids | Same (App. D.3, E) | right except item 3 |
| Bernardinelli 2020, 1909.01478 | METHODS-PAPERS, letter | see item 6 | | one misstatement |
| Bernardinelli 2022, 2109.03758 | METHODS-PAPERS, GPT review | 7 nights, then 9 or 1.2 root N, three people | Same (Sect. 2.9) | right |
| Hu 2022, 2109.09334 | METHODS-PAPERS, letter | DECam and TESS shown, CPU version, can overfit | Same. The TESS example is a bright variable star, no faint-source test | right |
| Smith & Sartori 2023, 2310.08631 | METHODS-PAPERS, letter | item 2 | | wrong use |
| Abhijeet 2026, 2609.26770 | METHODS-PAPERS, letter | 1140 / 472 / 668 | Numbers match | right but conditions left out |
| Hu 2026, 2603.08593 | METHODS-PAPERS | references, 1024 apertures | Sects. 2.1.1, 2.3 | right but item 8 |
| Oelkers & Stassun 2018, 1803.02316 | METHODS-PAPERS | 32x32, 5x5, simulated only | Same | right |
| Cerati v6, 2611.14330 | METHODS-PAPERS, README, GPT review | 498/75/423, 0 of 110 vs 17, 14 missed, 11,018 | Same (11,018 is a sum of two files; fetch summary) | right |
| Jongma 2026, 2611.16046 | METHODS-PAPERS, GPT review | 88/54/8, 0 of 400, -2.2 to +1.3 | Same (fetch summary) | right but item 8 |
| Smotherman et al. 2023 (DEEP VI), 2310.03678 | METHODS-PAPERS, GPT | 350 of 6,973 reversed accepted | Same | right |
| Kurlander 2024, 2412.01687 | LITERATURE, CORRECTIONS | 320 real, 9 new, 2010 RJ226, 21,400 | Same (fetch summary) | right |
| Ganapathi 2022, 2209.09848 | LITERATURE | 5 to 80 px in 27 days | Same | right |
| de Bruijne 2015, 1502.00454 | LITERATURE-GAIA | simulated stars near 100% to G 21 before flux limit | Same, with their optimised rejection settings (Sect. 5) | right |
| Walton, Zenodo 25174859 v0.1.0 | BRIEF, LITERATURE | tiles, V50 21.33, 132 candidates, reversed counts | Record page confirms author, date, S/N 7, MIT code, TNO-2 check. The numbers are inside the archive | could not check numbers |
| Sharma, Zenodo 25508279 v1.1 (21 Dec) | BRIEF, LITERATURE | 48 fields, 222 sq deg, Sectors 1-22, 18 known, no new; 96.7%/77.2% injections; 29-100 au shells | First group matches. Record page shows upper limits, not those rates, and gives 30-180 au for dwarf planets | rates and shells not confirmed |
| Uncertainty sources 1703.03479, 1005.1891, physics/0312102, astro-ph/0008348, 2010.13742, 2506.07962 | terms sheet | | Abstracts match the use made of them (fetch summaries) | right |
| 1012.3754 | terms sheet | "shaky for nonlinear fits" | says must not be used | understated |
| 1203.0297 | terms sheet | light curve, phase | photometric system only | wrong source |

"Read in full" tags: Han, Nguyen, Rice, Payne and Holman notes contain details found only in the body, so they are consistent with having been read. I cannot tell this for Walton, Sharma, Stasiulis or SkyDex.

## Not checked
- Zhang, Luo & Chen 2025; Woods 2021 (only as quoted by Powell); Alexandersen S/N values; Stasiulis Zenodo records; Yu; Garcia; SkyDex and GitHub entries; Koblischke post; Giorgi; LiDO 2610.19865; Cerati 2611.38833; Holman 2025 2506.02144 (opened, not verified); Rubin forecast 2506.02779 and other points already settled in CORRECTIONS.md.
- Gaia DR4 papers 2612.06191 and 2612.04628; the other Gaia-log searches in LITERATURE-GAIA.
- `METHODS.md` on branch `methods` and the statistics papers cited by the GPT "cloud" reviews (Efron, Thompson, Bryson, Foreman-Mackey, ranging papers): these are method claims, for the code comparison.
- GPT "how objects were found" entries on Pluto, Sedna, ML and agent studies (not about our results).
- Minor Planet Center web page on archival validation.
- Newer 2025-2026 work: two web searches only. Nothing found that replaces a paper we rely on; this is not a systematic search.
