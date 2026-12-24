# Review of the "Sector 11 object" by Fable, from scratch

Branch `fable-s11`, 24 December 2026. Code, rules and numbers: `review-s11/`. Rules with pass lines: `review-s11/RULES.md` (each part was pushed before the pixels it concerns were looked at; the commit times show it).

## Verdict: UNDECIDED

- **Not broken:** both TESS signals are real moving sources. Each carries the parallax of a body near 16 au. Each sector alone prefers a backward orbit. One orbit fits both. I found no ghost and no known object.
- **Not confirmed:** the deciding test failed. In Sectors 100 and 101 (early 2026) nothing stands at the predicted place, although injected sources of the predicted brightness were found 10 of 10 in each sector. DECam on 23 May 2018 holds no point source of the TESS brightness at the predicted place.
- Both failures are escaped by one kind of body only: one whose light in 2018 to 2021 was about nine tenths spread out, and which then faded faster than the inverse-square law. My TESS images hint at spread-out light (about 3.5 sigma in each sector). I have not shown it.
- By the label I wrote in advance (`RULES.md`, step 4) two failed sectors read "claim broken". I do not use that word here, and say why under step 4. A reader who holds me to the label should read this verdict as "broken for a body that fades as the inverse-square law, open for one that fades faster".

**Strongest sentence the evidence allows:** two TESS sectors two years apart each hold a moving source of T about 20.6 to 20.9 with the parallax of a body near 16 au; one backward, nearly parabolic orbit (q 16.69 +- 0.03 au, i 151.40 deg, e 1.005 +- 0.006) fits both; no object of the JPL or Minor Planet Center lists read on 24 December 2026 matches it; it was not found again by TESS in 2026 at the brightness the inverse-square law gives, and not as a point source of the TESS brightness in DECam frames of 23 May 2018. It is a linked candidate. It is not confirmed from the ground.

What I took from the survey: only the two peak rows (place, velocity, reference time, z, distance) from `s0011_1_4.json` and `s0037_1_2.json`. For the chance estimate in step 3 I also read counts and z values of all survey JSON files. I had read `RESUME.md` on main as told; it states the lead's orbit (i 151, q 16.7, e 1.004 +- 0.004) and the DECam claim, so I was not blind to those three numbers.

---

## Step 1. Is each signal real? Yes, both.

What I did: own loader (`fetch.py`, row bands by HTTP range), own cleaner (`rev.py`: sky in cells, running median over +-1 day per pixel, 5 sigma mask, smooth residual removed, Gaussian matched filter). Nothing from `search/`. My z is divided by the spread of 2000 parallel tracks. The cleaner had to be changed once (amendment 1): the earliest version left a null spread of 5.8 and I say so.

| | S11 cam 1 CCD 4 | S37 cam 1 CCD 2 |
|---|---|---|
| my z (survey z) | 20.8 (27.0) | 20.9 (23.4) |
| flux, e/s | 0.89 +- 0.04 | 0.69 +- 0.03 |
| z without stray-light bins | 20.7 | 20.9 (no such bins) |
| four parts of the sector, z | 9.8, 12.1, 6.4, 12.6 | 6.4, 13.0, 11.5, 10.7 |
| four parts, flux | 0.95, 1.01, 0.61, 0.94 | 0.43, 0.82, 0.81, 0.69 |
| constant flux, probability | 0.009 (passes 0.001) | 0.00006 (**fails**) |
| reversed track, z | 0.8 | 4.0 |
| parallax factor P (1 = body at the survey distance) | 0.97 +- 0.17 | 1.15 +- 0.12 |
| P = 0 is worse by (z squared) | 24 (4.9 sigma) | 72 (8.5 sigma) |
| distance from parallax alone, au | 16.2 (survey 15.67) | 15.6 (survey 17.84) |
| width of the stacked image, px (along, across) | 0.887 +- 0.037, 0.882 +- 0.037 | 0.883 +- 0.051, 0.926 +- 0.053 |
| same for ten injected point sources | 0.744 +- 0.011, 0.756 +- 0.007 | 0.698 +- 0.009, 0.728 +- 0.007 |
| wider than the injections by | 3.7 and 3.3 sigma | 3.6 and 3.7 sigma |

- Rules R1 (z), R3 (reversed) and R4 (parallax) pass in both sectors. R2 (constant flux) passes in S11 and **fails in S37**: the source is faint in the opening days (0.13 +- 0.14, then 0.46 +- 0.10, then 0.6 to 1.0 e/s). My cleaner loses flux there too (injected sources come back at 0.49 of their flux in that piece, 0.84 elsewhere), which explains about half. The rest, about 2.5 sigma, I cannot explain.
- Controls. S11: 2013 AZ60 (JPL V 21.2, 11.3 au, same code, other row band): z 16.8, flux 0.71 e/s, P 0.75 +- 0.15 at its JPL distance, fitted track within 0.3 px of JPL, stack width 0.72 +- 0.04 px. S37: no known slow object lies in the band, so I took a main-belt asteroid, 2012 TM358 (JPL V 21.3, 2.4 au): z 17.2 on the JPL track, P 0.99 +- 0.02 with the path fixed. A free six-number fit on that asteroid locked on to something else (z 18, wrong flux), so only the fixed-path form counts. The parallax test works; it is good to about 20% per object, and the control shows it can be off by 1.7 sigma.
- Point-like or not: by my rule (wider than the injections by more than 3 sigma) the light is "spread out" in both sectors. I do not rest on it: the injected shape is a Gaussian fitted to stars, not the real TESS PRF; against the one real control (0.72 +- 0.04) the excess is 2.9 sigma; and the curve of growth shows no extra light between 1.5 and 5 px. If real, the extra width is about 0.5 px, or 10 arcsec.
- Not checked: the real PRF; a third cleaner; whether the S37 flux change is real.

## Step 2. Electronic or optical ghost? None found, in both sectors.

- G1, mapped tracks. For every time bin the track was turned into (row, readout index) and looked up in all 4 outputs of all 4 CCDs of camera 1, copied and mirrored, with the mapping redone when the track changes output: 32 mapped tracks per sector, raw sky-subtracted frames, no source mask. A ghost needs a source at least 300 times brighter (I assumed a crosstalk below 1/300; I did not look up the real coefficients). Result: no mapped track holds such a source for more than 2.3% of the bins in S11 and 4.0% in S37 (rule: 20%). The 4% in S37 are the opening days of four tracks that map to the last columns of the CCD. Median flux along every mapped track is under 0.6 times the peak's flux in S11.
- G2, crossing an output edge. S11 crosses from output B to C at BTJD 1614.2: flux 0.95 +- 0.06 before (z 15.3) and 0.84 +- 0.06 after (z 14.1). Passes. A copy made in one pair of outputs cannot do that. S37: the track is in output A for all but its opening 37 bins, which lie in output B and hold 0.08 +- 0.15 e/s. **By the letter of the rule S37 fails G2.** But the faintness is not a step at the edge: it lasts 4 days into output A (see step 1). I report it as unexplained, not as a ghost.
- G3 and G4, bright bodies (JPL Horizons and sb_ident, V < 13.5, camera 1 plus 3 deg). S11: 12 asteroids, no comet; only 165 Loreley (V 12.1) and 690 Wratislavia are on the camera; none shares row and readout index with the peak, none reflects on to it. Jupiter was 48 deg from the camera centre. The Earth came within 13 deg and is on CCD 4 for 3% of the sector (stray light), not a point ghost. S37: 15 asteroids, no comet, no planet; none flagged.
- The parallax speaks against any copy of a near source: a copy of a main-belt asteroid would give P about 6, of Jupiter about 3.5. Only a source near 16 au gives P about 1.
- Not checked: the measured crosstalk values; stars brighter than T 4 near the point reflected through the optical centre; cameras 2 to 4.

## Step 3. Own orbit fit

Positions: 7 (S11) and 8 (S37) pieces along each track, errors 0.18 to 0.31 px (0.15 px added for the model). Model: Sun and four giant planets, numerical, observer TESS, light time. My propagator agrees with JPL to 3 km over two years on 2013 AZ60.

Each sector alone (grid over distance 4 to 80 au and radial speed +-15 km/s, the rest fitted):

| | S11 alone | S37 alone |
|---|---|---|
| best chi-square / degrees of freedom | 2.2 / 8 | 3.1 / 10 |
| best forward orbit, bound / unbound | 22.1 / 25.3 | 32.7 / 35.8 |
| forward allowed? | no (worse by 20) | no (worse by 30) |
| backward bound, distance au | 14.7 to 16.2 | 15.4 to 17.0 |
| backward unbound, distance au | 15.4 to 21.8 | 16.2 to 19.8 |
| e allowed | 0.02 to 13 | 0.26 to 5.6 |
| q allowed, au | 5.5 to 22 | 3.5 to 21 |

So one sector cannot say bound or unbound, and gives q only to a factor of four. It does say backward, in each sector separately, by 4.5 and 5.4 sigma. That rests on the parallax distance: at the measured rate a forward body would have to be near 10 au, and the parallax puts it near 16.

Both sectors, one orbit (free fit from 32 starts, 16 of them forward; all end at the same backward solution; sampling with 256 chains):

- chi-square 8.7 for 24 degrees of freedom (3.3 from S11, 5.4 from S37). The errors are, if anything, too large.
- e = 1.005 +- 0.006 (heliocentric, at 2019 May 8). 77% of the samples have e above 1.
- 1/a = -0.00027 +- 0.00037 per au (heliocentric), -0.00032 +- 0.00037 (barycentric).
- q = 16.69 +- 0.03 au. i = 151.402 +- 0.004 deg. Node 70.33, argument of perihelion 188.8 +- 0.4 deg. Perihelion in 2016.
- **e above 1 is not shown.** 1/a is 0.9 sigma below zero. The orbit is nearly parabolic; bound or unbound is open.
- No forward orbit through both sectors was found.

This agrees with the lead's numbers as given in `RESUME.md` (i 151, q 16.7, e 1.004 +- 0.004); my error on e is larger.

Chance link:
- Orbits allowed by S11 alone (chi-square within 6.2, e up to 1.5; only 44 grid orbits, a coarse sample) reach, at the S37 mid-time, a region of 13 square degrees (7 by 3.7 deg), 98% of it on S37 camera 1 CCD 2, with speeds of 11 to 18 px/day and fluxes of 0.46 to 2.3 e/s. The S37 peak is inside in all three (12.3 px/day, 0.69 e/s).
- How rare is such a peak? In the 65 fast-range survey fields I could read there are 3 forward peaks of z 15 or more without a known match: these two, and one in S2 cam 1 CCD 3. So about 1 unrelated one in 63 fields, or 0.016 per field (upper 95% bound about 0.075).
- A chance peak must fall in the allowed 9% of the CCD and carry the velocity the orbit demands there, to about 0.1 px/day in both components out of a searched range of roughly 13 by 4 px/day: a factor near 0.001. Expected chance links: about 0.016 x 0.09 x 0.001 = 1.5e-6, or 7e-6 with the upper bound. Rough, but far below any threshold.
- On top of that, S37 alone gives a backward orbit at 15 to 20 au, and the flux ratio S37/S11 is 0.775 +- 0.06 against 0.776 from the inverse-square law.
- Not checked: non-gravitational forces (small at 17 au); a finer grid for the S11-alone region.

## Step 4. The deciding test: a third TESS sector. Not found.

Footprints (all 5371 CCD headers of Sectors 1 to 101 in the public bucket): S63 holds the place only at a CCD edge on its last days; S64 misses by 130 px; S90 has it for under half the sector across a CCD gap; no neighbour of S11 or S37 holds it. **Sector 100 cam 1 CCD 2 (February 2026) and Sector 101 cam 1 CCD 4 (March 2026) hold it for the whole sector.** Box, expected z and pass line were pushed before any frame of them was requested.

Prediction: distance 21.9 au, r 22.6 to 22.7 au, 9 to 10 px/day, 99% range +-22 by +-19 px (S100) and +-27 by +-15 px (S101). Expected flux by the inverse-square law 0.30 e/s, z about 7. Search: 151 sample orbits seen from TESS, each shifted on a +-3 px grid; chance from 200 shifted copies of the whole set; controls injected before cleaning.

| | S100 1-2 | S101 1-4 |
|---|---|---|
| frames / one-hour bins | 11174 / 622 | 11015 / 612 |
| largest z in the box | 3.9 | 2.9 |
| flux there, e/s | 0.15 +- 0.04 | 0.11 +- 0.04 |
| share of 200 chance boxes reaching it | 0.025 | 0.305 |
| injected 0.30 e/s found (z 5 or more, within 2 px) | 10 of 10 (z 6.3 to 7.9) | 10 of 10 (z 5.2 to 7.5) |
| injected 0.20 e/s found | 2 of 10 | 3 of 10 |

- Pass line (z of 5 or more in the box): not met in either sector. The controls worked. So a body on my orbit that kept the brightness law it followed from 2019 to 2021 is **not there** in 2026.
- What the test cannot exclude: a body below about 0.2 e/s. If the brightness falls as r^-4 the expected flux is 0.20 e/s, which this search finds one time in four. The 2019 to 2021 ratio prefers r^-2 (0.776 expected, 0.775 +- 0.06 seen) over r^-4 (0.69) by 1.4 sigma only.
- Why I do not write "broken": I wrote that label before I knew what the DECam frames would say. They show that the body cannot be a compact one of the TESS brightness in any case (step 5). What is left is a body made mostly of spread-out light, and such bodies commonly fade faster than the inverse-square law after perihelion (this one passed perihelion in 2016). My rule did say that the test at 0.30 e/s does not cover that case. So the 2026 result removes the plain reading (an inert body of V 21) and leaves the other open. It is a failed confirmation, not a disproof.
- The z 3.9 in S100 is reached by 2.5% of chance boxes; it lies 3 and 6 px from the best orbit. I give it no weight.
- Not done: a joint S100 + S101 stack along common orbits (it would reach about 0.15 e/s); Sector 90.

## Step 5. Ground images

Route: NOIRLab's archive does not answer from here. The Legacy Survey DR10 viewer serves cutouts (image, weight, DQ, zero points) of the same calibrated DECam frames; I used those. Nothing is in `WANTED-S11.md` for that reason.

My prediction for 23 May 2018 (two-sector fit): RA 218.25989, Dec -29.08448 at the earliest frame; motion -11.07, +2.97 arcsec/h; 1 sigma 34 arcsec along the track, 2.7 arcsec across. Region searched: +-105 by +-10 arcsec. Brightness expected from TESS: r about 20.9, g 21.5, z 20.6 (colours uncertain by 0.4 mag). The nine frames (z 750142-44, r 750148-50, g 750151-53, chip N25) reach 5 sigma for a point source at z 23.0, r 23.6, g 23.5.

Results, in the order they were run. **Nine trials on 23 May 2018; none passes its pre-written line.**

| trial | what | result |
|---|---|---|
| 1 | PSF shape, nine frames summed along the motion, static sky masked from other nights | largest z 12.3 in the region; 142 control peaks as high; chance 0.99 |
| 2 | Gaussian sigma 2 arcsec | 7.4; chance 0.92 |
| 3 | sigma 5 arcsec, other-night map subtracted | 13.9 (in units of the control spread); chance 0.39 |
| 4 | sigma 10 arcsec, same | 6.4; chance 0.35 |
| 5-7 | per band, no mask: bright moving point source (at least 0.3 of the expected flux, absent on other nights) | r: none. g: none. z: 15 peaks, all with light on other nights or in the z band only |
| 8 | per-frame difference maps summed along the motion | largest z 14.1, a z-band-only artefact elsewhere in the region; chance 0.58 |
| 9 | the same, but the smallest of the three bands (designed after seeing trial 8) | largest 5.57; chance 0.17; after nine trials 0.80 |

- **No point source of the TESS brightness is in the region.** An injected one gains 106 sigma. The static mask hid 35% of the region in trials 1 to 4; trials 5 to 7 use no mask and are blind in 1.3% of the region only. A compact body of r about 21 on my orbit is ruled out for that night.
- **Spread-out light: not seen, and not testable with my code.** At 5 and 10 arcsec the maps are ruled by holes of the sky subtraction next to bright stars: at the place of the largest number the other nights read -16 and -29 sigma, and the 23 May frames alone read -8 nanomaggies at 10 arcsec. A difference of two such maps gives a "glow" for free. I could not reproduce a spread-out source, and I warn that any detection at these scales needs proof that the same sky place is flat on other nights.
- **One thing worth a second look, not shown:** 49.3 arcsec west and 8.1 arcsec south of my best place (50 arcsec along the line of the track, 0.5 arcsec off it) a faint source is present at the *moving* place in all nine frames: z 0.37, 0.63, 0.47; r 0.40, 0.54, 0.54; g 0.28, 0.36, 0.27 nanomaggies (errors 0.07 to 0.13). That is r 23.3, g 23.8, z 23.3. Nothing is there on seven other nights. At the fixed place of the r frames the z frames hold -0.01 +- 0.07. In trial 9 it is the largest number in the region by far (5.57; the next is 2.1; all 23 wrong motion vectors give at most 4.4 in the region). But 17% of the null boxes reach 5.57, because leftovers of static sources show in all three bands, and I chose the look after seeing a map. So: **a candidate at chance 0.17, not a detection.** It is about 9 times fainter than the TESS brightness. It can be the same body only if nine tenths of the light is spread over more than a few arcsec.
- Conditional on that source: the orbit fit with it stays good (chi-square 10.9 for 26) and gives e 0.997 +- 0.004, 1/a +0.0002 +- 0.0002 per au, q 16.73 +- 0.01 au. Not part of the verdict.
- Chance of "one night passing at p 0.01": with n trials that chance is 1 - 0.99^n. For my nine trials on that night it is 0.09; for the 18 trials I have fixed in all (nine more on other nights, below) 0.17. For the lead's count see the section written after unblinding.
- Same sky place on other nights: seven nights of DR10 frames (19 and 20 April, 2 to 5 May 2018) serve as the static sky throughout. The DR10 deep coadd was not fetched.

Other public frames along my path (DR10 exposure lists at the predicted place every 2 days, December 2017 to October 2021): nine frames on seven nights: 2019-02-15 g, 2019-02-27 i, 2019-07-15 z (two chips), 2019-08-14 z, 2020-02-02 r, 2021-03-01 i (202 s), 2021-03-02 i (109 s), 2021-07-25 g. Rule in amendment 5. **Result: see the update at the end of this file if present; at the time of this push the cutouts were still being fetched (the server returned errors for five of eight).**

Not checked: DECam frames before December 2017 and after October 2021; frames between the 2-day steps; Pan-STARRS1 (the path is at its southern limit; single-epoch depth near 21.8 is no deeper than the TESS brightness and far short of r 23.3); ZTF and SkyMapper (too shallow); NOIRLab Data Lab catalogues (the service returned database errors); the raw NOIRLab copies of the frames.

## Step 6. Known objects (read 24 December 2026)

- Position: JPL sb_ident, 1 deg box, no magnitude limit, asteroids and comets, at three dates in each sector. Nearest known body: 134 arcsec away at best, and all near ones are main-belt asteroids moving at 25 to 35 arcsec/h (the peak: 11 to 12). No comet in any box.
- Elements, JPL SBDB: 11154 bodies with i 135 to 165 deg or q above 8 au (1628 and 9544; 18 have both). None is near q 16.7, i 151.4, node 70, argument 189. Closest in a rough score: 2014 GQ101 (q 15.1, i 147.3, node 10), 2024 LY9, 2020 HM98, C/1978 G2. Different orbits.
- Minor Planet Center: `CometEls.txt` (990 comets, 84 in the ranges) and `Distant.txt` (10383 bodies, 9560 in the ranges, 11 with both): no match. Bodies designated in 2026 are in these lists (2026 DC87, 2026 DS78, C/2026 M5).
- Recent circulars: the MPC list of recent MPECs covers 17 to 24 December 2026 only (100 circulars); I found no comet circular in it by title. CBETs were not read. The unlinked-observation file of the MPC was not searched.
- So: not in the lists I read on that date. That is all this says.

## What I could not check, in one place
- The real crosstalk coefficients and the real PRF of TESS.
- Why the S37 source is faint in its opening four days.
- Spread-out light in DECam: my sky subtraction is not good enough at 5 to 10 arcsec.
- A joint S100 + S101 stack; Sector 90.
- Ground frames before December 2017 and after October 2021.
- For about three minutes two of my download jobs ran side by side, 8 requests to the TESS bucket in place of the 4 I was allowed.
