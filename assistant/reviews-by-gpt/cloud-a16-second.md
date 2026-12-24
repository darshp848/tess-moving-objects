# A16 measured again by a second GPT session

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 19:09 to 19:40 UTC. Task: prompt in the chat. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again. This session was told the two exposure numbers, but not the places.

---

Verdict — A16 (N3) passes the two requested DECam tests. One nonpersistent source in each image fits a single orbit with the TESS-only state. A third image shows the predicted motion on 14 February 2019. Neither additional night yielded a clean recovery. The January 2024 miss in particular weakens the case for a consistently bright object. I would report a supported two-night association, with the extension to 2024 unconfirmed.

Download a16.zip — 4.69 MB · REPORT.md · Search ellipses · Motion and control images

The archive includes the measurements, FITS stamps, frozen rules, orbital fits, planted-source tests and reproduction scripts. A fresh replay reproduced all 22 chip catalogues and 79 fixed-sky checks.

Predictions made before looking

I used only the N3 state, covariance and ephemeris from linker commit ef905ed and the supplied exposure numbers as target information. I recorded the rule and predictions at 19:11:58 UTC on 24 December 2026 before retrieving the target pixels. The local hash records and separate follow-up forecasts are in the archive.

A takes the JSON epoch JD 2458556.414125374 TDB literally. B follows the CSV. Assigning the identical state to JD 2458556.5 reproduces all 182 CSV directions to within 0.019″ per coordinate. I used the interpolated CSV offset for the first search and that alternative epoch for the B fits. The timing ambiguity moves the two primary forecasts by 5.5″ and 6.8″. I tested both separately. The files alone do not resolve which epoch the TESS fit intended.

I integrated N3 under solar and eight-planet gravity using DE440s, included light time and CTIO parallax, and propagated the full covariance. Centers are ICRF degrees at UTC mid-exposure. Ellipses give 1σ semiaxes in arcseconds and position angle east of north. The first two rows use the same ellipse for A and B. The last four forecasts use only TESS and the requested pair.

Exposure · UTC A RA, Dec B RA, Dec A axes @ PA B axes @ PA
823219 · 2019-02-14 07:41:53 170.2424324, −13.0532444 170.2418253, −13.0518402 6.125 × 4.104 @ 118.8° same
1195022 · 2023-04-16 06:20:50 180.0143611, −39.3524248 180.0132720, −39.3507212 3.191 × 2.679 @ 168.0° same
978909 · 2021-03-30 05:24:27 173.4188682, −25.5756893 173.4177148, −25.5739283 3.953 × 1.286 @ 157.2° 3.955 × 1.284 @ 157.3°
1272120 · 2024-01-29 05:51:59 190.4414201, −45.2418126 190.4494135, −45.2440078 12.429 × 2.440 @ 104.9° 12.430 × 2.445 @ 104.9°
823198 · 2019-02-14 06:59:48 170.2427516, −13.0519341 170.2427527, −13.0519341 0.077 × 0.077 effectively circular
823220 · 2019-02-14 07:44:01 170.2411975, −13.0519996 170.2411975, −13.0519993 0.077 × 0.077 effectively circular
Rule and measurements

I searched the union of the 3σ ellipses, retained the 3–4σ annulus separately, and used 4σ including centroid error for follow-ups. I seeded local maxima above 4.35σ. Peaks had to reach matched-filter S/N ≥5, geometric FWHM 0.60–1.55 times the stellar width and axis ratio <2.2. I required ≥50% plant recovery at the reference brightness and two separate, sufficiently deep comparison dates with absolute forced S/N <3.5. A stellar counterpart within 0.7″ at ≥5σ or repeated centered light at ≥3.5σ flagged persistence.

I fitted independent affine corrections to Gaia DR3 with proper motion and parallax. The requested 90 s images on N28 and S24 gave 94 and 325 stars with 0.032″ and 0.035″ per-axis RMS. Median offsets for withheld Gaia stars were 0.038″ and 0.046″. Estimated per-axis errors for the selected sources are 0.077″ and 0.064″. A separate empirical PSF fit shifted each by less than 0.013″. Magnitudes use Pan-STARRS1 or Gaia XP synthetic Sloan stars. Allow roughly 0.1–0.3 mag systematic uncertainty, especially for the five-star r calibration. S/N uses the sky dispersion. Bright flagged rows have unreliable flux and S/N.

Every passing peak is below. Width is FWHM in arcseconds. ρ gives the normalized distances under A and B. The two rows numbered 3 in the requested images are annulus controls. Fixed means a counterpart recurs at the same coordinates. Flags are from the subsequent archive mask check.

Exposure·source RA ° Dec ° S/N Width Mag ρ A/B Result
823219·1 170.2412726 −13.0519963 12.94 1.20 g 22.86 1.05/0.42 clean
823219·2 170.2430620 −13.0487275 47.88 1.27 g 21.44 3.85/2.91 fixed
823219·3 170.2422799 −13.0569101 10.86 1.58 g 23.05 3.04/4.07 fixed
1195022·1 180.0134969 −39.3503517 19.12 1.35 r 21.85 2.46/0.49 clean
1195022·2 180.0164979 −39.3522484 311.81 1.34 r 18.82 2.23/3.64 fixed, flagged
1195022·3 180.0174876 −39.3536932 9.75 1.13 r 22.58 3.44/5.32 fixed
823198·1 170.2427081 −13.0519410 10.02 1.54 g 23.04 1.14/1.17 clean
978909·1 173.4185534 −25.5765783 10.90 1.17 i 21.87 1.81/2.65 fixed
978909·2 173.4179258 −25.5761697 10.05 1.27 i 21.96 2.71/2.74 fixed
1272120·1 190.4403180 −45.2413336 9.09 1.21 i 21.91 0.46/2.42 fixed
1272120·2 190.4485900 −45.2446308 6222.85 1.18 i 14.82 2.65/1.11 fixed, flagged
1272120·3 190.4349779 −45.2420346 29.08 0.98 i 20.65 2.39/3.17 fixed
1272120·4 190.4297864 −45.2382165 21.99 1.00 i 20.95 3.26/5.24 fixed
1272120·5 190.4354731 −45.2385476 6.22 0.85 i 22.32 3.37/5.13 fixed
1272120·6 190.4424847 −45.2449089 9.05 0.82 i 21.92 4.15/3.39 fixed
1272120·7 190.4278639 −45.2406812 33.43 1.02 i 20.50 3.41/4.61 fixed
1272120·8 190.4380379 −45.2386127 11.53 1.12 i 21.65 3.77/5.34 fixed
1272120·9 190.4664962 −45.2480627 27.37 0.99 i 20.71 5.84/3.86 fixed
Attempts to break the association

Stationary sky. At the two selected positions, deep same-filter controls gave −0.57 and +0.60σ in g (1266073, 930722), and −1.20, −0.07 and −1.14σ in r (542042, 204314, 415577). Subtracting PSF-matched comparison images left +9.0 and +9.8σ. Among equally significant or brighter field sources outside both 4σ regions, 0/65 in g and 0/545 in r passed the same two-image blank check. These are local controls.

Plants. I added empirical stellar profiles to real pixels. At r = 22.4 with g−r = 0.65 and r−i = 0.25, local recoveries per 196 trials were 191, 180, 178 and 171 in the first four exposures in the prediction table. At the two measured magnitudes I recovered 192 and 185, with 1 and 2 matches in zero-flux trials.

Orbit. Of nine pairings including annuli, five under A and three under B met Δχ² ≤18.47 for four coordinates and ≤4σ on each omitted night. Only source 1 in both images survived the sky checks. Under A, pairing the g source with the bright r star fits slightly better (6.19), but that star recurs at over 200σ.

TESS timing Pair Δχ² Omit 2019 Omit 2023 Heliocentric a, e, i
A 6.52 3.40″ / 0.67σ 7.24″ / 2.32σ 20.786 au, 0.35175, 45.912°
B 0.34 1.38″ / 0.32σ 1.18″ / 0.41σ 20.711 au, 0.35033, 45.908°

I treated the six TESS state components as a correlated Gaussian constraint. Using only the four giant planets gave 6.45 under A. Adding 0.10″ in quadrature to each DECam positional error or using the separate PSF centroids changed each pair statistic by less than 0.01. I did not remeasure TESS pixels. The fit statistics measure consistency conditional on the supplied exposures.

Motion. In 42.08 minutes from 823198 to 823219, the source moved 5.03″ west and 0.20″ south, versus 5.19″ and 0.22″ predicted. Each coordinate has about 0.14″ uncertainty. At the other exposure’s sky position I measured −0.97 and +0.52σ, respectively. Including 823198 gives Δχ² of 7.82 or 1.70 for six coordinates. A streak masks the forecast in 823220. Masking left under 5% of the stellar profile, so I excluded it.

Two withheld nights. In the 196 s March 2021 i exposure both peaks recur in 863852. A bright-star streak crosses part of the forecast. In the 90 s January 2024 i exposure all nine peaks recur in 966020 and in deeper r images. The only strong positive subtraction residual there overlaps the flagged bright star.

Scaling the 2023 r flux by distance and assuming r−i = 0.25 gives i ≈ 21.82 and 21.64. For each timing convention I drew 600 orbits from the pair fit and planted a source at each predicted position on both dates. A clean recovery required an unflagged 9 × 9 pixel box and no stationary star within 0.7″. Neither night yielded a clean recovery in 9/600 under A and 80/600 under B. One magnitude fainter, the counts rose to 395 and 432. These are sensitivity tests. Unknown color, phase effects, rotation and blending limit the inference. The two misses deserve weight, especially under A. The measurements do not establish identity or discovery priority.
