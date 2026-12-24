# Independent review — six things worth trying

**The most important finding is a likely identification of one of your supposedly unidentified objects.** The most promising technical improvement is better subtraction of the TESS background.

I read the claim log through #80, advice, methods, survey progress files, task assignments, follow-up records and relevant search code. The final SURVEY reports were not yet present. I independently calculated two orbits and detector-gap geometry, and checked published papers and archive documentation. I did not remeasure astronomical images. All runtimes below are estimates. Nothing was changed or submitted.

## 1. S13 1-3 probably includes MIT’s TESS TNO-9

**Severity — Would change a conclusion.**

The second slow peak, x=995, has eight DECam nights. Its reported orbit initially looks different from MIT’s because the two groups use different reference frames.

I propagated the repository’s position and velocity to MIT’s reference date, using the repository’s planetary positions and an independent numerical integrator.

| Orbital quantity | My calculation | Han et al. (2026) |
|---|---:|---:|
| Semimajor axis, au | 39.218 | 39.22 |
| Eccentricity | 0.23987 | 0.2394 |
| Inclination | 16.7029° | 16.702° |
| Distance, July 2023 | 31.001 | 31.0 |
| Distance, July 2025 | 31.308 | 31.3 |

Even the unusually extensive April–June 2025 DECam coverage agrees with MIT’s observing record.

Evidence — `fable-followup-2:results/followup/s0013_1_3_995_1995.md:9–17,51` and [Han et al. 2026, Tables 1, 3 and 4](https://arxiv.org/pdf/2611.18452).

**Deciding test:** Predict the exact detector tracks in sectors 67 and 94 and recover both. Check MIT’s 40 DECam exposures on three nights. Published coordinates are missing, so identity remains formally open.

Allow 30–60 minutes. First validate the conversion on TNO-8. I independently obtained 43.950 au and 25.909° for S7 x=336, against MIT’s 43.943 and 25.903°. That identification holds very well.

## 2. Search two overlooked public archives

**Severity — Would change a conclusion.**

I found no substantive search of either archive in the branches checked.

| Archive | Single-image depth | Historical coverage |
|---|---:|---|
| Catalina Mount Lemmon | V 21.5 | 2020 onward |
| Spacewatch 0.9 m | V 21.7 | 2003–2016 |

Use [CATCH](https://catch.astro.umd.edu/), select **Fixed Target**, enter predicted coordinates and date intervals, select the survey, and retrieve cutouts. No account required. Recalculate the position at each exposure.

Sources — [Seaman et al. 2022](https://sbn.psi.edu/pds/resource/css.html), [Brucker et al. 2024](https://sbn.psi.edu/pds/resource/sw.html), [CATCH coverage](https://catch.astro.umd.edu/about), [Catalina specifications](https://catalina.lpl.arizona.edu/telescopes).

Twenty-eight equally good Spacewatch exposures could theoretically reach magnitude 23.5. Coverage, crowding and orbit uncertainty may defeat that gain.

**First test:** Recover 2006 UX184 blindly from predicted cutouts. Then try signal 4 and S7 x=784. Allow 30–120 minutes per object. I have not established actual coverage.

## 3. Settle the remaining weak candidates with targeted tests

**Severity — Would change a conclusion.**

| Candidate | Single most decisive test |
|---|---|
| Signal 4 | Repeat all 16 usable Pan-STARRS nights at the position predicted independently by ZTF, without moving to the brightest nearby pixel. Compare with equally crowded, catalogue-empty controls. |
| S2 1-3 fast | Inject artificial point sources following the fitted orbit into its actual TESS and ZTF backgrounds. Test whether processing alone reproduces the displaced, broadened image. |
| S11 1-4 | Inject the proposed backward orbit into Sector 37 and explicitly search backward trajectories. The planned standard search initially generates forward trajectories only. |
| S13 1-3 | For x=1528, jointly stack the four inaccessible-from-cloud July 2018 DECam exposures along the allowed orbits. The other two slow peaks already have strong ground evidence. |
| S7 1-4 | For x=784, use the new Catalina archive test above. Its ZTF confirmation needed three versions of the rule. |

Evidence — `archive-hunt:results/archive/RULES.txt:187–191`, `lead:results/followup/s2peak_rules.txt:23–36`, `lead:search/geom.py:98–107`, `fable-followup-2:results/followup/s0013_1_3_1528_1959_rules_G.txt:46–53`, `survey-e:results/followup/s0007_784_1742.md:5,47–54`.

Signal 4’s independent ZTF detection holds. S2’s later TESS detection holds, but a tail remains unproved.

Use 2018 RR2 and 2021 CK46 as controls. Allow 15–90 minutes each. Incorrect brightness assumptions can make a negative result inconclusive. [Bernardinelli et al. 2020](https://iopscience.iop.org/article/10.3847/1538-4365/ab6bd8) support confirmation using independent images below their individual detection limits.

## 4. Model detector straps explicitly

**Severity — Worth fixing.**

At 1–2 pixels/day the pipeline retains only 25–28% of injected flux. Recovery depth deteriorates by about 0.6 magnitude. These are different measures of loss. Finer tracking grids offer little at tested fast speeds.

Evidence — `methods:METHODS.md:130,267,442` and `lead:PROTOCOL.md:65`.

[Ridden-Harper et al. 2021](https://arxiv.org/pdf/2111.15006) show that straps multiply scattered background. Fit that response per column, then subtract a Gaia star model adjusted for measured pointing drift before the existing subtraction.

Test 200 slow injections crossing straps against 200 elsewhere, including reversed tracks. Allow two hours. Stop if recovery fails to improve at equal false-alarm counts. Existing subtraction may already remove most of the effect.

## 5. Search across detector gaps

**Severity — Worth fixing.**

I measured a 117-pixel gap between Sector 23 camera 1 detectors 3 and 4 from their saved image headers. At 12 pixels/day, an object can spend approximately eight days visible on each side while missing the survey midpoint entirely.

`lead:PROTOCOL.md:32–35` excludes this population.

Combine both detectors’ weighted measurements along one orbit. Start with artificial gap-crossing objects at 10–14 pixels/day. Allow two hours. Short arcs and edge artifacts may overwhelm the gain. This extends [Han et al. 2026](https://arxiv.org/pdf/2611.18452), whose search stopped at six pixels/day.

**I would start immediately with the S13/TNO-9 identification.** The numerical agreement is exceptional, and settling it could prevent claiming an already published object.