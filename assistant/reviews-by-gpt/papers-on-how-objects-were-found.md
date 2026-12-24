Checked against the papers and first-hand accounts available on **24 December 2026**. The biggest updates are that Jongma’s Neptune Trojan now has a designation, OrbitSift has substantially revised its catalogue, and 2010 WD81 has an official discovery circular.

## People and ordinary software

1. **RIGHT — Pluto.** Tombaugh visually compared photographs taken on January 23 and 29, 1930, using a blink comparator, then checked a January 21 photograph to rule out misleading images and photographic defects. [Lowell Observatory, Discovery](https://collectionslowellobservatory.omeka.net/exhibits/show/pluto/the-discovery) · [Cambridge University Press, p. 9](https://assets.cambridge.org/052180/0196/excerpt/0521800196_excerpt.pdf)

2. **PARTLY — Sedna.** The discovery used three images spanning 3.1 hours, followed by additional observations and searches of older photographs. The researchers assessed accidental matches, sometimes qualitatively, and rejected a 1991 match with an estimated 3% chance of coincidence. [Brown et al., §§1–2](https://arxiv.org/pdf/astro-ph/0404456)

3. **PARTLY — Dark Energy Survey.** There were 817 accepted objects, including 815 trans-Neptunian objects, with at least seven nights of observations and visual checks by three authors. The acceptance rule was nine or more nights or a combined signal-to-noise ratio above \(1.2\sqrt{N}\) in images from nights excluded from the original orbit calculation, alongside earlier quality checks. [Bernardinelli et al., §§2.8–2.9, 4 and Figure 6](https://arxiv.org/pdf/2109.03758)

4. **RIGHT — Interstellar comets.** Amateur astronomer Gennady Borisov discovered 2I on August 30, 2019, and the automated ATLAS survey reported 3I on July 1, 2025. [NASA, 2I In Depth](https://science.nasa.gov/solar-system/comets/2i-borisov/) · [NASA, 3I Discovery](https://science.nasa.gov/solar-system/comets/3i-atlas/3i-atlas-facts-and-faqs/) · [ATLAS project overview](https://atlas.fallingstar.com/)

5. **RIGHT — Saturn’s moons.** This paper reports **64 new moons**, found by shifting and combining images, with 31 candidates from July 2019 still unlinked. The **128** belong to a separate discovery announcement following additional observations in 2023. [Ashton et al., §§II–III](https://arxiv.org/html/2503.07081) · [UBC discovery announcement](https://science.ubc.ca/news/march-12-2025/saturn-still-reigns-supreme-moon-king-128-new-moons)

6. **RIGHT — Gaia BH3.** Researchers found the black hole while checking preliminary Gaia orbital results, estimated its mass at 32.7 times the Sun’s, and confirmed the orbit using independent ground-based velocity measurements. [Gaia Collaboration, §2.3, Figure 3 and Table C.1](https://arxiv.org/pdf/2404.10486)

7. **RIGHT — Hanny’s Voorwerp and PH1b.** Galaxy Zoo volunteer Hanny van Arkel spotted the former, and Planet Hunters volunteers identified the latter before professional follow-up. [NASA, Hanny’s Voorwerp explanation](https://science.nasa.gov/image-article/apod-2011-february-10-hannys-voorwerp/) · [JPL, PH1 discovery](https://www.jpl.nasa.gov/news/citizens-discover-four-star-planet-with-nasas-kepler/)

## Machine learning

8. **PARTLY — Kepler-90 i and Kepler-80 g.** The researchers ran their own more sensitive search on Kepler brightness measurements, then used the network to rank the resulting signals. They statistically validated both planets without measuring their masses. [Shallue and Vanderburg, §§6.1–6.5](https://arxiv.org/pdf/1712.05044)

9. **RIGHT — SN 2023tyk.** Several connected systems automatically detected the supernova, requested observations, classified its spectrum and publicly reported it without human intervention during that sequence. The authors present it as the first such event. [Rehemtulla et al., §§I, V.1 and VI](https://arxiv.org/html/2401.15167)

10. **RIGHT — DEEP.** The survey reported 110 objects beyond Neptune, 105 apparently new, and human reviewers rejected roughly half the candidates surviving the neural network. They also mistakenly accepted 350 of 6,973 reverse-direction candidates, which could not represent genuine trans-Neptunian objects in this search. [DEEP paper, abstract, §§3 and 4.1](https://arxiv.org/pdf/2310.03678)

11. **RIGHT — New Horizons/Subaru.** The survey reported 239 objects observed on multiple nights, while its neural networks typically reduced false candidates by a factor of 500–1,000 at the cost of about 0.2 magnitude in sensitivity. [Survey paper, §§III.3 and IV](https://arxiv.org/html/2407.21142)

12. **RIGHT — Hubble Asteroid Hunter.** Volunteers and machine learning identified 1,701 asteroid trails, of which 670 matched 454 known objects. The remaining 1,031 trails do not automatically represent 1,031 new asteroids. [Kruk et al., abstract](https://arxiv.org/abs/2202.00246)

13. **RIGHT — Powell’s TESS network.** The network found tracks absent from its known-asteroid reference data, but the authors explicitly left confirmation of new objects to future work. [Powell et al., §VII and Figures 10–11](https://arxiv.org/html/2605.12391)

14. **RIGHT — Gravitational lens contest.** The best networks scored 0.98 and human inspection scored 0.89 on simulated ground-based images using AUROC, a measure of how well a method separates genuine lenses from other images. These are not percentages of correct discoveries. [Metcalf et al., §§3, 4.1.1 and Table 3](https://arxiv.org/pdf/1802.03609)

15. **RIGHT — AresGW.** The authors reported eight new gravitational-wave candidates, each assigned greater than 50% probability of having an astronomical origin. Their combined expected number of genuine events was 5.94. [Koloniari et al., §I and Table 7](https://arxiv.org/html/2407.07820)

## Language-model agents

16. **RIGHT — Jongma’s Neptune Trojan.** Jongma designed and verified the investigation, Claude wrote and ran the software and drafted the paper, and ChatGPT reviewed it. The 88 positions, 54 nights, 2008–2025 coverage and November 9 submission are correct, and Cerati subsequently identified it as **2026 WM7** following observations at Sormano, although I could not verify a dedicated MPEC number. [Jongma, §§I–II and acknowledgements](https://arxiv.org/html/2611.16046) · [Cerati v6, §VI.1](https://arxiv.org/html/2611.14330v6) · [Sormano circular index](https://sbnmpc.astro.umd.edu/mpecwatch/byStation/station_587.html)

17. **PARTLY — OrbitSift.** Version 6, dated December 22, reports **498 objects, 75 subsequently designated and 423 remaining candidates**, replacing the earlier 401 figure. The AI image verdicts, zero of 110 blind controls passing and absence of an overall false-object estimate are correct, although some production reviews were not blind. [Cerati v6, abstract, §§III.2, IV.6, V.4 and VIII.3](https://arxiv.org/html/2611.14330v6)

18. **RIGHT — Han’s TESS search.** Eleven objects were independently recovered in ground-based archives, while eight remained candidates. The described detection method uses image stacking, numerical tests and orbital calculations, with Claude and Codex assisting with software, figures and writing. [Han et al., §§2–3, Tables 1–4 and acknowledgements](https://arxiv.org/pdf/2611.18452)

19. **RIGHT — 2010 WD81.** Nolan Koblischke and Han’s MIT team independently found the same object, called TESS TNO-2, with Claude choosing search fields, developing software and recovering it across several surveys under Koblischke’s direction. Koblischke consulted astronomers, checked an unused Subaru image, submitted measurements and was invited to co-author Han’s paper after combining observations improved orbital precision fourfold. [Anthropic, How Claude searched and One paper, two independent discoveries](https://www.anthropic.com/research/new-dwarf-planet-hidden-in-public-data) · [Han, Table 1](https://arxiv.org/pdf/2611.18452) · **[MPEC 2026-X162, December 10, confirmed in the circular index, row 36](https://sbnmpc.astro.umd.edu/mpecwatch/byStation/station_C57.html)**

20. **PARTLY — Lossfunk and 2026 LO4.** Claude helped correctly establish that the asteroid shares Venus’s orbit, but Sheppard’s discovery team had already established this months earlier, before its paper became publicly available. Lossfunk contacted the discoverers, corrected its novelty claim, credited earlier archival observers and documented its own missed images and incorrect detector-coverage calculation. [Lossfunk, December 3 update and Credits](https://github.com/Lossfunk/lo4-discovery) · [Sheppard et al., §§II–IV](https://arxiv.org/html/2612.00135)

21. **RIGHT — Rice and Laughlin.** Their 2020 paper listed 17 candidates, and independent observers failed to recover two down to approximately magnitude 23. Those two could have been fainter than predicted or false detections, and the result does not settle the other fifteen. [Original paper, Table 2](https://arxiv.org/pdf/2010.13791) · [Follow-up paper, abstract](https://arxiv.org/abs/2204.02230)

22. **RIGHT — Eldridge et al.** Unassisted agents reported spurious findings in 18 of 28 sessions in the first study and 21 of 28 in the replication. These were experiments using artificial financial datasets containing no genuine signal, so the figures cannot directly establish astronomy error rates. [Eldridge et al., §3, Studies 1–2 and Appendix F](https://arxiv.org/html/2612.15333)

23. **RIGHT — Zhou.** Of 65 deliberately introduced software defects, 47 survived automatic checks and one also survived review by another provider’s model. The reviewer additionally rejected 40 of 69 genuinely correct changes. [Zhou, §5.2 and Table 4](https://arxiv.org/html/2611.05251)

## A. Important missing cases

24. **2017 HT119 — A successful Claude-assisted discovery.** Joshua Wolk’s team reports that Claude identified an orbit-calculation bug, enabling recovery in thirteen older images spanning six years. Astronomer Mario Jurić verified the finding, and the Minor Planet Center subsequently assigned a designation, although dwarf-planet status remains uncertain. [Wolk’s discovery account and December 11 update](https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate)

25. **2022 TW58 — A second designated object.** The same team found another large distant object by searching Rubin images that lacked the reference photographs needed for normal processing. Wolk reports that it also received an official designation. [Wolk, December 11 update](https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate)

26. **2014 XU61 — Independent telescope confirmation.** OrbitSift candidate GCT0084 was recovered by Larry Wasserman using the Lowell Discovery Telescope on December 8, extending the observations across twelve years. It subsequently received designation 2014 XU61 and MPEC 2026-Y06. [Cerati v6, §VI.2](https://arxiv.org/html/2611.14330v6)

27. **GCT0468 — An incorrect connection between observations.** Cerati withdrew this candidate when its supposed 2019 positions could not be confirmed. The 2021 observations were later connected to different 2019 observations under GCT0581, producing a revised orbit that remained unsubmitted at publication. [Cerati v6, §§V and X](https://arxiv.org/html/2611.14330v6)

28. **KIC 5689121 and KIC 6691030 — Independent recovery without confirmation.** Kevin Bond’s Codex-assisted search found two possible planets whose brightness signals a SETI Institute astronomer independently recovered. Their physical cause remained unresolved in the published account. [OpenAI, search results and What does it take to confirm a planet?](https://openai.com/index/searching-for-distant-planets-with-astra/)

## B. Three lessons for your slow-moving signals

29. **Predict where the object should appear in data you have never examined.** Fit an orbit, record the predicted position and uncertainty, then check an independent telescope archive or obtain fresh observations. A successful prediction provides much stronger evidence than repeatedly improving the original detection. [Han, §§2.4–2.5](https://arxiv.org/pdf/2611.18452) · [Koblischke’s Subaru confirmation](https://www.anthropic.com/research/new-dwarf-planet-hidden-in-public-data)

30. **Measure how easily your entire search can fool you.** Plant artificial objects, run physically impossible reverse-motion searches, mix controls blindly with genuine candidates and establish acceptance rules before examining the results. Even experienced human reviewers accepted about 5% of DEEP’s reverse-motion candidates. [DEEP, §§3–4.1](https://arxiv.org/pdf/2310.03678) · [OrbitSift, §§III–IV](https://arxiv.org/html/2611.14330v6)

31. **Keep detection, confirmation and discovery credit separate.** Preserve the original images, measurements, software and dated predictions, check known-object records and independent searches, and submit credible positions to the Minor Planet Center. A real object can have an incorrect orbit, and a correct scientific finding can already be known. [Lossfunk’s corrections](https://github.com/Lossfunk/lo4-discovery) · [Cerati v6, §§V–VI](https://arxiv.org/html/2611.14330v6)

**My recommendation:** With only a few promising signals, prioritize independent archival recovery and blind false-positive tests before investing in more sophisticated AI. Those two checks would most directly establish whether you have something real.