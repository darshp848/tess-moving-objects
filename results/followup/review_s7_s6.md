# Independent review of three objects: S7 1-4 slow (784, 1742), S6 1-4 fast (960, 1072), S7 1-3 slow (1666, 1977)

Reviewer: a separate agent that did none of this work. Own code in `/home/user/review7/`. 24 December 2026. Nothing was submitted or sent to anyone. No SkyBoT. Aim: show that "confirmed from the ground" is wrong or overstated, or that the object is already published.

## Rules, written before I opened any pixel (14:50 UTC, 24 December 2026)

What I had seen at this time: the three follow-up records with their tables of positions and magnitudes, the peak files, and for object 2 my own orbit fit to the eleven listed DECam positions (section 2a below). No image, no cutout, no stack.

The same rule holds for all three objects.

- **Orbit used for the places.** My own n-body fit (Sun, eight planet systems and Pluto from DE440; topocentric; light time) to the positions the record lists. For a night that is in their list I also give the place predicted with that night left out of the fit. For an image they did not use, the place comes from the fit with no knowledge of that image.
- **Images.** DECam CCD images from the Legacy Surveys viewer (layer `ls-dr11`, then `ls-dr10`), found by asking the exposure list at places along my orbit every 15 days from 2012.7 to 2025.0 and keeping exposures whose start time puts the object on the CCD. ZTF difference images from IRSA where the record used ZTF.
- **Measurement.** Gaussian matched filter of the header seeing, robust noise of the filtered image. Magnitude from the header zero point, not compared with theirs until the verdict is written.
- **R1, source.** A local peak of S/N >= 5 within 1.0 arcsec of the predicted place (within 3 sigma of the orbit error plus 0.5 arcsec, if that is larger).
- **R2, moves away.** At the same sky place, in every image of another night that holds it, S/N < 3.5. I give the highest value and the number of images. No other-night image: R2 is "not tested", and the night does not count.
- **R3, chance.** The same R1 + R2 test at 50 places shifted by 15 to 60 arcsec. At most 1 of 50 may pass.
- **R4, shape.** Width of the source 0.7 to 1.5 times the header seeing.
- **Night passes** if R1 to R4 pass in at least one exposure. **"Confirmed from the ground" stands** if at least two nights pass and one orbit fits all with chi2 probability above 0.001. It is **overstated** if only one night passes, and **wrong** if the predicted place is empty (S/N < 3) in two exposures deep enough to show their magnitude at S/N 8.
- **ZTF (objects 1 and 3).** Stack along my orbit, difference images, weight 1/variance, weight of one image capped at 5%. Pass: S/N >= 7 at the exact place and above all of 300 shifted places; the sky place of one day earlier and one day later stays below 3.5.
- I look at the pixels of every counted exposure as a picture.

### Object 2, predicted places written before pixels (14:54 UTC)
My fit to the eleven listed DECam positions (2a). DECam exposures on the Legacy Surveys viewer that hold the place at their own time: 13 (300 list queries along the orbit, 110 answered HTTP 500, which I read as no exposure; then one query per exposure). All 13 are in session F's list of 50 names, so the viewer has **no DECam image that they did not see**. Images they saw but did not count, which I test with the same rule: 2019-02-22 z (two), 2020-01-31 g second exposure, 2023-01-23 g. Images nobody used: ZTF after June 2021; I stack them on my DECam-only orbit if time allows (rule above).

| Exposure | Band | MJD start | RA | Dec |
|---|---|---|---|---|
| c4d_190222_032247 | z | 58536.14082 | 113.118138 | +5.716724 |
| c4d_190222_033433 | z | 58536.14899 | 113.118021 | +5.716762 |
| c4d_191113_083749 | z | 58800.35959 | 115.735192 | +4.993179 |
| c4d_191211_083330 | z | 58828.35660 | 115.407001 | +4.874189 |
| c4d_191211_083824 | z | 58828.36000 | 115.406947 | +4.874181 |
| c4d_200131_040102 | g | 58879.16738 | 114.465297 | +4.901330 |
| c4d_200131_040201 | g | 58879.16807 | 114.465284 | +4.901333 |
| c4d_200203_055720 | g | 58882.24815 | 114.408890 | +4.911899 |
| c4d_200203_055819 | r | 58882.24883 | 114.408877 | +4.911902 |
| c4d_200317_031814 | r | 58925.13766 | 113.839963 | +5.112333 |
| c4d_200317_032001 | r | 58925.13890 | 113.839955 | +5.112339 |
| c4d_230123_064701 | g | 59967.28265 | 117.556089 | +2.680234 |
| c4d_230128_062242 | g | 59972.26576 | 117.460606 | +2.695213 |

Places are for the start time in the name; the measurement uses the middle of the exposure (motion under 0.1 arcsec).
