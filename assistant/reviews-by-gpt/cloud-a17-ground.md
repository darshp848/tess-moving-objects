# A17 on nights that nobody had used

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 17:51 to 18:50 UTC. Task: prompt in the chat. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again. Mind that the narrower search, the one that passed, starts from an orbit that already uses the 2013 and 2014 places.

---

Verdict — A17 (N2) is a strong physical link. One Centaur orbit explains TESS, S027039 and the 2014 images. The strongest evidence is the predicted motion in previously unused images. The wide TESS-only search failed the 1% threshold.

TESS-only predictions

After fetching all branches, I followed Han et al. (arXiv 2611.18452, §§2.4, 2.6) to fit the S6 and S34 positions and rates plus the reported S45 4-2 forced position. Six full-frame headers place the middle bin at BTJD 2537.76991. I used no S45 rate or ground astrometry. The fit gives a = 12.175 au, e = 0.37044 and i = 19.782°.

The nightly table and individual exposures give positions, rates, error ellipses and approximate brightness. I found 150 possible UTC dates across NOIRLab, CFHT, Pan-STARRS and Legacy Surveys. These include edges and shallow visits. I counted no Legacy coadd as a separate night. Archive gaps and partial footprints preclude a completeness claim.

The synthetic orbit returned χ² ≈ 0, rising to 1,525 for a 25-pixel error. I first recovered S027039 in all three November 2013 images at 8.8–9.9σ. Image σ measures local filter scatter.

Unused nights

Under rules written before testing, I scored 112 exposures on 50 dates and planted 65,736 trailed sources at three brightnesses. Only 22 allowed testing the full TESS-only 3σ ellipse. The narrower search using seven published ground positions covered 110. I repeated both searches on 10,000 displaced tracks, maximizing over positions and bands each night. Neither single best night passed. For the third-strongest night, 27.6% of wide controls matched the data. The narrower search reached 25.1σ. Eleven displaced sets matched that, giving 0.48% after four tests.

CFHT on 2015 October 6 gave 10.5 and 9.2σ. DECam on 2017 December 21 gave 34.6σ, with 194/200 plants recovered half a magnitude fainter than predicted. On 2019 February 3 two exposures gave 25.1 and 23.2σ.

I froze an orbit including later detections before testing ten reserved images at fixed positions. On 2021 March 10 the source moved 3.92″ west and 3.96″ north in 31.5 minutes, against 3.98″ and 4.00″ predicted. Filter scores reached 27.4σ that night, 11.0 and 11.9σ on 2022 January 27–28 and 8.6σ on 2023 May 14. One of 10,000 shifted sets matched the second-best night. The five-test adjusted estimate is 0.10%. The tests overlap. Do not multiply their probabilities.

No clean miss reached 95% recovery at the faint setting. In 13 comparisons, seven science images and one other-night control exceeded 6σ. I rejected that September 2013 candidate and the 2021 March 11 signal with contaminated reference pixels. The 2021 March 31 and 2019 November 13 misses had only 4% and 2% faint recovery. The three 2026 exposures scored 3.2–4.9σ and recovered no faint plants. The exploratory 2012 sum reached 6.24σ, with 48/8,297 valid controls as high.

Chance and orbit consistency

S45 reduced the S027039 prediction error from 963″ to 157″ (1.05σ). Following Bernardinelli et al. (arXiv 1909.01478, Eq. 16), I estimated accidental overlaps across 2,130,066 tracklets. In 50,000 two-dimensional shifts the original screen matched A17 1.47% of the time, 4.07% using a tangent-plane gate. Across 14 targets the original screen gave 9.20%. Adding S45 gave 0.61% for A17. Longitude-only shifts missed this risk (0/5,000). A linearized six-parameter refit with 0.30″ centering errors left 117/50,000 unrelated fits (0.234%) originally and 25/50,000 (0.050%) with S45. Only 12 and nine distinct neighbors entered those screens. These rates depend strongly on assumed errors and give no posterior odds.

With 0.20″ shared nightly errors plus centroid noise, TESS and the seven old positions give χ² = 7.50 for 18 degrees of freedom. Leaving out 2013 gives a 1.71″ miss (1.07σ). Fitting TESS and 21 later positions without either old year predicts every 2013 point within 0.22″ and every 2014 point within 0.50″. The old positions helped define the search windows, so this checks consistency.

The extended orbit gives a ≈ 12.1566 au, e ≈ 0.36960 and i ≈ 19.783°. Two 2023 peaks missed the initial 1″ cut but lie within 0.18″ of this orbit. Including them changes χ² from 14.42/60 to 15.31/64. Selection and conservative errors help explain the low residuals.

Report · Rules, code, image checks and trial ledger
