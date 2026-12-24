# What I would do next

**The best opportunity is recovering real objects that your existing detection cuts discard, and confirming the ones already in hand.** I would spend very little time tuning the speed grid or training a neural network.

## 1. What the other teams do differently

| Team | Difference that matters | Repository check |
|---|---|---|
| [Han et al.](https://arxiv.org/pdf/2611.18452) | Model individual Gaia stars and their image shapes before subtraction. They also allow measurements from the same ground night to share an error. Both could improve crowded fields and orbit uncertainties. | `lead:search/clean.py` fits pixel brightness histories instead. `search/joint.py` already does the multi-sector image fit. |
| [Jongma](https://arxiv.org/html/2611.16046) | Measures how much the orbit changes when each telescope is removed. This would expose confirmations dependent on one instrument. | `lead:FOLLOWUP.md` requests leaving out individual nights. No standard telescope-by-telescope test. |
| [Cerati](https://arxiv.org/html/2611.14330) | Checks identities at the dates of the *other object's observations*, then fits both sets together. This caught 14 missed identities. | `fable-followup:results/followup/identity_sweep_F.md` already does joint fits, but only for 44 preselected pairs. |
| [DEEP](https://arxiv.org/html/2310.03678) | Mixes false tracks into visual review without identifying them. Reviewers accepted 350 of 6,973 false tracks. | `lead:search/vet.py` labels the pictures. `survey-e:STATUS-E.md` reports separate verdicts. |
| [Dark Energy Survey](https://arxiv.org/html/2109.03758) | Combines unused images, excluding entire nights that contributed detections. | Already tried successfully for Peak 4 in `archive-hunt:tools/archive/diff4sum.py`. Missing as a routine test. |
| [Holman et al.](https://arxiv.org/html/2610.38693) | Plants artificial objects at the **exact predicted location** in images from other dates to measure how faint stars pull the measured position. | `main:METHODS-PAPERS.md` describes it. I found no corresponding routine implementation. |
| [Powell et al.](https://arxiv.org/html/2605.12391) | Searches overlapping 32-hour image sequences with a neural network. Useful for short appearances and faster objects. | `lead:search/stack.py` searches whole sectors. I would borrow the short windows, skip the network. |

## 2. Five experiments, ranked

Hours include implementation and a pilot on four CPU cores without a graphics card. Magnitude gains are estimates. Higher magnitudes mean fainter objects. S/N means signal divided by measured noise.

### 1. Finish the identity search without the existing shortlist — 1–3 hours

**Input.** All unexplained linked objects, `known-desk:KNOWN.csv`, the Minor Planet Center's distant-object observations and Giorgi's measured positions. Start with A13 and HSC0857.

**Method.** Predict each candidate at the first, middle and last dates of every potentially compatible published object. Jointly fit surviving pairs, including objects with poorly measured orbits.

**Control and threshold.** Recover the four matches already found by session F. Require every TESS position within 21 arcseconds, ground-position scatter increasing by less than 0.15 arcseconds, and no equally good result among 1,000 displaced tracks. A failed fit stays undecided.

**Gain.** No additional depth. Extends identification to objects excluded by the existing brightness, proximity and detection cuts. Four matches among the first 16 peaks make this unusually promising.

### 2. Confirm A13 from the ground — 2–4 hours

**Input.** `survey-n:results/part-c/s0020_1_1_slow.json`, `linker:results/part-p/s0047_1_1_slow.json`, and ZTF ground-survey difference images in all three filters within 45 days of each sector.

**Method.** Fit the two TESS tracks. Search the first ground season over its allowed orbits. Freeze the resulting orbit and predict the second season. Then seek individual nights in deeper archives.

**Control and threshold.** Repeat the complete selection on 2,000 displaced tracks. Require S/N ≥7 in the first season, ≥5 in the predicted season and fewer than 0.5% of controls doing equally well. Require two independently passing nights before calling it confirmed under your rules.

**Gain.** Approximately 2.1–2.5 magnitudes over one exposure with 50–100 equally useful images. Actual coverage unverified. `linker:STATUS-P.md` records no ground test.

### 3. Give A9 a genuinely new ground test — 3–5 hours

**Input.** The TESS-only solution in `lead:results/followup/s11peak_orbit.json`, SkyMapper 2017–2018 and Pan-STARRS 2010–2014 exposures. `s11peak.md` explicitly lists these as unopened.

**Method.** Select exposures by predicted coverage and depth alone. Subtract fixed stars using other dates. Combine all eligible nights along each allowed orbit, using one predetermined source width.

**Control and threshold.** Plant equally faint, equally spread-out sources. Require ≥90% recovery at the assumed brightness, combined S/N ≥7, positive independent halves and fewer than 1% of 1,000 displaced searches matching it. Otherwise report a miss or insufficient sensitivity.

**Gain.** 1.25–1.85 magnitudes for 10–30 comparable exposures. Coverage is the main uncertainty.

### 4. Search three sectors together below the present cutoff — 4–8 hours

**Input.** Calibrated TESS images of S19 camera 1 chip 4, S59 1-4 and S73 1-3.

**Method.** Keep first-sector peaks down to S/N 6.0. Predict allowed paths in both later sectors and sum their evidence without requiring either to produce a catalogue peak. `methods:METHODS.md` tests this after finding two peaks. `linker:PROTOCOL-P.md` still requires 6.5 in both.

**Control and threshold.** Plant 400 objects before star subtraction. Repeat with displaced predictions. Require combined S/N ≥10, each later sector ≥3 and fewer than 0.1 expected false survivors across the pilot.

**Gain.** Approximately 0.25–0.45 magnitudes after allowing for the extra paths tried. The ideal three-sector gain is 0.60.

### 5. Search across physical chip gaps — 5–9 hours

**Input.** S22 and S23 camera 1, chips 3 and 4, calibrated hourly images and their sky-coordinate maps.

**Method.** Search a 250-pixel strip on each side of the shared boundary, following each physical orbit onto the neighbouring chip. Include paths centred in the gap. Search 6–18 pixels/day, beyond Han's six-pixel ceiling.

**Control and threshold.** Plant 400 crossing tracks. Shuffle time blocks while preserving forward motion within each block. Require S/N ≥8, both chips ≥3, and fewer than 0.1 expected false detections in the pilot.

**Gain.** Up to 0.38 magnitudes for equally split tracks. Roughly 35 square degrees of boundary strips per sector receive improved coverage. `lead:search/field.py` processes one chip at a time.

## 3. My bet against a candidate

**C18, S7 1-4 fast.** The original S/N is 8.1, the independent program gets 2.3, and two deep ground nights show nothing.

One cheap test would be to inject 200 objects of its inferred brightness along nearby parallel tracks into the existing independent reduction. If 95% exceed S/N 5 while the candidate remains at 2.3, I would drop it.

I would **not** dismiss A9 yet. However, `linker:STATUS-P.md` records a serious Sector 100 miss despite excellent sensitivity.

## 4. The habit most likely to fool you

**Changing the test until something passes.**

`lead:results/followup/s11peak.md` documents the damage. The May ground result initially had a chance probability of 0.00997. Repeating all four image selections and both source widths on 1,000 displaced copies raised it to **8%**.

That is the difference between exciting evidence and an ordinary accident.

The other major danger is trusting reversed tracks for fast objects. `fable-review:review/reversed/README.md` demonstrates that shuffled forward searches produce substantially more false peaks.

## Reading limits

I read the requested lead documents, main claims and methods notes, selected sections of the methods and survey records, all three Gaia status branches, relevant code and follow-up records, and methodological sections of all seven papers. Gaia's current full-mission result is 534 qualifying objects, all known. I did not inspect every image, JSON record or paper appendix, run searches, or verify archive coverage. All five experiments are proposals.

No files changed. Nothing was pushed or sent.

