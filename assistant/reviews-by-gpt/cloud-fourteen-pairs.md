# Fourteen pairs of TESS signals, one by one

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 16:31 to 17:17 UTC. Task: `tasks/astra/second-round.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again. F is the number of chance pairs expected in the whole search that are at least as strong. N2, N4 and so on are the names in `STATUS-P.md` on branch `linker`; N4 is A15.

---

TESS links · 16:09 UTC, 24 December 2026

Controls first. Synthetic position error was under 2×10⁻⁹ au. A 30″/day error raised χ² to 3,434. I recovered Han Candidate-1 at 33.75 au (χ² 1.14) and A7 at 20.56 au (χ² 1.00). 2003 VS2 matched within 0.0014° at both TESS dates and 0.0225° at last observation.

I fitted both sky tracks with planetary gravity and light time (Han 2611.18452 §§2.4,2.6). I found no convincing designated match among 27,670 distant MPCORB orbits screened at both epochs and each orbit’s last date (Cerati 2611.14330v6 §3.3). I checked comets, isolated tracklets, released OrbitSift positions and SkyDex/Giorgi lists. Some phases and positions remain unavailable.

Ranked by follow-up value. Fits give heliocentric a/e/i (au/degrees). F estimates chance links per survey matching or exceeding the weaker peak’s strength. I ran 250 shifted surveys for z≥7.18 and 25 for z≥6.5. Removing repeated pairings lowers F to 0.048 for N2 and 0.004 for N4, possibly too far. Uniform shifts miss clustering. Original c3-based counts were zero for N2 (95% Poisson upper limit 0.75) and 2.5 for N4. Neither F nor c3 gives individual odds. Third-field area counts follow Bernardinelli 1909.01478 Eq. 16.

Tests give zero-based TESS midsector pixels or sky coordinates in degrees ± half-widths. TESS S/N scales with distance and available depths. No other searched fields covered the motion. I fetched all branches at 16:32 and 16:46 UTC. HTTP 503 stopped ZTF, fresh TESS strips and later updates. Partial S46 control reached only 1.9. No miss had validated completeness.

1. S6/S34 (203,1339)/(286,1829) — N2. 12.18/.371/19.78, F 0.52. Both compact, all bins positive. I recovered MPC tracklet S027039 in three November 2013 W84 images at S/N 7.7–9.0. Across 14 pairs, 173/5,000 rotations matched any tracklet. October 2013 gave 1.2 and November 8 had a static contaminant. An exploratory 2014 DECam stack reached 10.13, beating 1,000 shifted searches. Seven ground positions fit within 0.31″, but omitting 2013 misses it by 1.6″. Strong lead, though 2013 guided the search.
S45 4-2 fast (1728,1337)±3, S/N 6.2. Previously slow only.

2. S20/S60 slow (683,334)/(1181,1404) — N4. 62.16/.555/38.52, F 0.32. Three sharp peaks. S47 1-2 landed 1.7 pixels from prediction at 10.44, with 0.0039 expected in the padded box. Three-sector χ² is 1.78.
Maunakea 2027-01-08 10 UTC (127.59036,+35.97475)±4′, S/N 33 assuming r=24 at 5σ.

3. S1/S28 A (1338,471). 22.68/.357/30.14, F 0.50. Compact, with uneven S28 odd/even scores of 8.2/4.0. NSC0300 misses by 90°. Plausible.
S69 1-4 (1025,1660)±(106,64), S/N 13.5.

4. S17/S43 — A2. 33.93/.387/38.70, F 0.58 (fast duplicate 0.63). Compact. Five DECam positions fit within 0.10″.
S57 1-4 (1198,202)±3, S/N 7.3.

5. S6/S33 — A6. 20.02/.336/18.95, F 23.16. Compact S6, eight positive S33 bins without picture. Tracklet C1M76NP fits. Crowded S46 gives 11.42, motion within 0.02 pixel/day despite 0.41 expected box coincidences.
S45 2-4 (775,1829)±(3,6), S/N 8.8.

6. S19/S73 — A7. 27.50/.352/31.51, F 0.25. Slightly elongated. S59 within 1.7 pixels, rejected blind, forced 8.3. LA10352 and C1M26YP fit.
Maunakea as above (106.91461,+32.49741)±30″, S/N 39.

7. S13/S27 — Candidate-1. 61.09/.502/18.58, F 0.33. Compact. Predicted both Han chips correctly. Reported forced S67/94/105 scores 12.2/10.9/12.6.
Blind S67 1-3 (1337,1865)±3, S/N 8.4.

8. S1/S28 (81,1340). 42.04/.045/22.69, F 0.028. Clean. S68 recovered at 14.92 (0.0027 expected). Han TNO-4 fits. GCT0112 misses by over 116°.
S95 1-2 (1749,1374)±3, S/N 14.6.

9. S1/S28 C (1612,1786). 41.21/.407/21.67, F 0.71. Pointlike, S28 half off-chip. Probable Han TNO-11. GCT0331 phase unavailable.
S69 1-1 (1864,1686)±(90,24), S/N 6.7.

10. S1/S28 B (682,604). 612/.962/56.21, F 1.2. Doubtful. Diagonal double, S28 picture absent, 30% unbound draws.
S92 4-2 (1197,522)±(97,76), S/N 4.6.

11. S7/S73 (301,25)/(1694,877). Poorly constrained 609/.970/138.25, F 9.36. Probably wrong. Elongated edge peak. S73 lacks picture, curvature implies 13.9 versus fitted 17.9 au.
S60 1-3 retrograde (1706,190)±20, S/N 9.6.

12. S8/S36. 19.66/.651/28.76, F 17.0. Probably wrong. No pictures, opposite halves dominate, 1.68-pixel discrepancy.
ZTF MJD 58529±45 (140.68447,+7.67369)±105″ moving, S/N 7.7 assuming 50 frames reaching r=20.5, availability unchecked.

13. S2/S59. 10.20/.362/26.29, F 64.36. Probably wrong. No pictures. Crossing 2009 SF61 could supply two S/N units.
S42 4-4 (1756,1163)±(36,46), S/N 7.9.

14. S6/S43. 10.94/.570/43.67, F 2.44. Reject. Shares A6’s S6 peak. S43 lacks picture, two negative bins. No compatible S33 1-4 peak at expected 13.6.
S44 3-2 (915,1348)±17, S/N 8.3.

Code, rules and measurements
