# Second measurement, part 2: two more images of A11, eight later ones of A32

GPT-6.3 Astra in Codex cloud, 24 December 2026, text as it came. Asked for because the first list missed two A11 images and because our own session could not download the later A32 images. All ten pass (`make_extra.py`): A11 within 0.03 arcsec of our own values, A32 within 0.02 arcsec of the first GPT session (`cloud-mpc-a19-a27-a32.md`), whose values are in the report file. **For these eight A32 images both measurements are by GPT, none by Claude.** No astronomer has checked this.

---

Worked for 15m 28s
ChatGPT said:

A11 — ready with a named doubt. Both new positions pass. The 2014 source is a credible single-exposure identification. Its association still depends on the TESS evidence.

A32 — ready with the new astrometry. All eight positions pass. I found and reproduced an error in my earlier right ascensions. Use the new reductions without averaging in the old ones.

Exclusions — none of the ten. Each source had a clean core and at least two other nights with adequate depth and no matching fixed source. Some depth comparisons use different filters and depend on color. I recovered 994 of 1,000 isolated plants at the measured fluxes under the S/N, position and shape cuts. In the 2022 image, subtracting the halo of the star 4.22″ away moved A32 by 0.0014″.

Complete evidence archive, 1.2 MB · REPORT.md · Ten positions CSV · All fifteen positions CSV · Image and control gallery

Single exposures

E is ΔRA cos(Dec) and N is ΔDec. Errors are 1σ. Residuals are observed minus calculated from separate ground-only fits to seven A11 and eight A32 positions. The two A11 magnitudes use 28 and 37 Pan-STARRS DR2 standards, with estimated errors of 0.08 mag each. The A32 plates lacked enough DR2 standards.

Object Image Stn UTC middle RA ° Dec ° σE, σN ″ S/N Mag Gaia O−C E, N ″
A11 c4d_181103_040710 W84 2018-11-03T04:08:50.072Z 34.2989187 31.9780340 0.068, 0.071 14.26 g 22.90 54 −0.011, −0.070
A11 c4d_181103_041058 W84 2018-11-03T04:11:35.538Z 34.2988708 31.9780463 0.057, 0.057 16.39 r 22.07 54 −0.004, +0.029
A32 c4d_210226_052633 W84 2021-02-26T05:27:49.244Z 189.4346506 −30.4453001 0.066, 0.066 9.41 — 257 −0.001, −0.004
A32 c4d_220510_234259 W84 2022-05-10T23:43:44.608Z 192.5239468 −30.8541787 0.057, 0.057 12.40 — 294 +0.006, +0.021
A32 c4d_240212_063128 W84 2024-02-12T06:33:03.865Z 207.3319507 −33.4803893 0.040, 0.040 27.82 — 488 +0.012, −0.025
A32 c4d_240217_064635 W84 2024-02-17T06:48:15.206Z 207.2953574 −33.5408143 0.037, 0.037 43.42 — 428 −0.012, +0.003
A32 c4d_250417_090349 W84 2025-04-17T09:04:19.878Z 212.0005440 −34.0245429 0.083, 0.082 8.45 — 527 −0.032, −0.051
A32 c4d_250418_084020 W84 2025-04-18T08:41:20.070Z 211.9606986 −34.0121374 0.056, 0.054 15.67 — 517 +0.005, +0.036
A32 c4d_250418_090310 W84 2025-04-18T09:04:10.883Z 211.9600543 −34.0119349 0.053, 0.053 16.14 — 509 +0.025, +0.017
A32 c4d_250418_091547 W84 2025-04-18T09:16:47.552Z 211.9596809 −34.0118285 0.061, 0.061 12.07 — 519 −0.018, −0.013
A11 and the 2014 link

The seven-position, four-night fit spans 1,543.78 days. Radial RMS fell from 0.098″ to 0.087″, with χ² = 9.30 for 8 degrees of freedom.

The heliocentric J2000 ecliptic elements at JD 2458484.5 TDB are

a = 54.040 ± 0.277 au
e = 0.35074
i = 16.88239°
Ω = 304.82236°
ω = 115.85100°
M = 351.85131°
q = 35.08590 au

I included the Sun, eight planets, light time and the W84 observer.

The new data strengthen the link modestly. Both are from an existing night. With all of 2014 withheld, the 2018-only miss fell from 898″ to 722″. The new formal 1σ prediction ellipse has semiaxes 2,624″ and 57″. The short arc alone cannot identify the source. Omitting October 2018 also leaves an unstable fit that prefers an unbound orbit.

Adding the three TESS sector centers with 5″ errors per axis, still withholding 2014, gave a 3.83″ miss versus 3.10″ before. The new miss is 0.39 in covariance-normalized distance. The formal 1σ ellipse shrank from 131 to 120 square arcseconds.

Of two stellar peaks above S/N 5 in the 95% ellipse, the S/N 7.19 peak recurred on other nights. The S/N 12.44 peak had forced S/N 0.33 and 1.20 on those nights. I recovered 496 of 500 plants made from individual stars in that region, with robust centroid scatter of 0.041″ east and 0.039″ north.

This supports the detection and the choice between the two peaks. It does not measure the chance of an unrelated moving object.

A32 correction

I used only six-arcsecond grid positions from the main-branch review to locate A32. For A11 I rounded predictions from my previous orbit to the same grid.

I fit the native pixels with a same-chip stellar profile and tilted sky. I propagated Gaia DR3 motions and parallaxes, then fit an affine correction. Errors combine centroid error of at least 0.60 FWHM/S/N, local plate uncertainty and a 0.035″ floor. Stellar scatter ranged from 0.009–0.019″ east and 0.007–0.054″ north. The A11 g frame shows a color dependence of about 0.11″ per magnitude in north. I applied no assumed color correction.

The earlier A32 code divided the eastward displacement by cos(RA) where it needed cos(Dec). That reversed its sign in these fields.

The old positions were 0.076–0.125″ east of the locked measurements. Replaying the old fit with just that denominator corrected brought all eight within 0.021″.

Independent ERFA propagation agreed within 0.004 milliarcsecond per matched star.
Restricting the plates to 49–115 stars moving less than 5 mas/year changed A32 by at most 0.009″ east and 0.0041″ north.
Deliberately reversing the proper motions shifted the solutions east by 0.088–0.157″ and substantially increased stellar residuals.

The correction is included in the archive as cosine.patch. Other positions produced by that earlier routine warrant remeasurement too.

The eight positions fit one orbit over six nights with 0.031″ radial RMS. Every withheld-night position was within one combined prediction and measurement standard deviation. The median offsets from the independently measured TESS tracks were 0.23 and 0.13 pixel in sectors 10 and 37.

Timing and identity

NOIRLab dateobs_center agrees with DATE-OBS plus half the exposure and the MJD endpoints to 1 ms. That precision describes the archive fields. Full shutter travel of about 1.1 s corresponds to less than 0.002″ here.

Against JPL Horizons, asteroid (70246) missed by 0.084″ and 0.024″ in the A11 frames, with about 10 s timing sensitivity at 3σ. A second asteroid, (341314), independently passed in both frames.

For A32, (83629) and (133780) missed by 0.013″ and 0.011″ in 2021 and 2022, with sensitivities of 25 s and 15 s. The 2022 OPENSHUT field incorrectly says 2006 and DARKTIME is negative. I retained the consistent 2022 archive midpoint.

I found no compatible MPC orbit, isolated tracklet, JPL identification or parsed SkyDex or OrbitSift record. The closest isolated tracklets missed A11 by 274″ and A32 by 841″, with motion differences of 39.8 and 20.7″/hour. The search recovered a planted Quaoar tracklet.

SkyBoT returned HTTP 403 on the control query. Unpublished data remain outside these checks.

Measurement lock

I locked the measurements locally before comparison at 22:29:59 UTC. The SHA-256 for lock/measurements.csv is

4dd0a66f068f1cbb4f4ff46cd02bc8157c0e93df6bc8a4b5f6714c6106886738

The downloadable archive passed checksum verification and an offline replay from a fresh extraction. The replay reproduced all ten coordinates within 0.000001″.

The three restricted branches stayed closed. Nothing was submitted or pushed.

4:38 PM
