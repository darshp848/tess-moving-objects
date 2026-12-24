# Camera hardware review

**Verdict:** Camera faults are not a credible explanation for either Signal 3 or S17 as a whole. Individual positions could still be biased. The largest unresolved hardware risk is a moving ghost in TESS, particularly for S11.

I inspected the committed code, measurements, Signal 3 image stamps and two S17 DECam images. I calculated the detector movements, positional residuals and several pixel-level checks myself. I did not download images or consult outside literature. The hardware history supplied in the question is assumed correct.

## 1. Ground sightings

**Minor — Signal 3.** All eleven detections look credible.

| Date | Chip | Hardware assessment |
|---|---|---|
| 2017-03-16 | N5 | No particular warning. |
| 2017-03-29 | N6, both | Moved 6.6 pixels between exposures. A fixed defect fails. The g detection is relatively weak. |
| 2017-05-22 | S3 | No particular warning. |
| 2018-02-14 | S4 | No particular warning. |
| 2018-03-14 | S14, both | Moved 11.3 pixels. Local distortion remains possible. |
| 2021-02-20 | N21 | Strong, well inside chip. |
| 2021-06-01 | N18, S3 | Changed chips in 220 seconds. Particularly convincing. |
| 2024-04-01 | N21 | About 76 pixels from edge. Check distortion. |

I found no obvious streak or defective column in the eleven stamps. Neither S7 nor N30 occurs. The sensitivity to tree rings and edge effects concerns position more than existence.

Evidence — `lead:results/followup/peak3_final.md:12–38`, `fable-review:review/peak3/stamps.png`. Smallest test — inspect local stellar position residuals around the three edge-adjacent measurements.

**Worth fixing — S17 has two S30 sightings, not one.**

| Date | Chip | Hardware assessment |
|---|---|---|
| 2018-09-02 | N1 | Credible. Earlier exposure falls in a gap. |
| 2018-10-13 | N19 | Credible. Strong detection. |
| 2018-10-15 | S30 | Check amplifier stability. |
| 2023-10-25 | **S30** | Same amplifier half as 2018, also near an edge. |
| 2024-11-09 | N20 | Credible. |

I read the last two FITS headers myself. S30 was operational. Its two positions differ by 3,700 rows, excluding a single defective pixel.

I decoded 37 rows from each saved image. Seven-by-seven pixel sums at the predicted positions were approximately 7.6 and 13.3 times the local scatter. The corresponding mirrored positions gave 0.04 and 0.57. No obvious bright parent appears there. These are approximate checks using the compressed pixel values, not independent precision photometry.

Evidence — `archive-hunt:results/archive/noirlab/*ext2.fits.fz`, `*ext51.fits.fz`, `RULES.txt:32–36,93,108`. Smallest test — inspect both amplifier backgrounds and masks, then fit the orbit excluding **both** S30 observations.

**Minor — Both SDSS sightings hold.** Different camera columns, and measured northward shifts between filters of −0.35″ and −0.37″ agree with predicted −0.36″ and −0.34″. A detector explanation is implausible. Check the original frames when available. `RULES.txt:124–135`.

**Worth fixing — PS1.** All twelve have excellent reported good-pixel fractions, but that does not exclude glints, burn trails or ghosts. The five August 2010 detections deserve individual inspection. The seven later detections independently survive the glint concern.

I calculated the successive measured eastward movements on the five repeated nights as −1.22″, −1.29″ then +0.30″, −0.90″, −1.37″ and −1.26″. The short August 21 pair moves the wrong way, but its predicted displacement is only −0.17″. This is weak evidence against it. All six nights also pass the newer image-stack test.

Smallest test — inspect individual detector images and artifact flags. `archive-hunt:tools/archive/ps1test.py:5–13` does not enforce those flags. `RULES.txt:180–185`.

## 2. S14 positional distortion

**Worth fixing.** The quoted uncertainties of 0.080–0.100″ correspond to 0.30–0.38 pixel. A 0.1-pixel displacement would contribute 0.026″, comfortably inside them. A 0.4-pixel displacement would exceed them.

I calculated the common offset from the orbit fitted without that night as **+0.049 ± 0.066″ east, +0.018 ± 0.065″ north**. No significant bias appears. The repository supplies no local tape-bump calibration establishing the maximum displacement. Artificial sources added after readout cannot measure it.

Evidence — `peak3_final.json:1095–1116`, `code/peak3_final/injphot.py:24–30`. Smallest test — map Gaia residuals near that exact S14 location across exposures.

## 3. TESS false alarms

**Would change a conclusion — Moving crosstalk ghosts.** A bright moving source can lend its trajectory and parallax to an electronic copy. Reversing the search direction need not reproduce it. Moving internal reflections and drifting scattered light have the same weakness.

The cleaning suppresses correlated pixels, pointing disturbances and broad contamination. It does not specifically veto moving ghosts. Fixed straps, ordinary jitter and velocity aberration are less convincing. The saved candidates travel 81–423 pixels horizontally, against ordinary stellar drift of tenths of a pixel.

S2's explicit ghost test stopped after outputs 0 and 1. S11 crosses an output boundary and has significant ground non-detections. Prioritize it. Signal 4, S7 and S13 have additional ground evidence, reducing this concern.

**Cheapest test:** Stack the same detector rows at every copied and mirrored amplifier coordinate, recomputing the mapping whenever the track crosses an output boundary. Check for a much brighter source moving in synchrony.

Evidence — `survey-b:results/part-b/s0002_1_3_peak_x1545.md:12`, `tools/b/ghost.py:63–69`, `lead:search/clean.py:74–104`, `search/orbit.py:42–45`, `results/followup/s11peak_rules.txt:22–30`.

## 4. The missing check

**Worth fixing — Persistence.** I found no documented search of preceding exposures for saturated stars at the same physical detector pixels. Other-night sky comparisons cannot establish this. Check the immediately preceding exposures at every ground detection's detector coordinates for a bright source and subsequent fading.