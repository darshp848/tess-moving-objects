# A24: outside review

Written 24 December 2026, about 18:30 to 18:55 UTC, by a reviewer session that did none of the A24 work. The task was to break the claim "confirmed from the ground" (branch `survey-m`, `results/followup/m_pairA*`). I took the image names, times and claimed places first and measured before I read the report. Scripts and logs: `results/records/review_a24/`. Nothing was sent to anyone.

**Verdict: I could not break it.** A star-like source is at the claimed place in my own cutouts of all 14 images. The same sky places are empty on other nights. My own orbit fit to my own places, without TESS, fits 11 nights over 9 years to 0.06 arcsec. The source is also in 23 further DECam exposures that are not among the 14, at the place my orbit gives. No known object matches in the lists I searched today. "Confirmed from the ground" is supported by this review. It is still one object measured by automated sessions only; no astronomer has looked, and nothing was reported to the Minor Planet Center.

## 1. Own cutouts (`cut.py`, `cut.json`, `cut_summary.txt`, `cutouts.png`)
- Route: Legacy Surveys viewer, full DECam CCDs (layers ls-dr10; ls-dr11 for 2023). All 14 claimed images on all 11 nights, plus 3 images of other nights per place (42 in all).
- Star tie: Gaia EDR3 stars (G 17 to 20.8, with proper motion to the image date) as listed in the DR10 catalogue box, 10 to 50 stars per chip for 2014 to 2020, scatter 0.005 to 0.02 arcsec. The two 2023 chips have only 6 and 4 tie stars and an offset of 0.17 and 0.20 arcsec in each axis, which I applied. VizieR did not answer for a direct Gaia query (HTTP 404), so the Gaia stars come through the Legacy catalogue.
- Result: a point-like source in every one of the 14. S/N 6.5 to 17.4 with the noise taken near the source (5.9 for c4d_230731_035208). My place minus the claimed place: at most 0.06 arcsec in either axis; rms 0.02 arcsec.
- Other nights: 42 of 42 images of the same sky place on another night show S/N below 2.5 within 0.6 arcsec. Most are as deep or deeper (5-sigma depth given in `cut_summary.txt`).
- Weak point: c4d_230731_035208 (z, 124 s). My S/N is 2.9 with chip-wide noise and 5.9 with local noise. The claim is 7.7. A second z image of that night that the session did not use (c4d_230731_053605) shows the source at S/N 12.0, so the night stands.
- A plain S/N 5 source within 1.5 arcsec of a random place happens in 3 to 17% of tries in these images (`control_frac_ge_5`). So one image alone proves little. The orbit is the test.

## 2. Own orbit (`orb_a24.py`, `orb_a24.log`, `own_orbit.py` from review_n1: Sun and 8 planets, DE440s, own integrator)
- Fit A, my 14 places only, no TESS, 0.12 arcsec each: chi2 5.8 for 28 numbers and 6 free; rms 0.055 arcsec. A start moved by 0.05 au ends at the same orbit.
- Heliocentric, JD 2458339.5: a 22.2096 +- 0.0010 au, e 0.33095 +- 0.00002, i 30.1295 deg, node 7.9099, peri 16.702, q 14.8593 +- 0.0003, r 18.424. Formal errors. This agrees with the claim (22.2096, 0.33095, 30.1295, 14.859).
- Leave one night out, predict it: all 11 nights within 0.19 arcsec (orbit 1 sigma 0.03 to 0.13).
- Fit of 2014, 2015 and 2016 only (3 nights) predicts 2017 to 0.3 arcsec, 2018 to 0.7, 2020 to 2.5 and 2023 to 8 arcsec, each within about 1 sigma of the orbit error along and across the track. Fit of 2014 to 2017 predicts 2018 to 2023 within 2.1 arcsec. Fit of 2018 to 2023 predicts 2014 to 2017 within 0.7 arcsec.
- TESS (`tess_s1.log`): the ground-only orbit, seen from TESS at the reference day of each sector, against the blind peak. S28 1-2: 0.28 px off. S1 1-1: 1.9 px off (along the track 1.9, across 0.4). S69 1-4: 6.4 px off along the track, 0.2 px across. The motion is 7 to 8 px a day. So the orbit runs through all three peaks across the track; along the track S69 is off by 0.8 day of motion. I did not find out which time the S69 peak place refers to, and I did not reproduce the session's "chi2 4.3 for 7".

## 2b. Exposures not used by the session (`extra.py`, `extra.log`, `extra_summary.txt`)
The rule file of 17:15 lists 54 exposures. 40 are not among the 14. I put my ground-only orbit on each.
- 3 are off the chip, 3 lie on a bright star or galaxy. Of the other 34, 23 show S/N 5 or more at the orbit place (r 6 of 6, i 4 of 4, z 7 of 11, g 6 of 13), the centroid mostly within 0.2 arcsec.
- The misses: z images with depth 20.8 to 22.3 against z 22.2 to 22.5 expected, and g images where the source is near the limit (g about 23.4 to 24). No deep r or i image is empty.
- The three "failed" nights hold the source at the orbit place: 8 November 2018 r S/N 17.8, 18 November 2021 z S/N 11.7, 2 July 2022 g S/N 7.6, each within 0.07 arcsec. They failed the session's rule, not the sky.
- Odd: c4d_150913_011328 (g) gives S/N 3.6 where the depth (24.1) would let about 6 be expected.

## 2c. Brightness against distance (`mags.py`, `mags.log`)
Zero points from DR10 PSF stars on the same chip. Magnitude minus 5 log(r x delta): r 9.97 (13 images, scatter 0.16), i 9.77 (7, scatter 0.13), z 9.39 (8, scatter 0.14), g about 10.9 (5, scatter 0.29, one blended). The source brightens as the orbit says it should from 20.3 to 16.3 au. One outlier: 15 September 2018 r, the first image of the chain, is 0.48 mag faint (3.4 sigma; worst seeing of the set, 1.32 arcsec). The i image two minutes later is normal. I have no zero point for the two 2023 images of the 14.

## 3. Known object? (searched 24 December 2026)
- MPCORB of today (1,603,986 orbits, latest observation 24 December 2026; `known_a24.log`): 22 orbits with a 17.2 to 27.2, e 0.18 to 0.48, i 24.1 to 36.1; none has the node (the nearest are 2010 UU110, node 15.6, i 26.8, and 2010 PL66, node 8.5, i 24.3, peri 96). By two-body place on 5 dates (2014, 2018, 2020, 2023, 2026): the nearest orbit with a above 6 au is 2024 XS15, 0.7 deg away in August 2018 (a 47.6, e 0.89; another orbit). Everything nearer is a main-belt asteroid.
- JPL sb_ident at my measured places, site 807, 0.5 deg box, three dates (2016, 2018, 2023; `jpl_a24.log`): nearest listed object 356, 635 and 374 arcsec away, all moving 10 to 85 arcsec/h. A24 moves 4 to 5.
- MPC isolated tracklet file (8,922,938 lines, latest date 23 December 2026): no observation within 90 arcsec of my orbit at its own time, 2000 to 2026.
- supp.json (30,731 orbits: SkyDex, GCT, Giorgi and others; file of 10:14 UTC; `supp_a24.log`): no match. NSC0300 (Giorgi) has nearly the same plane and size (a 21.8, i 29.89, node 7.72) but e 0.48, and by its elements it is 75 to 108 deg away on the sky on the DECam dates, at 31 au (`nsc0300.log`). Not the same object, if its listed elements are right.
- Not searched by me: MPC observation database by place (MPC checker), Rubin alerts, any list later than the files above.

## 4. Order of rules and results (`push_times.log`, GitHub push record of `survey-m`)
- Rules 6b302115 pushed 17:15:29. First-night result and next places 8d8cb125 pushed 17:18:47. Then 0f9e0424 17:22:55, 4d9a9c41 17:33:27, 7126f40e 17:41:29, result fe88189b 17:53:27. Each commit changes only `m_pairA_rules.txt`. The push record supports the order the session states.
- Not provable from git: when each image was opened. There is no download log in the branch, the image cache is gone, and the measuring code was first committed at 18:13:12, after all results.
- The rule file itself records the change of rule 2 at 17:22 after the look at 8 November 2018. The session counts that night as failed. Correct.
- The 0.2 arcsec errors in the session's fit are too large for these data (chi2 4.7 for 34); the real scatter is 0.06 arcsec. This makes the stated orbit errors about right only because of the 9-year arc. No conclusion changes.

## What I did not check
- The TESS peaks themselves (no TESS pixels opened). The time reference of the S69 peak.
- The session's injections, shifted-region counts and width test.
- Any telescope other than DECam. Any image after July 2023.
- Whether the object is already reported under a designation not yet in MPCORB or the tracklet file.

## Sentences to correct
1. `results/OBJECTS.md` A24, "Independent review: No other session." Now: one outside review, 24 December 2026, own cutouts, own orbit; not broken.
2. Same row, "S/N 7.7 to 18.6": c4d_230731_035208 is weaker in my measurement (S/N 5.9 local noise, 2.9 chip-wide noise).
3. Same row, "Failed: 8 November 2018, 18 November 2021, 2 July 2022": add that all three hold the source at the orbit place (S/N 17.8, 11.7, 7.6).
4. Same row, "One orbit: chi2 4.3 for 7" for TESS: add that a ground-only orbit passes S28 within 0.3 px and S1 within 2 px, and is 6.4 px along the track from the S69 peak place at the sector reference day (not explained).
5. `m_pairA.md`: errors of 0.2 arcsec per place should read 0.06 arcsec measured scatter.
6. The magnitude line could add: r minus 5 log(r delta) = 9.97, constant to 0.16 mag over 2014 to 2018.

## Note by the lead, added after the review
The offsets along the track in S1 and S69 come from the time. The places of our peaks hold at the reference time of each field (`tref`): BTJD 1339.251 in S1 and 3196.258 in S69. The review used 1339.5 and 3195.5. Moving its orbit place by its own motion to those times (0.249 day at 7.32 px/day, 0.758 day at 8.38 px/day) leaves 0.1 px along the track in S1 and 0.1 px in S69 (0.4 and 0.2 px across). With 0.3 px in S28, the orbit from ground images alone passes all three blind TESS peaks within about 0.4 px.
