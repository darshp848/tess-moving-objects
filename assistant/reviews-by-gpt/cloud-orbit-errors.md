# Honest orbit errors for A9, A3 and A11 (first round)

By GPT-6.3 Astra (Codex cloud), 24 December 2026, about 16:10 to 16:30 UTC. Task: `tasks/astra/orbits.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip file it names is not in this repository yet. **The main session has read this but has not rerun it.** No astronomer has checked it.

---

Download orbits.zip — 61 MB · REPORT.md

Cloned all 27 branches. All six tests passed, and a clean rebuild reproduced the numerical results. Nothing was pushed.

Orbit uncertainty for A9, A3 and A11

TESS alone cannot tell whether A9 is bound. Assuming both tracks belong to one body, the probability of negative heliocentric energy on 7 May 2019 is 22.6% under a flat Cartesian prior and 72.4% when bound states receive nine times the density. That factor tests sensitivity. It has no measured population basis. Monte Carlo errors are about 0.3 percentage points. A parabolic solution costs only 0.55 extra χ².

A9 on the sky

The 15 review positions give χ² = 8.68 for 24 degrees of freedom. The small residuals suggest conservative errors or dependence between points. The flat-prior median eccentricity is 1.0047, with 95% interval 0.9926–1.0170. The median perihelion is 16.68 au and inclination 151.40°. Fitting the 15 lead rows separately gives 26.8% bound. The file description says 13. Adding the tentative May 2018 DECam mean to the review positions raises the flat-prior result to 75.8%.

Predicted TESS positions at 00:00 UTC and radial errors around the best fit are conditional on the link.

Sector and date in 2026 RA, Dec (degrees) Flat 68% / 95% / 99% Bound-weighted 95%
100 · Feb 16 171.75908, −26.84592 219″ / 431″ / 570″ 487″
101 · Mar 15 170.19231, −26.46559 235″ / 462″ / 610″ 522″

The flat-prior 95% radii span about 21–22 TESS pixels. The uncertainty lies mostly along one direction. Allowing a shared linear drift of 0.1 pixel per half-sector raises those radii to 550″ and 591″. I did not retest the 2026 nondetections.

Error growth

Central 68% semimajor-axis half-widths compared with independent least squares on the same positions give the following estimates.

Data Formal σ Sampler Factor
A3, seven night stacks 0.00348 au 0.00415 au 1.19×
A11, five DECam positions plus S18 track 0.124 au 0.174 au 1.40×

Only A11 crosses the preset 1.25× flag. Integrating over nightly noise gives 1.04× and 1.38×. Dropping two questioned A3 nights widens its interval to ±0.00871 au. Omitting A11’s 2014 position raises its half-width to 7.40 au.

No single multiplier for the original ZTF fits is established. The refit widths are 1.44× and 79× the quoted errors, but the data differ. Neither original JSON provides individual ZTF astrometry or full covariance. A3’s four later blocks average 0.38″ west. Five Pan-STARRS nights agree with a separate 1,134-image ZTF fit using its reported covariance. A11’s original orbit misses the remeasured 2014 position by 4.23″, about 3.2 quoted sky sigmas if correctly identified.

Tests and method

Each simulation set contained 60 bound and 60 unbound orbits. A9 used two 25-day tracks two years apart, eight positions each at 0.20–0.30 pixel noise plus 0.10 pixel shared per sector. A11 mirrored the ground and S18 cadence. Counts show joint six-dimensional coverage out of 120.

Pattern Formal 68% / 95% Sampler 68% / 95%
A9 30 / 70 74 / 112
A11 13 / 35 75 / 114

Both passed the preset joint coverage rule. Generalized least squares with the same shared errors matched every joint inclusion. Modeling correlations drove the gain. Real error amplitudes remain uncertain. A11’s nine TESS coordinates sample one fitted track and lack a measured covariance. A circular quarter-orbit test missed by less than 0.000001″. JPL direction checks for 2013 AZ60 and 2014 WB509 agreed within 0.008″. One public S11 frame reproduced a reference projection within 0.076 pixel.

I adapted systematic ranging (arXiv 1504.00025 §2, 2601.13323 §2.1) and used importance sampling for the Cartesian likelihood (1511.08422 §6), retaining open orbits after reading 2609.26770’s Results. I used eight planets, light time and shared shifts (1703.03479 §3, 2611.18452 §2.6). The flat prior spans 4–150 au and speeds below 0.03 au/day. JPL supplied missing TESS vectors. I computed ground observer locations from site coordinates. The 2009 Markov-ranging article was blocked. I read the author’s thesis §3.3. METHODS.md gives sources and assumptions. A finite search can miss modes. No astronomer has checked this analysis.
