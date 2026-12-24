# Methods from papers, checked against the papers (24 December 2026, 15:20 UTC)

Collected by the assistant while reading work with Texas A&M authors and its neighbours. Each number below was read in the paper itself. Use what helps; nothing here changes a rule that is already written.

## Positions and times from DECam
- **Color shift by the atmosphere** (Bernstein et al. 2017, arXiv 1703.01679, Eq. 21, Table 3): shift = K x (color difference in g-i) x tan(zenith angle), towards the zenith. K in mas per mag: g 45.0, r 8.4, i 3.2, z 1.4, Y 1.1. Exposures of 30 s carry 10 to 30 mas of turbulence; it falls with the root of the exposure time.
  - *Tried on signal 3:* at airmass 1.7 the shift is 63 to 65 mas per mag in g, 12 in r, 2 to 5 in i and z. Assuming the object 1 mag redder or bluer than the reference stars changes the 17-position chi2 from 19.7 to 22.5 or 19.1 (28 free), and a (45.648 au) and e (0.161) not at all. No correction needed.
- **Middle of the exposure** (Holman et al. 2026, arXiv 2610.38693, Appendix D.3, E.2): DATE-OBS + (exposure + 1.05 s of shutter travel)/2, and compare the header's OPENSHUT with DATE-OBS. They found one exposure off by 24.7 s. The delivered image solution is up to 107 mas off Gaia, so tie to Gaia stars near the object.
  - *Checked on 16 DECam images of signal 3 and the Sector 17 object:* OPENSHUT minus DATE-OBS between -1.31 and +1.01 s, no outlier. Our middles are about 0.5 s earlier than their formula, below 1 mas for these objects.
  - Their fit adds 0.05 arcsec in quadrature to each position. They also measured the pull of faint neighbours by adding the object to templates at the same place (up to 87 mas).
- **Known asteroids as a clock test:** same paper, 184 asteroids; our own version for signal 3 is on `asteroid-control`: 10 of 11 images pass, one has no decision, none fails.

## Difference images
- **Reference images** (Hu et al. 2026, arXiv 2603.08593): same filter, at least 30 days older; up to five, ranked by effective exposure; subtract each one separately and take the median of the differences, do not stack the references. Noise from 1024 apertures at random blank places.
- **SFFT** (Hu, Wang, Chen, Yang 2022, arXiv 2109.09334, code thomasvrussell/sfft): shown on both DECam images and TESS full-frame images. It has a version without a graphics card. The authors warn that its flexible kernel can overfit, so test with added sources whether it eats faint ones before trusting it.
- **TESS difference images with a free-form kernel** (Oelkers & Stassun 2018, arXiv 1803.02316, code ryanoelkers/DIA): background sampled every 32 x 32 pixels, 5 x 5 kernel, tested on simulated images only.
- **TESS background** (Smith & Sartori 2023, arXiv 2310.08631, code kristalynnesmith/quaver): background from pixels fainter than the median + 1.5 sigma, with a 1-pixel buffer around the source; plain subtraction kept slow signals best, fitting many components removed real ones.

## Links and orbits
- **Expected false links** (Bernardinelli et al. 2020, arXiv 1909.01478, Eq. 16): sum over the images searched of (area of the error ellipse) x (density of unrelated detections). Give this number for every link. They reject links with fewer than 6 separate nights and, of 132 links with exactly 6, confirmed 52.
- **Test on the images that did not show it** (same paper, Section 4): add up the images where the orbit says the object should be but nothing was detected. A real object appears in the sum. They ask S/N above 2 x root(number of images).
- **Short arcs drift to open orbits** (Abhijeet et al. 2026, arXiv 2609.26770): of 1140 starts on a simulated closed orbit (e 0.68), 472 failed and all 668 that converged gave an open one. Their arc is far shorter and noisier than a TESS sector, but the lesson holds: start from many distances, list every family of orbits with a similar chi2, fit with and without the closed-orbit condition, and do not take e above 1 as evidence by itself.
