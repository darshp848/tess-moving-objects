# Methods from papers, checked against the papers (24 December 2026, 14:55 UTC)

Collected by the assistant while reading papers near this work. Each number below was read in the paper itself. On 24 December at 17:01 UTC a second reader (Claude Sonnet 5.6) compared these notes with the papers; five were misread or had lost a condition and are corrected here, marked [corrected]. Report: `assistant/papers-check/citations.md`. Use what helps; nothing here changes a rule that is already written.

## Positions and times from DECam
- **Color shift by the atmosphere** (Bernstein et al. 2017, arXiv 1703.01679, Eq. 21, Table 3): shift = K x (color difference in g-i) x tan(zenith angle), towards the zenith. K in mas per mag: g 45.0, r 8.4, i 3.2, z 1.4, Y 1.1. Exposures of 30 s carry 10 to 30 mas of turbulence; it falls with the root of the exposure time.
  - *Tried on signal 3:* at airmass 1.7 the shift is 63 to 65 mas per mag in g, 12 in r, 2 to 5 in i and z. Assuming the object 1 mag redder or bluer than the reference stars changes the 17-position chi2 from 19.7 to 22.5 or 19.1 (28 free), and a (45.648 au) and e (0.161) not at all. No correction needed.
- **Middle of the exposure** (Holman et al. 2026, arXiv 2610.38693, Appendix D.3, E.2): DATE-OBS + (exposure + 1.05 s of shutter travel)/2, and compare the header's OPENSHUT with DATE-OBS. [corrected] The header of one of their exposures contradicts itself (OPENSHUT 24.7 s from DATE-OBS), so its time could not be checked; they do not say that the time is wrong. The delivered image solution is up to 107 mas off Gaia, so tie to Gaia stars near the object.
  - *Checked on 16 DECam images of signal 3 and the Sector 17 object:* OPENSHUT minus DATE-OBS between -1.31 and +1.01 s, no outlier. Our middles are about 0.5 s earlier than their formula, below 1 mas for these objects.
  - Their fit adds 0.05 arcsec in quadrature to each position. They also measured the pull of faint neighbours by adding the object to templates at the same place (up to 87 mas).
- **Known asteroids as a clock test:** same paper, 184 asteroids; our own version for signal 3 is on `asteroid-control`: 10 of 11 images pass, one has no decision, none fails.

## Difference images
- **Reference images** (Hu et al. 2026, arXiv 2603.08593): [corrected] two ways: one reference in the same filter that is at least 30 days older; or up to five, ranked by effective exposure, each subtracted separately, then the median of the differences. The paper states the 30 days only for the first way. Do not stack the references. Noise from 1024 apertures at random blank places.
- **SFFT** (Hu, Wang, Chen, Yang 2022, arXiv 2109.09334, code thomasvrussell/sfft): shown on both DECam images and TESS full-frame images. It has a version without a graphics card. The authors warn that its flexible kernel can overfit, so test with added sources whether it eats faint ones before trusting it.
- **TESS difference images with a free-form kernel** (Oelkers & Stassun 2018, arXiv 1803.02316, code ryanoelkers/DIA): background sampled every 32 x 32 pixels, 5 x 5 kernel, tested on simulated images only.
- **TESS background** (Smith & Sartori 2023, arXiv 2310.08631, code kristalynnesmith/quaver): background from pixels fainter than the median + 1.5 sigma, with a 1-pixel buffer around the source; [corrected] this paper is about the light curve of a galaxy nucleus that stays in place. There, subtracting the background of the faint pixels directly kept slow changes of brightness better than fitting it with principal components. "Slow" does not mean slow-moving, and nothing was tested on moving objects.

## Links and orbits
- **Chance that the last detection added is unrelated** (Bernardinelli et al. 2020, arXiv 1909.01478, Eq. 16) [corrected]: sum over the images searched of (area of the 4-sigma error ellipse) x (density of unrelated detections). It judges the last step only, not the whole link, and the authors use it as a mild cut beside other tests. They reject links with fewer than 6 separate nights and, of 132 links with exactly 6, confirmed 52.
- **Test on the images that did not show it** (same paper, Section 4): add up the images where the orbit says the object should be but nothing was detected. A real object appears in the sum. They ask S/N above 2 x root(number of images).
- **Short arcs drift to open orbits** (Abhijeet et al. 2026, arXiv 2609.26770): [corrected] of 1140 starts on a simulated closed orbit around the Earth (a satellite, e 0.68), 472 failed and all 668 that converged gave an open one. This holds for one of their two methods; the other did find closed orbits. Their arc is far shorter and noisier than a TESS sector, but the lesson holds: start from many distances, list every family of orbits with a similar chi2, fit with and without the closed-orbit condition, and do not take e above 1 as evidence by itself.

## How other teams prove a find (added 15:10 UTC, 24 December 2026)

Read by the assistant in the papers or on the page itself. Nothing here changes a rule that is already written.

**What the Minor Planet Center will check** (its page "How archival observations are validated", changed 16 December 2026; planned, not in use yet). For archives that hold only images, each position must pass four steps: (1) an exposure exists whose MIDDLE is the reported time (reporting the start is rejected), (2) the chip covers the place, (3) there is a source there with enough S/N, (4) the source is ABSENT at the same place in an exposure of another date, far enough apart for a slow object. Then: known object or not, and are there enough nights. Requests can be declined; single submissions of scientifically interesting objects are possible, very large ones are not. So every table of ground positions here should carry one more column: which image of another date shows the place empty, and its depth.

**Neptune Trojan from ZTF stacks** (Jongma 2026, arXiv 2611.16046; Claude wrote and ran the code, ChatGPT reviewed). 88 positions, 54 nights, eight telescopes. Useful habits:
- Every archive position, except on the three discovery nights, was found on the path of an orbit fitted WITHOUT that image. [corrected]
- False-link test on the real search: 400 trials with random candidates; 0 linked as well as the real group.
- Forced brightness on other dates at the 23 Pan-STARRS1 spots: S/N -2.2 to +1.3, so the sky is empty there. [corrected]
- One table of the orbit refitted with one choice changed at a time (each telescope left out, times moved by 7 s, error floors set to zero), with the shift in sigma.
- Known-object check on every day of 2004 to 2026, not only on the dates of the images.

**OrbitSift** (Cerati 2026, arXiv 2611.14330v5; Claude Code). An AI agent gave the image verdicts. In the blind round 110 control links were mixed with 217 real ones: 0 controls and 17 real ones passed. In production no false link was mixed in, and the paper says so. A check of identity by position missed 14 objects that were already designated on short arcs; the joint fit with their published positions found them. **For us: when an image is judged by eye or by an agent, mix in shifted places without telling the judge.**

**DEEP** (Smotherman et al. 2023, arXiv 2310.03678). Backward-motion candidates were mixed into the human vetting: people passed 350 of 6,973 (5.0%) although none can be real. People make this mistake as well.

**Dark Energy Survey, final search** (Bernardinelli et al. 2022, arXiv 2109.03758). At least 7 separate nights; then either 9 nights, or a sum of the images that did NOT show it above 1.2 x root(number of images), after three people had looked at them. The earlier paper asked 2 x root(number). Images of the same night as a used detection do not count.

**A warning for TESS-only candidates** (de la Fuente Marcos et al. 2022, arXiv 2204.02230). Two of the 17 distant candidates of Rice & Laughlin 2020 were searched for on five nights with a 4.2 m telescope: nothing down to r 23. Fainter than predicted, or false.

**Neural network on TESS** (Powell et al. 2026, arXiv 2605.12391). Half of the asteroids found at V 19.6 to 21.1, depending on the threshold; stacks of 64 frames (32 hours). A slow object beyond Jupiter gains more from a whole sector, so no reason to change our method. Its new tracks are not confirmed yet.

## Update: newer versions and named objects (added about 15:15 UTC, 24 December 2026)
The two headings above say 15:10 UTC; that note was pushed at 15:00. Read by the assistant in the sources.
- **OrbitSift is at version 6 (22 December 2026):** 498 objects in its best group, 75 of them named by the Minor Planet Center since, 423 still candidates. It now releases 11,018 measured positions (`https://arxiv.org/e-print/2611.14330v6`, folder `anc/`); the positions of 108 objects are held back (another count in the same paper adds up to 110), their orbits are in the SkyDex list that session K uses.
- **Signal 3 against those positions:** its orbit was carried to the moment of each of the 11,018; the nearest is 0.199 deg away (GCT0319, 14 March 2018). No match. The same code puts signal 3 within 0.2 arcsec of its own 11 images.
- **What turned archive candidates into named objects:** one more night from a telescope. The Neptune Trojan of Jongma and Cerati became 2026 WM7 after images from Sormano; GCT0084 became 2014 XU61 (MPEC 2026-Y06) after a recovery with the Lowell Discovery Telescope, with the credit going to the DECam position of 2014. So for each of our confirmed objects the final report should hold a finding chart: place, motion, error and brightness for January to June 2027.
