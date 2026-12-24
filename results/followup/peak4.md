# Peak 4 (S19 cam1 ccd4, x 71.9, y 1900.3)

24 December 2026, about 12:00 UTC. Private. Nothing was submitted or sent to anyone.

**Corrections after the independent review (`peak4_review.md`, 12:35 UTC)**
- Best wording: **confirmed from the ground by stacked ZTF images; no single night shows it, and only one ground telescope was used.**
- The reviewer stacked 704 images with separate code on the orbit as published, nothing refitted: S/N 33 at the exact place (highest of 30,720 shifted places 5.4). The 383 images not used here give 21.4; 104 images from after 2024, never fitted by anyone, give 11.0.
- "S/N 17.0" for the predicted images below is the best value within 1.5" of the path; at the exact place it was 11.4. That fit also used a weak pull from TESS, including Sector 73.
- Brightness: the reviewer gets r 22.61, g 23.19, so V is between 22.6 and 22.9.
- The formal errors are too small: after 2024 the source sits 0.25 to 0.5" west of the prediction. The text says a +- 0.01, the JSON 0.003.
- "Season C" in the rules (images after 2021) was used as the prediction test and not reported as a separate season test.
- Known objects: JPL's position search on four dates 2019 to 2026 shows nothing within 159". 19,785 distant MPC orbits, the GCT, SkyDex and Giorgi lists hold no match. SkyBoT refuses this machine (403).

**Status: confirmed from the ground.** One orbit fits three TESS sectors (S/N 9.6, 8.2 and 5.8) and 497 ZTF difference images from September 2018 to December 2024 (summed S/N 29). An orbit fitted to the images up to March 2021 predicted the later ones, up to 3.8 years ahead, and they show the source (S/N 17; 200 shifted places reach 3.5 at most). No catalog or list checked below holds this object. That does not show that nobody has found it. An independent review was done later, see above.

## Orbit
From the ZTF images, with a weak pull from TESS. Heliocentric, J2000 ecliptic, epoch JD 2458828.434 TDB. Errors are formal.

| a (au) | e | i (deg) | q (au) | node (deg) | peri (deg) | r (au) |
|---|---|---|---|---|---|---|
| 39.19 +- 0.01 | 0.103 | 16.802 | 35.14 | 335.62 | 122.95 +- 0.05 | 35.34 |

The state vector and the image list are in `peak4_orbit.json`. Place seen from the geocentre: 2019-12-11.0 UTC RA 76.5601, Dec +39.7577. 2026-12-25.0 UTC RA 92.9495, Dec +38.9339 (1 sigma 0.5" x 0.2").
The a is close to Neptune's 3:2 resonance (39.4 au). Whether it is in the resonance was not computed.

## Brightness
ZTF stacks: g 22.93 (239 images, S/N 16), r 22.33 (254 images, S/N 24). So V is about 22.6 and H about 7.1 (no phase term). The colour terms of ZTF were not applied. TESS flux in S19 is 0.337 +- 0.031 e/s and in S59 0.234 +- 0.044 e/s.

## How it was found, in order
1. S19 slow search: z 9.84.
2. S59 1-4 blind search: no hit at the threshold of 6.5. I first reported this as a strong miss, because the S19 flux should give S/N about 10 there.
3. S73 1-3 blind search: z 8.54 inside the predicted box. Joint orbit of S19 and S73: r 35.3 au, i 16.81.
4. Forced sum in S59 on that orbit: S/N 5.25, none of 1,000 shifted copies as high (at most 3.6). The path crosses many stars, and the flux there is 2 sigma below that in S19. That is why the blind search missed it.
5. Three-sector orbit. ZTF stacks at its places, rules written first (`peak4_rules.txt`).
6. One orbit through all ZTF images, with a prediction test.

## ZTF results
Image lists come from IRSA. Each run takes the best S/N within 10" of the allowed TESS orbits and compares it with 168 equal regions nearby. Rule: p below 0.01.

| Images | Used | S/N | Highest control | p | r mag |
|---|---|---|---|---|---|
| +-16 d of December 2019 | 20 | 6.0 | 7.1 | 0.012, fails | 21.8 |
| +-32 d (contains the first) | 67 | 9.75 | 8.2 | 0.006, passes | 21.9 |
| Season A, 2018 to November 2019 | 79 | 12.5 | 11.3 | 0.006, passes | 22.3 |
| Season B, July 2020 to June 2021 | 78 | 11.3 | 10.5 | 0.006, passes | 22.4 |

0.006 is the lowest value this test can give. The last three sets share no images.

**One orbit, prediction test.** Fitted on 296 images (day -468 to 464): S/N 21.75, against at most 3.8 at 636 rigid shifts. The 201 later images (day 644 to 1835) were not used in the fit. Within 1.5" of the predicted path they give S/N 17.0; 200 shifted places have a median of 2.2 and reach 3.5; p 0.005, the lowest possible.

**All 497 images on the final orbit:** S/N 29.1; shifted copies reach 4.1. By season: 17.5, 5.5, 11.7, 6.4, 14.2, 11.6. Thirteen time blocks give 2.7 to 13.9, and their best places lie within 0.75" of the orbit, except the weakest one (1.25").
The signal is spread out: 87% of the images are positive, the ten heaviest carry 5% of the weight, and odd and even images give 20.8 and 20.4. The highest single image has S/N 5.8, so there are no usable single positions. Picture: `peak4_ztf.png`.

**TESS on the ZTF orbit:** S19 9.55, S73 8.23, S59 5.83.

## Known-object checks
- On the date of its last observation, none of 9,737 MPC orbits with aphelion beyond 15 au lay within 1.5 deg of this orbit.
- By elements, only 2026 GX25 has a similar a, i and node. Its perihelion direction differs by 146 deg, and it was not near this orbit when last observed.
- 69,319 orbits with aphelion beyond 4.5 au, including worker D's supplement: nothing on the chip list; near passes are either well-known objects elsewhere or poor orbits excluded by the first check.
- MPC isolated tracklets, 2004 to 2026: 124,825 observations in RA 2h to 7h, Dec +30 to +45; none within 20" of the path.
- Han et al. 2026: TNO-9 has a 39.2 and i 16.7, but e 0.239, r 31.2 au, and it was seen in Sectors 67 and 94. Not the same object.
- Not checked: SkyBoT, JPL identification by position, embargoed lists, MPEC texts.

## Other archives
- Legacy Surveys viewer (DR10 and DR9 north): the exposure page answers with an error (HTTP 500) at five places along the path. It does the same at every other place I tried in the Milky Way, and works at higher latitude. So the field is very probably outside these surveys (galactic latitude -1 to +8 deg), but I have no list that says so directly.
- CADC, +-2,400 days: no CFHT, Subaru or Gemini image holds the place. SSOIS lists no DECam or HSC image.
- Pan-STARRS1: 48 warps listed, 2010 to 2014, not measured. Single warps are too shallow for r 22.3.

## Doubts
- The confirmation rests on one ground telescope and one kind of processing (ZTF difference images), plus TESS. A deep image from another telescope would give real positions.
- 90 images per season were used, not 150 as written in the rule, to stay within memory.
- In the season runs the controls reach 10 to 11, high for clean noise. Many trial tracks and star residuals cause this. The single-orbit test does not have this problem: its controls reach 3.5.
- The orbit errors come from the S/N surface and ignore systematic shifts of the ZTF astrometry (about 0.1").
- 474 of 971 listed images were not used: listed depth below 20.3, failed downloads, blank cutouts or an odd noise level. The cuts were set before stacking.
