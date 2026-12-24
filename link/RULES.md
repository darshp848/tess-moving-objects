# Rules for the link test of A14 and A11 (session link-1)

Written 2026-12-24 23:40:57 UTC by the machine clock, before this session opened any image. The older notes were read first, so the rules are not blind to earlier results. In the notes I saw that a GPT session reports one Mt Lemmon image of A14 from 2021 as a match; I have not opened its record. Nothing is sent to anyone.

## Prediction
Orbit from all evidence: single-exposure positions, TESS track places (error 10 arcsec per axis and sector place), and the Mt Lemmon and ZTF places from sums. This orbit only says where to look. The ellipse is its 3-sigma error, with a floor of 0.5 arcsec radius. Search radius 1.5 arcsec, or the ellipse if larger.

## An image counts as a detection if all hold
1. Single exposure, S/N 5 or more: PSF-weighted flux over the scatter of the same measurement at 100 or more blank places near by.
2. Star-like: width 0.7 to 1.4 of the stars of the chip (below S/N 8 the range of planted copies may stand in).
3. Nothing at S/N 3.5 or more within 1 arcsec of the sky place on two other nights deep enough to show it at S/N 5. If fewer exist, a deep catalogue may stand in; then it is named "catalogue only".
4. No other source over 10% of its flux inside 1.5 FWHM; 10 pixels or more from the edge; no masked or cosmic-ray pixel in the core.
5. Position tied to Gaia DR3 (or for resampled survey images to the survey's own Gaia tie, checked on Gaia stars) with 15 stars or more, proper motions carried to the date. Error: centroid, tie and a floor of 0.02 arcsec in r, i, z and 0.04 in u, g, unfiltered.
6. Time: UTC middle of the exposure, checked with a known asteroid in the image where one is bright enough. If not checked, it is named.
S/N 3.5 to 5: listed as "weak", never used for the verdict. Images whose expected S/N is under 3 are not opened, only listed. If many are left, those with the highest expected S/N come first.

## When is the link proven?
**By single images alone:** (a) at least one detection from a date that closes the gap (A14: 2010 to 2017 or after 2018; A11: any year but 2014 and 2018); (b) one orbit fits all single-exposure positions with chi-square chance 0.01 or more, TESS and sums left out; (c) with the new positions, no group of nights can be moved by more than 5 arcsec in any direction with one orbit still fitting within 3 sigma, where before it was over 100; (d) the expected number of unrelated detections by the same rules in the search region is under 0.01 per object, from control places in the same image, multiplied by the number of images searched; if larger, two detections on different nights are needed.
**Only with TESS:** (a) to (d) are not all met, but with TESS at 10 arcsec per axis one orbit fits (chance 0.01 or more), and TESS plus one group predicts the other group within its 3-sigma error, with a 1-sigma error under 30 arcsec along the path, for at least one direction of prediction.
**Not shown:** anything else.
Sums of images are described but do not decide between these three.

## Chance
The search region is the smaller of what the single images plus TESS allow and what was in fact searched. The number for the region allowed by the old single images alone is also given.

Any later change is a dated line below this one.
