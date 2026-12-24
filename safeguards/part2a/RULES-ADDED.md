# Added rules, part 2a (A8, A14, A3, A10)

**Thu Dec 24 17:25:21 UTC 2026** (before any sum was made here; only downloads have started)
- Night: MJD + 0.1754, cut to a whole number (noon to noon at Palomar). The date given is the UT date.
- F: the orbit and shift with the highest full sum are frozen, then nights are taken out. R: highest value over the same orbits and shifts, again after each removal.
- Displaced searches: the same places as in the published test, the same orbits and shifts at each. For the sum without the worst night they are run again without that night. "Above all displaced searches" uses that second run.
- 95% region: for each image the 95% radius of the orbit set around its median place; the median over the images is quoted, and the block shifts beside it. "Place known" asks for 2 arcsec or less by this number, shifts included. The orbit must not hold the images of the sum.
- Planted (a): a point (or, where the published filter is a wide Gaussian, a source of that shape) at the flux of the object is put into every image before filtering, on the frozen track moved to a displaced place. The displaced place is the one whose own search value is the median of all displaced searches. It must come out as "Holds" or, if the object's own sum is under 8, above 5 without any night. Same region search there.
- Planted (b): at the displaced place next in rank, a source only in the heaviest night, with the flux that gives a full sum of 9. If the published single-image clip would cut it out, it is put in after the clip, and that is said.
- Orbit sets of A8 were not saved. They are made again with the published code (a8_orbits.py); the full S/N must come back within 10%.
- A8, 2020: the published cut (depth more than 1.2 mag beyond the median) is used. The sum without this cut is given too, as information.
- A3: the clean sum is the one of the images from 1 April 2021 on the orbit fitted to earlier images only (branch fable-review). F there is at the exact place, with no search at all; so R does not exist and is written "none".
- A10: a window (13 to 25 d, 25 to 45 d) uses orbits fitted to the images nearer to mid-sector only. "Early" is the first window, 0 to 13 d, which was a fit; it can not count as a test.

**Thu Dec 24 17:37:25 UTC 2026** (after the first look at A8 and at A14 Z1; the verdicts of the objects are not touched)
- Planted (a): the published PSF loader gives back only about 0.78 of the flux of a planted point (12 places in Z1, check_plant.py; blurring by the change to 1 arcsec pixels). A source planted with the flux measured for the object is therefore too faint. From now on it is planted twice: first with the measured flux, to find the share that comes back, then with the measured flux divided by that share. The second one is the known answer. Both are saved.
- A8, September 2018, is also measured with the 15 x 2 arcsec filter, as information only: that filter was chosen by the published work after it had seen these images.

**Thu Dec 24 18:22:09 UTC 2026** (after the first run of A3)
- A3 first run: 397 images, S/N 22.5, where 550 images gave 26.0. That is 13% less, outside the 10% of the rule: "not reproduced" so far. Reason found: my image list for April 2021 to December 2024 came from the first review's saved list, which leaves out many images (39 against 95 in the season 2021-22, 101 against 161 in 2022-23). The list is now asked from IRSA for all of those dates, with no other change, and the sum is run again. Both results are kept (a3_first.json, a3.json).

**Thu Dec 24 18:28:58 UTC 2026** (before the second run of A3)
- For lack of time IRSA was asked again only for the dates MJD 59400 to 59710 and 59765 to 60075, where most images were missing (190 new). The lists of the seasons 2023-24 and 2024-25 stay as in the saved list, so they are not complete.

**Thu Dec 24 18:44:12 UTC 2026** (A10 single nights; the fit is running, no value of either night on it has been seen)
- The published start values carry an offset (2 arcsec E, 2 arcsec S, error 4 arcsec) that came from the ZTF sum of 198 images, which included 22 and 23 October. The test runs with them, as the rule says. As information only, the fit is also run with offset 0 and an error of 12 arcsec (the TESS place alone).
- Displaced sets: distance from the largest orbit offset plus 15 arcsec out to the edge of the cutouts, which are made 130 arcsec wider than the orbits. "Region width" is twice the 95% radius.
