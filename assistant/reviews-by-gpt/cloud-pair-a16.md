# A16 (the pair S9 1-3 with S36 1-2) tested in new images

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 16:30 to 17:44 UTC. Task: `tasks/astra/second-round.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again. Mind two limits that the text names itself: the best paths in Sector 64 and in ZTF are not the same path, and no planted object was recovered in ZTF, so the ZTF sum is weak support.

---

C11 and C22 | S9 1-3 and S36 1-2

Both independent image searches support the link. TESS S64 scored 10.57 and ZTF 7.90 in displaced-track noise units. Each beat all 999 shifted searches, giving a corrected conditional rank of 0.002 each. The two winning paths differ. I would retain the pair for joint astrometric follow-up.

Orbit and identity

The standard-mask S9 peak and S36 peak fitted one prograde family, χ² 0.321 for two degrees of freedom in both time directions. At JD TDB 2458556.5 I get heliocentric distance 15.819 au, a = 20.65 au, e = 0.347, i = 45.91° and perihelion 13.49 au. There were 600 initial optimization starts, including 96 retrograde diagnostics. Another 80,028 range and radial-speed trials gave four more fits, all converging to that family. No acceptable retrograde solution emerged. Numerical searches cannot prove uniqueness.

I found no convincing catalogue match. I checked 1,603,985 MPC orbits at both epochs and their own last dates. None matched both epochs. One additional orbit listed only 1996, so I checked all 366 days. Among 27,601 dated orbits meeting survey-d’s distant-object cuts, the nearest at last observation was 2.43° away.

Of 8,869,195 usable isolated MPC positions, only three lay within five propagated standard deviations allowing 3″ measurement scatter. All belonged to P10u6SR, whose velocity differed by 421″/day. I also screened SkyDex, 11,018 OrbitSift v6 positions, Giorgi’s S1, S4 and S5 tables (10.5281/zenodo.25157200) and Han’s 19 objects and candidates. Some SkyDex and all Han comparisons used elements only. Incomplete catalogues and extrapolation remain limitations.

Independent pixels

The synthetic plant scored 12.77 versus −0.36 displaced. Training scores and field injections predict H ≈ 10.06 with assumed colours and phase law. I withheld 40 orbit draws for planting at predicted brightness and half a magnitude fainter. Recovery required a passing maximum within two pixels RMS.

S64 camera 2 CCD 4. After HTTP 503 failures, MAST TESSCut supplied the strip in 17 tiles. I combined 11,187 cadences into 937 bins. Known asteroids (118911), (162393) and (731636) scored 28.4, 45.3 and 56.2. All 40 plants at T ≈ 21.15 and all 40 fainter plants passed and localized. The winning trajectory contributed positively on 26 of 27 days. The central orbit alone scored only 0.14.

ZTF. IRSA yielded 99 difference cutouts from 125 entries within 90 days of either epoch. Quality flags excluded 22 and four downloads still failed. The winning path used 93 images. Raw season scores were 2.90 and 7.51. Of 69 contributing nights, 58 were positive. Neither plant set had a passing, localized recovery. The median nearest template was 2.47″ away. A miss would have been inconclusive. Our score falls just below Han’s stricter ZTF threshold of eight on a related statistic.

The winners differ by 2.87 pixels RMS in S64 and 20.92″ in ZTF. A geometry-only calculation found a training-compatible path within 0.24 pixel and 1.87″ RMS respectively. I did not score that path or refit the pixels jointly.

Trials and sources

Every translation repeated all 1,890 TESS or 29,922 ZTF paths. Including the targets, that totals 31,812,000 evaluations, plus 2,544,960 evaluations for plants. The frozen rule requires both halves positive, score ≥5 and twice the plus-one tail rank ≤0.01. Nearby controls overlap. The rank conditions on this pair and does not cover linker’s 10,305,898 forward pairs.

I used Han et al. (arXiv:2611.18452 §§2.1–2.2, 2.5, 2.7 and Appendix D) for cleaning, weighting, phase and displaced searches, Bernardinelli et al. (arXiv:2109.03758 §2.9) for unused images and Cerati (arXiv:2611.14330v6 §§3.2–3.3) for controls and last-date checks. No DECam search or human review.
